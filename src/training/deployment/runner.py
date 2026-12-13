"""Train on all originals without creating or evaluating a split."""
from collections import Counter
from dataclasses import asdict, replace
from datetime import datetime, timezone
import fcntl
from importlib.metadata import version
import json
from pathlib import Path
import platform
import subprocess
from tempfile import TemporaryDirectory
from time import perf_counter
from typing import Any, get_type_hints

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline

from augmentation.config import AugmentationConfig
from augmentation.randomness import copy_rng, episode_key
from augmentation.transforms import augment_frame
from experiment.paths import PROJECT_ROOT, episode_identity_path
from experiment.settings import validate_value
from features.episode import read_joint_frame, resolve_episode_hand
from features.extractor import extract_episode_features
from features.inputs import active_motion_feature_names
from features.schema import FeatureConfig
from models import ModelConfig, create_model
from models.registry import model_metadata
from training.full_factorial.cache import digest_file, digest_value

CLASS_MAPPING = {"fail": 0, "success": 1}


def collect_originals(raw_dir: Path, split_dir: Path, dataset: str, expected_counts: dict):
    partitions = {}
    for partition in ("development", "test"):
        manifest = pd.read_csv(split_dir / f"{partition}.csv")
        if manifest.empty or not {"episode_id", "path", "label"}.issubset(manifest.columns):
            raise ValueError(f"{partition}: 잘못된 기존 manifest입니다.")
        for path, episode_id, label in manifest[["path", "episode_id", "label"]].itertuples(index=False, name=None):
            identity = episode_identity_path(path)
            if identity in partitions:
                raise ValueError(f"기존 manifest 중복 원본: {identity}")
            partitions[identity] = (partition, episode_id, label)

    originals, hashes, ids = [], {}, set()
    for class_name, label in CLASS_MAPPING.items():
        files = sorted((raw_dir / class_name).glob("*.csv"))
        if len(files) != expected_counts[class_name]:
            raise ValueError(f"{class_name}: 원본 {len(files)}개, 예상 {expected_counts[class_name]}개")
        for path in files:
            if path.resolve() != path or not path.is_file() or path.stat().st_size == 0:
                raise ValueError(f"잘못된 원본 CSV: {path}")
            sha = digest_file(path)
            if sha in hashes or path.stem in ids:
                raise ValueError(f"중복 원본 CSV 또는 에피소드 ID: {path}, {hashes.get(sha)}")
            hashes[sha] = path
            ids.add(path.stem)
            identity = episode_identity_path(path)
            episode_id = f"{dataset}/{path.relative_to(raw_dir).as_posix()}"
            entry = partitions.pop(identity, None)
            if entry is None or entry[1:] != (episode_id, label):
                raise ValueError(f"기존 manifest의 원본 ID 또는 라벨 불일치: {path}")
            originals.append(dict(episode_id=episode_id, path=episode_key(path),
                                  label=label, original_partition=entry[0], sha256=sha))
    if partitions:
        raise ValueError(f"기존 manifest에만 존재하는 원본: {list(partitions)}")
    return originals


def collect_features(originals, output: Path, feature_config, names, augmentation):
    series = output / "augmented_timeseries"
    series.mkdir()
    rows, vectors = [], []
    for original in originals:
        path = PROJECT_ROOT / original["path"]
        frame = read_joint_frame(path, feature_config)
        measured = resolve_episode_hand(path, feature_config, frame=frame)
        augmentation_input = replace(measured, column_mapping={})
        for copy in range(augmentation.copies_per_original + 1):
            source = path
            entropy = None
            try:
                if copy:
                    rng, entropy = copy_rng(augmentation.seed, original["path"], copy)
                    augmented = augment_frame(frame, augmentation_input, augmentation, rng)
                    source = series / f"{len(rows):04d}_{path.stem}_aug{copy:03d}.csv"
                    augmented.to_csv(source, index=False, mode="x")
                values = extract_episode_features(source, measured, feature_names=names)
                if tuple(values) != names:
                    raise ValueError("특징 이름 또는 열 순서 불일치")
                vector = [values[name] for name in names]
                if not np.isfinite(vector).all():
                    raise ValueError("특징에 NaN 또는 Inf가 있습니다.")
            except (ValueError, KeyError, OSError) as exc:
                raise ValueError(f"{path}, copy={copy}: {exc}") from exc
            if not copy and digest_file(path) != original["sha256"]:
                raise ValueError(f"학습 도중 원본이 변경되었습니다: {path}")
            rows.append({**original, "source_path": original["path"],
                         "path": source.relative_to(output).as_posix() if copy else original["path"],
                         "copy": copy, "seed_entropy": json.dumps(entropy) if copy else None})
            vectors.append(vector)
    return pd.DataFrame(rows), np.asarray(vectors, dtype=float)


def verify_reload(path: Path, pipeline: Pipeline, X: np.ndarray):
    loaded = joblib.load(path)["pipeline"]
    np.testing.assert_array_equal(loaded.predict(X), pipeline.predict(X))
    np.testing.assert_array_equal(loaded.predict_proba(X), pipeline.predict_proba(X))


def train_deployment(config_path: Path) -> Path:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    raw = (PROJECT_ROOT / config["raw_dir"]).resolve()
    splits = PROJECT_ROOT / config["split_dir"]
    output = PROJECT_ROOT / config["output_dir"]
    hints = get_type_hints(FeatureConfig)
    feature_options: dict[str, Any] = {
        key: validate_value(value, hints[key], f"feature_config.{key}")
        for key, value in config["feature_config"].items()
    }
    feature_config = FeatureConfig(**feature_options)
    selected = tuple(config["feature_names"])
    feature_config.validate_feature_selection(selected)
    names = active_motion_feature_names(selected, feature_config.source)
    augmentation = AugmentationConfig(**config["augmentation"])
    if not augmentation.enabled or not augmentation.save_timeseries:
        raise ValueError("배포 학습에는 활성 증강과 증강 시계열 저장이 필요합니다.")
    model_config = ModelConfig(**config["model"])
    model = create_model(model_config)
    resolved_model = model_metadata(model_config)
    if reference_path := config.get("reference_snapshot"):
        reference = json.loads((PROJECT_ROOT / reference_path).read_text(encoding="utf-8"))
        if (reference["feature_names"] != list(names)
                or reference["feature_config"] != config["feature_config"]
                or reference["augmentation"] != config["augmentation"]
                or any(reference["model"][key] != resolved_model[key]
                       for key in ("name", "preprocessing", "requested_parameters", "resolved_parameters"))):
            raise ValueError("배포 설정이 참조 실험의 특징, 모델 또는 증강 설정과 일치하지 않습니다.")
    originals = collect_originals(raw, splits, config["dataset"], config["expected_counts"])
    if not any(row["original_partition"] == "test" for row in originals):
        raise ValueError("기존 Test 원본을 확인할 수 없습니다.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with (output.parent / f".{output.name}.lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        if output.exists() or output.is_symlink():
            raise FileExistsError(f"기존 배포 결과가 있습니다: {output}")
        with TemporaryDirectory(prefix=f".{output.name}-", dir=output.parent) as temp:
            staging = Path(temp) / "artifact"
            staging.mkdir()
            started = datetime.now(timezone.utc)
            manifest, X = collect_features(originals, staging, feature_config, names, augmentation)
            y = manifest["label"].to_numpy(dtype=int)
            copies = augmentation.copies_per_original
            expected = {label: config["expected_counts"][name] * (copies + 1)
                        for name, label in CLASS_MAPPING.items()}
            grouped_copies = manifest.groupby("episode_id")["copy"].apply(list)
            if (X.shape != (len(originals) * (copies + 1), len(names))
                    or not np.isfinite(X).all() or Counter(y) != expected
                    or len(grouped_copies) != len(originals)
                    or any(numbers != list(range(copies + 1)) for numbers in grouped_copies)
                    or len(list((staging / "augmented_timeseries").glob("*.csv"))) != len(originals) * copies):
                raise ValueError("학습 행렬, 클래스 개수 또는 증강 복제 수 불일치")
            fit_start = perf_counter()
            model.fit(X, y)
            fit_seconds = perf_counter() - fit_start
            if (tuple(model.classes_) != (0, 1)
                    or model.named_steps["scaler"].n_samples_seen_ != len(y)):
                raise ValueError("모델 클래스 순서 또는 scaler 학습 행 수 불일치")
            final_config = asdict(feature_config)
            metadata = dict(
                artifact_kind="deployment", domain=config["domain"],
                original_files=originals, original_count=len(originals),
                augmented_count=len(y) - len(originals), training_count=len(y),
                class_counts={name: int(expected[label]) for name, label in CLASS_MAPPING.items()},
                training_shape=list(X.shape), model=resolved_model,
                augmentation=asdict(augmentation), model_seed=model_config.parameters.get("random_state"),
                augmentation_seed=augmentation.seed, feature_names=list(names), feature_config=final_config,
                started_at_utc=started.isoformat(), completed_at_utc=datetime.now(timezone.utc).isoformat(),
                fit_seconds=fit_seconds, python_version=platform.python_version(),
                library_versions={name: version(name) for name in ("numpy", "pandas", "scipy", "scikit-learn", "joblib")},
                git_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=PROJECT_ROOT, text=True).strip(),
                deployment_source_sha256=digest_value({
                    p.name: digest_file(p) for p in sorted(Path(__file__).parent.glob("*.py"))
                }),
                includes_existing_test_set=True,
                existing_test_count=sum(row["original_partition"] == "test" for row in originals),
                reference_snapshot=config.get("reference_snapshot"),
            )
            artifact = dict(artifact_version=1, domain=config["domain"], pipeline=model,
                            feature_names=names, feature_config=final_config,
                            class_mapping=dict(CLASS_MAPPING), training_metadata=metadata)
            manifest.to_csv(staging / "training_manifest.csv", index=False)
            pd.DataFrame(X, columns=list(names)).to_csv(staging / "training_features.csv", index=False)
            for filename, payload in (("metadata.json", metadata), ("experiment_config.json", config)):
                (staging / filename).write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8",
                )
            joblib.dump(artifact, staging / "model.joblib")
            verify_reload(staging / "model.joblib", model, X)
            if output.exists() or output.is_symlink():
                raise FileExistsError(f"기존 배포 결과가 있습니다: {output}")
            staging.rename(output)
    return output

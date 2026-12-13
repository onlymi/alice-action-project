"""학습 원본에서 생성한 시계열과 특징을 내용 기반으로 재사용합니다."""

from dataclasses import asdict
import fcntl
import hashlib
import json
from pathlib import Path
import tempfile

import numpy as np
import pandas as pd

from augmentation.randomness import copy_rng, episode_key
from augmentation.transforms import augment_frame
from features.episode import resolve_episode_hand
from features.extractor import extract_episode_features


def digest_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def digest_value(value):
    encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _read_metadata(directory):
    metadata_path = directory / "metadata.json"
    expected = (directory / "metadata.sha256").read_text(encoding="utf-8").strip()
    if digest_file(metadata_path) != expected:
        raise ValueError(f"증강 메타데이터가 변경되었습니다: {metadata_path}")
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    series = directory / "timeseries.csv"
    if digest_file(series) != metadata["timeseries_sha256"]:
        raise ValueError(f"증강 시계열 캐시가 변경되었습니다: {series}")
    return metadata


def cached_augment_train(
    manifest, X, y, feature_config, feature_names, config, output_dir, *,
    cache_root, code_fingerprint, allowed_ids, held_out_ids,
):
    """허용된 학습 원본만 사용하며 각 복제의 시계열을 저장합니다."""
    identities = [episode_key(path) for path in manifest["path"]]
    if len(identities) != len(set(identities)):
        raise ValueError("학습 manifest에 중복 원본이 있습니다.")
    if set(identities) != set(allowed_ids) or set(identities) & set(held_out_ids):
        raise ValueError("증강 원본이 학습 범위와 일치하지 않습니다.")
    if len(manifest) != len(X) or len(X) != len(y):
        raise ValueError("manifest와 학습 데이터의 길이가 다릅니다.")
    if not config.enabled or not config.save_timeseries:
        raise ValueError("이 캐시는 시계열을 저장하는 활성 증강에만 사용합니다.")

    cache_root = Path(cache_root)
    cache_root.mkdir(parents=True, exist_ok=True)
    vectors, labels, audit = [], [], []
    aug_config = asdict(config)
    del aug_config["copies_per_original"]
    with (cache_root / ".lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        for index, row in enumerate(manifest.itertuples(index=False)):
            if int(row.label) != int(y[index]):
                raise ValueError("원본 라벨과 학습 라벨이 다릅니다.")
            source = Path(row.path)
            identity = identities[index]
            episode_config = resolve_episode_hand(source, feature_config)
            key = digest_value({
                "identity": identity,
                "source_sha256": digest_file(source),
                "augmentation": aug_config,
                "feature_config": asdict(episode_config),
                "code": code_fingerprint,
            })
            episode_dir = cache_root / key
            episode_dir.mkdir(exist_ok=True)
            original = None
            used_plans = set()
            for copy in range(1, config.copies_per_original + 1):
                copy_dir = episode_dir / f"copy_{copy:03d}"
                if not copy_dir.exists():
                    if original is None:
                        original = pd.read_csv(source)
                    rng, entropy = copy_rng(config.seed, identity, copy)
                    if config.method == "local_time_warp":
                        augmented = augment_frame(original, episode_config, config, rng, used_plans)
                    else:
                        augmented = augment_frame(original, episode_config, config, rng)
                    with tempfile.TemporaryDirectory(prefix=".copy_", dir=episode_dir) as temporary:
                        staging = Path(temporary) / "data"
                        staging.mkdir()
                        series = staging / "timeseries.csv"
                        augmented.to_csv(series, index=False, mode="x")
                        metadata = {
                            "identity": identity,
                            "copy": copy,
                            "label": int(y[index]),
                            "seed_entropy": entropy,
                            "timeseries_sha256": digest_file(series),
                        }
                        if config.method == "local_time_warp":
                            metadata["insertion_plan"] = augmented.attrs["local_time_warp"]
                            metadata["duration_increase_seconds"] = augmented.attrs["duration_increase_seconds"]
                            metadata["plan_retries"] = augmented.attrs["plan_attempt"]
                        metadata_path = staging / "metadata.json"
                        metadata_path.write_text(
                            json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
                        )
                        (staging / "metadata.sha256").write_text(
                            digest_file(metadata_path) + "\n", encoding="utf-8"
                        )
                        staging.rename(copy_dir)
                metadata = _read_metadata(copy_dir)
                if (metadata["identity"], metadata["copy"], metadata["label"]) != (identity, copy, int(y[index])):
                    raise ValueError("증강 캐시의 원본 또는 라벨이 일치하지 않습니다.")
                if config.method == "local_time_warp":
                    plan = tuple((item["original_edge"], item["inserted_rows"]) for item in metadata["insertion_plan"])
                    used_plans.add(plan)

                feature_key = digest_value({"features": list(feature_names), "code": code_fingerprint})
                feature_file = copy_dir / f"features_{feature_key}.json"
                if feature_file.exists():
                    saved = json.loads(feature_file.read_text(encoding="utf-8"))
                    if saved["timeseries_sha256"] != metadata["timeseries_sha256"]:
                        raise ValueError("특징 캐시와 증강 시계열이 일치하지 않습니다.")
                    values = saved["values"]
                    if saved["values_sha256"] != digest_value(values):
                        raise ValueError("증강 특징 캐시가 변경되었습니다.")
                else:
                    values = extract_episode_features(
                        copy_dir / "timeseries.csv", episode_config, feature_names=feature_names
                    )
                    saved = {
                        "timeseries_sha256": metadata["timeseries_sha256"],
                        "values_sha256": digest_value(values),
                        "values": values,
                    }
                    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=copy_dir, delete=False) as stream:
                        temporary_feature = Path(stream.name)
                        try:
                            json.dump(saved, stream, ensure_ascii=False, allow_nan=False)
                            stream.flush()
                            temporary_feature.rename(feature_file)
                        finally:
                            temporary_feature.unlink(missing_ok=True)
                vector = np.array([values[name] for name in feature_names], dtype=float)
                if not np.isfinite(vector).all():
                    raise ValueError(f"{source}: 증강 특징에 유한하지 않은 값이 있습니다.")
                feature_unchanged = bool(np.allclose(vector, X[index], atol=1e-12, rtol=1e-10))
                vectors.append(vector)
                labels.append(y[index])
                audit.append({
                    "source_path": str(source), "episode_identity": identity,
                    "augmented_path": str(copy_dir / "timeseries.csv"),
                    "label": int(y[index]), "copy": copy,
                    "feature_unchanged": feature_unchanged,
                    "seed_entropy": json.dumps(metadata["seed_entropy"]),
                    "insertion_plan": json.dumps(metadata.get("insertion_plan")),
                    "duration_increase_seconds": metadata.get("duration_increase_seconds"),
                    "plan_retries": metadata.get("plan_retries"),
                    **values,
                    **{f"delta__{name}": float(vector[j] - X[index, j])
                       for j, name in enumerate(feature_names)},
                })
    pd.DataFrame(audit).to_csv(Path(output_dir) / "augmented_train_features.csv", index=False)
    return np.vstack((X, np.asarray(vectors))), np.concatenate((y, labels))

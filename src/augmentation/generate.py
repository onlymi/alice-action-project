"""학습 없이 지정 분할의 증강 시계열 CSV를 생성합니다."""

import argparse
from collections import Counter
import csv
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from experiment.dataset import DatasetConfig, read_dataset_config
from experiment.paths import PROJECT_ROOT, episode_identity_path, resolve_episode_path
from features.config import FEATURE_CONFIG, FeatureConfig
from features.episode import resolve_episode_hand

from .config import AugmentationConfig, read_augmentation
from .transforms import augment_frame
from .randomness import copy_rng, episode_key

LABEL_FOLDERS = {0: "fail", 1: "success"}


@dataclass(frozen=True)
class SourceEpisode:
    episode_id: str
    path: Path
    label: int


def read_sources(path: Path, dataset: DatasetConfig, expected: dict[int, int] | None) -> list[SourceEpisode]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"episode_id", "path", "label"}.issubset(reader.fieldnames or []):
            raise ValueError(f"{path}: episode_id, path, label 컬럼이 필요합니다.")
        sources = []
        identities: set[Path] = set()
        ids: set[str] = set()
        for row in reader:
            name, raw_path, label = row["episode_id"], row["path"], row["label"]
            if not name or not name.strip() or not raw_path or not raw_path.strip() or label not in ("0", "1"):
                raise ValueError(f"{path}:{reader.line_num}: episode_id, path, label을 확인하세요.")
            original = resolve_episode_path(raw_path)
            if not original.is_relative_to(dataset.raw_path) or not original.is_file():
                raise ValueError(f"{path}:{reader.line_num}: 데이터셋 원본 CSV 경로를 확인하세요: {original}")
            if original.parent.name != LABEL_FOLDERS[int(label)] or original.suffix.lower() != ".csv":
                raise ValueError(f"{path}:{reader.line_num}: 원본 CSV의 클래스 폴더와 라벨이 다릅니다.")
            identity = episode_identity_path(original)
            if name in ids or identity in identities:
                raise ValueError(f"{path}:{reader.line_num}: 중복 에피소드입니다: {name}")
            ids.add(name)
            identities.add(identity)
            sources.append(SourceEpisode(name, original, int(label)))
    actual = Counter(source.label for source in sources)
    if expected is not None and actual != expected:
        raise ValueError(f"{path}: 클래스별 에피소드 수가 설정과 다릅니다: {dict(actual)} / {expected}")
    return sorted(sources, key=lambda source: source.episode_id)


def generate(
    dataset: DatasetConfig,
    feature_config: FeatureConfig,
    config: AugmentationConfig,
    output_root: Path,
    fold: int | None,
    *,
    test_export: bool = False,
) -> Path:
    """출처와 설정을 남기고, 모든 CSV가 성공한 경우에만 결과 폴더를 게시합니다."""
    if fold is not None and (type(fold) is not int or not 1 <= fold <= dataset.n_splits):
        raise ValueError(f"fold는 1부터 {dataset.n_splits}까지 지정해야 합니다.")
    if test_export and fold is not None:
        raise ValueError("Test 공유용 출력에 Fold를 지정할 수 없습니다.")
    development = dataset.split_path / "development.csv"
    test = dataset.split_path / "test.csv"
    fold_dir = dataset.split_path / f"fold_{fold}"
    train = fold_dir / "train.csv" if fold is not None else development
    development_sources = read_sources(development, dataset, dataset.development_counts)
    test_sources = read_sources(test, dataset, dataset.test_label_counts)
    sources = (test_sources if test_export else
               read_sources(train, dataset, None) if fold is not None else development_sources)
    valid_sources = read_sources(fold_dir / "valid.csv", dataset, None) if fold is not None else []

    def identities(items):
        return {episode_identity_path(item.path): (item.episode_id, item.label) for item in items}

    dev_ids, test_ids = identities(development_sources), identities(test_sources)
    train_ids, valid_ids = identities(sources), identities(valid_sources)
    if (set(dev_ids) & set(test_ids)
            or {item.episode_id for item in development_sources} & {item.episode_id for item in test_sources}):
        raise ValueError("Development와 Test 에피소드가 겹칩니다.")
    if fold is not None and (set(train_ids) & set(valid_ids) or (train_ids | valid_ids) != dev_ids):
        raise ValueError("Fold Train/Valid가 Development 분할과 일치하지 않습니다.")
    if not test_export and set(train_ids) & set(test_ids):
        raise ValueError("Fold Train과 Test 에피소드가 겹칩니다.")

    applied = replace(config, enabled=True, save_timeseries=True)
    parent = output_root / dataset.name / applied.method
    parent.mkdir(parents=True, exist_ok=True)
    destination = parent / ("test" if test_export else f"fold_{fold}" if fold is not None else "development")
    destination.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix=".staging-", dir=parent) as temporary:
        stage = Path(temporary)
        backup = stage / ".backup"
        backup.mkdir()
        for label in LABEL_FOLDERS.values():
            (stage / label).mkdir()
        with (stage / "augmentation_manifest.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = [
                "source_episode_id", "source_path", "augmented_path",
                "label", "copy", "working_hand", "episode_identity", "seed_entropy",
                "insertion_plan", "duration_increase_seconds", "plan_retries",
            ]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for index, source in enumerate(sources, 1):
                original = pd.read_csv(source.path)
                try:
                    selected = resolve_episode_hand(source.path, feature_config)
                    identity = episode_key(source.path)
                    used_plans = set()
                    for copy in range(1, applied.copies_per_original + 1):
                        rng, entropy = copy_rng(applied.seed, identity, copy)
                        relative = Path(LABEL_FOLDERS[source.label]) / (
                            f"{index:04d}_{source.path.stem}_aug{copy:03d}.csv"
                        )
                        augmented = (augment_frame(original, selected, applied, rng, used_plans)
                                     if applied.method == "local_time_warp"
                                     else augment_frame(original, selected, applied, rng))
                        augmented.to_csv(stage / relative, index=False)
                        writer.writerow({
                            "source_episode_id": source.episode_id,
                            "source_path": str(source.path),
                            "augmented_path": relative.as_posix(),
                            "label": source.label,
                            "copy": copy,
                            "working_hand": selected.hand,
                            "episode_identity": identity,
                            "seed_entropy": json.dumps(entropy),
                            "insertion_plan": json.dumps(augmented.attrs["local_time_warp"]) if applied.method == "local_time_warp" else "",
                            "duration_increase_seconds": augmented.attrs.get("duration_increase_seconds", ""),
                            "plan_retries": augmented.attrs.get("plan_attempt", ""),
                        })
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"{source.path}: 증강 실패: {exc}") from exc

        metadata = {
            "dataset": asdict(dataset),
            "development_manifest": str(development),
            "train_manifest": None if test_export else str(train),
            "source_manifest": str(test if test_export else train),
            "source_split": "test" if test_export else "fold_train" if fold is not None else "development",
            "purpose": "external_sharing_only" if test_export else "training",
            "fold": fold,
            "source_episodes": len(sources),
            "augmented_episodes": len(sources) * applied.copies_per_original,
            "augmentation": asdict(applied),
            "feature_config": asdict(feature_config),
            **({"shared_time_axis": True} if applied.method == "local_time_warp" else {
                "noise_channels": ["state", "action"],
                "shared_noise_between_channels": True,
            }),
        }
        (stage / "augmentation_config.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
        )
        names = ("fail", "success", "augmentation_manifest.csv", "augmentation_config.json")
        moved_old, moved_new = [], []
        try:
            for name in names:
                target = destination / name
                if target.exists() or target.is_symlink():
                    target.rename(backup / name)
                    moved_old.append(name)
            for name in names:
                (stage / name).rename(destination / name)
                moved_new.append(name)
        except OSError:
            for name in reversed(moved_new):
                (destination / name).rename(stage / name)
            for name in reversed(moved_old):
                (backup / name).rename(destination / name)
            raise

    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("smooth", "jittering", "local_time_warp"), help="저장할 시계열의 증강 방식")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--fold", type=int, help="증강할 Fold Train 번호")
    group.add_argument("--development", action="store_true", help="전체 Development와 모든 Fold Train 생성")
    group.add_argument("--test", action="store_true", help="팀 공유용 Test 증강 CSV 생성 (연구용 평가 제외)")
    args = parser.parse_args()
    try:
        dataset = read_dataset_config()
        config = replace(read_augmentation(), method=args.method)
        folds = [*range(1, dataset.n_splits + 1), None] if args.development else [args.fold]
        for fold in folds:
            if args.test:
                destination = generate(dataset, FEATURE_CONFIG, config, PROJECT_ROOT / "data/augmentation", None,
                                       test_export=True)
            else:
                destination = generate(dataset, FEATURE_CONFIG, config, PROJECT_ROOT / "data/augmentation", fold)
            print(f"증강 CSV 저장 위치: {destination}")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

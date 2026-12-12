"""학습 없이 Development 원본의 증강 시계열 CSV를 생성합니다."""

import argparse
from collections import Counter
import csv
from dataclasses import asdict, dataclass, replace
from datetime import datetime
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from experiment.dataset import DatasetConfig, read_dataset_config
from experiment.paths import PROJECT_ROOT, episode_identity_path, resolve_episode_path
from features.config import FEATURE_CONFIG, FeatureConfig
from features.episode import resolve_episode_hand

from .config import AugmentationConfig, read_augmentation
from .transforms import augment_frame

LABEL_FOLDERS = {0: "fail", 1: "success"}


@dataclass(frozen=True)
class SourceEpisode:
    episode_id: str
    path: Path
    label: int


def read_sources(path: Path, dataset: DatasetConfig, expected: dict[int, int]) -> list[SourceEpisode]:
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
    if actual != expected:
        raise ValueError(f"{path}: 클래스별 에피소드 수가 설정과 다릅니다: {dict(actual)} / {expected}")
    return sorted(sources, key=lambda source: source.episode_id)


def generate(
    dataset: DatasetConfig,
    feature_config: FeatureConfig,
    config: AugmentationConfig,
    output_root: Path,
) -> Path:
    """출처와 설정을 남기고, 모든 CSV가 성공한 경우에만 결과 폴더를 게시합니다."""
    raise ValueError("증강은 Fold Train에서만 허용됩니다. CV 설정에서 증강을 선택하세요.")

    development = dataset.split_path / "development.csv"
    test = dataset.split_path / "test.csv"
    sources = read_sources(development, dataset, dataset.development_counts)
    test_sources = read_sources(test, dataset, dataset.test_label_counts)
    if (
        {source.episode_id for source in sources} & {source.episode_id for source in test_sources}
        or {episode_identity_path(source.path) for source in sources}
        & {episode_identity_path(source.path) for source in test_sources}
    ):
        raise ValueError("Development와 Test 에피소드가 겹쳐 증강할 수 없습니다.")

    applied = replace(config, enabled=True, save_timeseries=True)
    rng = np.random.default_rng(applied.seed)
    parent = output_root / dataset.name / applied.method
    parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".staging-", dir=parent) as temporary:
        stage = Path(temporary)
        for label in LABEL_FOLDERS.values():
            (stage / label).mkdir()
        with (stage / "augmentation_manifest.csv").open("w", encoding="utf-8", newline="") as stream:
            fields = [
                "source_episode_id", "source_path", "augmented_path",
                "label", "copy", "working_hand",
            ]
            writer = csv.DictWriter(stream, fieldnames=fields)
            writer.writeheader()
            for index, source in enumerate(sources, 1):
                original = pd.read_csv(source.path)
                try:
                    selected = resolve_episode_hand(source.path, feature_config)
                    for copy in range(1, applied.copies_per_original + 1):
                        relative = Path(LABEL_FOLDERS[source.label]) / (
                            f"{index:04d}_{source.path.stem}_aug{copy:03d}.csv"
                        )
                        augmented = augment_frame(original, selected, applied, rng)
                        augmented.to_csv(stage / relative, index=False)
                        writer.writerow({
                            "source_episode_id": source.episode_id,
                            "source_path": str(source.path),
                            "augmented_path": relative.as_posix(),
                            "label": source.label,
                            "copy": copy,
                            "working_hand": selected.hand,
                        })
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"{source.path}: 증강 실패: {exc}") from exc

        metadata = {
            "dataset": asdict(dataset),
            "development_manifest": str(development),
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
        destination = parent / datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
        if destination.exists():
            raise FileExistsError(destination)
        stage.rename(destination)

    return destination


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("method", choices=("smooth", "jittering", "local_time_warp"), help="저장할 시계열의 증강 방식")
    args = parser.parse_args()
    try:
        destination = generate(
            read_dataset_config(), FEATURE_CONFIG, replace(read_augmentation(), method=args.method),
            PROJECT_ROOT / "data/augmentation",
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"증강 CSV 저장 위치: {destination}")


if __name__ == "__main__":
    main()

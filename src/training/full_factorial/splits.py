"""원본 에피소드 단위로 분할의 누락과 중복을 확인합니다."""

from collections import Counter
from pathlib import Path

import pandas as pd

from experiment.paths import episode_identity_path


def manifest_identities(frame, raw_dir: Path):
    """변환본 경로 및 manifest ID가 원본 에피소드와 일치하는지 검사합니다."""
    required = {"episode_id", "path", "label"}
    if not required.issubset(frame.columns) or frame.empty:
        raise ValueError("manifest에 episode_id, path, label이 필요합니다.")
    root = raw_dir.resolve()
    identities = {}
    for row in frame.itertuples(index=False):
        path = Path(row.path).resolve()
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Data1 원본 경로가 아닙니다: {path}")
        relative = path.relative_to(root)
        if len(relative.parts) != 2 or relative.parts[0] not in ("fail", "success"):
            raise ValueError(f"잘못된 원본 경로입니다: {path}")
        label = {"fail": 0, "success": 1}[relative.parts[0]]
        if row.label != label or row.episode_id != f"data1/{relative.as_posix()}":
            raise ValueError(f"에피소드 ID 또는 라벨이 일치하지 않습니다: {path}")
        identity = str(episode_identity_path(path))
        if identity in identities:
            raise ValueError(f"중복 원본 에피소드입니다: {identity}")
        identities[identity] = label
    return identities


def validate_partition(development, test, folds, raw_dir):
    """각 원본이 정확한 집합에 속하고 Valid에 한 번만 등장하는지 확인합니다."""
    dev = manifest_identities(development, raw_dir)
    held_out = manifest_identities(test, raw_dir)
    if dev.keys() & held_out.keys():
        raise ValueError("Development와 Test의 원본 에피소드가 겹칩니다.")
    if Counter(dev.values()) != {1: 23, 0: 17}:
        raise ValueError("Development 클래스 개수가 다릅니다.")
    if Counter(held_out.values()) != {1: 4, 0: 4}:
        raise ValueError("Test 클래스 개수가 다릅니다.")
    if len(folds) != 5:
        raise ValueError("Fold는 5개가 필요합니다.")
    validation_counts = Counter()
    for index, (train, valid) in enumerate(folds, start=1):
        train_ids = manifest_identities(train, raw_dir)
        valid_ids = manifest_identities(valid, raw_dir)
        if train_ids.keys() & valid_ids.keys():
            raise ValueError("Train과 Valid의 원본 에피소드가 겹칩니다.")
        if (train_ids | valid_ids) != dev or len(train_ids) != 32 or len(valid_ids) != 8:
            raise ValueError("Fold가 Development를 올바르게 분할하지 않습니다.")
        if set(train_ids.values()) != {0, 1} or set(valid_ids.values()) != {0, 1}:
            raise ValueError("Fold의 각 집합에 두 클래스가 필요합니다.")
        expected_valid = {1: 5, 0: 3} if index <= 3 else {1: 4, 0: 4}
        if Counter(valid_ids.values()) != expected_valid:
            raise ValueError(f"Fold {index}의 Valid 클래스 개수가 다릅니다.")
        validation_counts.update(valid_ids.keys())
    if set(validation_counts) != set(dev) or any(n != 1 for n in validation_counts.values()):
        raise ValueError("각 Development 에피소드는 Valid에 한 번씩 필요합니다.")


def read_partition(directory: Path, raw_dir: Path):
    development = pd.read_csv(directory / "development.csv")
    test = pd.read_csv(directory / "test.csv")
    folds = [
        (pd.read_csv(directory / f"fold_{i}/train.csv"),
         pd.read_csv(directory / f"fold_{i}/valid.csv"))
        for i in range(1, 6)
    ]
    validate_partition(development, test, folds, raw_dir)
    return development, test, folds


def prepare_partition(seed: int, directory: Path, raw_dir: Path, existing_seed_42: Path):
    """Seed 42 원본을 재사용하고 43·44는 새 경로에 분할을 저장합니다."""
    if seed == 42:
        read_partition(existing_seed_42, raw_dir)
        return existing_seed_42
    if seed not in (43, 44):
        raise ValueError("허용되지 않은 split seed입니다.")
    import json
    import os
    import tempfile

    from dataset_split import splitter

    if splitter.RAW_DIR.resolve() != raw_dir.resolve():
        raise ValueError("분할기 데이터 경로와 Data1 원본 경로가 다릅니다.")
    episodes = splitter.collect_episodes()
    test, development, folds = splitter.create_splits(episodes, seed=seed)
    splitter.validate_splits(episodes, test, development, folds)

    def check_existing(path):
        current_development, current_test, current_folds = read_partition(path, raw_dir)
        expected = [development, test]
        current = [current_development, current_test]
        for fold, (train, valid) in zip(folds, current_folds):
            expected.extend((fold['train'], fold['valid']))
            current.extend((train, valid))
        for rows, frame in zip(expected, current):
            expected_mapping = {row['episode_id']: (row['path'], row['label']) for row in rows}
            actual_mapping = {
                row.episode_id: (row.path, row.label)
                for row in frame.itertuples(index=False)
            }
            if expected_mapping != actual_mapping:
                raise ValueError('기존 분할이 현재 seed의 원본 분할과 다릅니다.')
        metadata = json.loads((path / 'metadata.json').read_text(encoding='utf-8'))
        if metadata.get('seed') != seed or metadata.get('source_files') != episodes:
            raise ValueError('기존 분할의 seed 또는 원본 해시가 현재 값과 다릅니다.')

    if directory.exists():
        check_existing(directory)
        return directory

    directory.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".seed_{seed}_", dir=directory.parent) as temporary:
        staging = Path(temporary) / "split"
        staging.mkdir()
        splitter.save_manifest(staging / "development.csv", development)
        splitter.save_manifest(staging / "test.csv", test)
        for fold in folds:
            target = staging / f"fold_{fold['fold']}"
            target.mkdir()
            splitter.save_manifest(target / "train.csv", fold["train"])
            splitter.save_manifest(target / "valid.csv", fold["valid"])
        metadata = {
            "seed": seed,
            "n_splits": splitter.N_SPLITS,
            "labels": splitter.LABELS,
            "expected_counts": splitter.EXPECTED_COUNTS,
            "test_counts": splitter.TEST_COUNTS,
            "source_files": episodes,
        }
        (staging / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        read_partition(staging, raw_dir)
        os.rename(staging, directory)
    return directory

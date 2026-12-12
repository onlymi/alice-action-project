import csv
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from .config import (
    DATASET_CONFIG,
    EXPECTED_COUNTS,
    LABELS,
    N_SPLITS,
    PROJECT_ROOT,
    RAW_DIR,
    SEED,
    SPLIT_DIR,
    TEST_COUNTS,
)


def calculate_hash(path: Path) -> str:
    """파일 내용이 완전히 같은지 확인하기 위한 해시를 계산합니다."""
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def collect_episodes() -> list[dict]:
    """클래스별 원본 CSV 정보를 수집합니다."""
    episodes = []
    seen_hashes = {}

    for class_name, label in LABELS.items():
        class_dir = RAW_DIR / class_name

        if not class_dir.is_dir():
            raise FileNotFoundError(
                f"원본 폴더가 없습니다: {class_dir}"
            )

        # 정렬 후 섞어야 파일 탐색 순서에 영향을 받지 않습니다.
        csv_paths = sorted(class_dir.glob("*.csv"))
        expected_count = EXPECTED_COUNTS[class_name]

        if len(csv_paths) != expected_count:
            raise ValueError(
                f"{class_name}: "
                f"예상 파일 수는 {expected_count}개이지만 "
                f"실제로는 {len(csv_paths)}개입니다."
            )

        for path in csv_paths:
            if path.stat().st_size == 0:
                raise ValueError(f"빈 파일입니다: {path}")

            file_hash = calculate_hash(path)

            if file_hash in seen_hashes:
                raise ValueError(
                    "내용이 완전히 동일한 CSV가 있습니다. "
                    "원본 데이터를 확인해 주세요.\n"
                    f"첫 번째: {seen_hashes[file_hash]}\n"
                    f"두 번째: {path}"
                )

            seen_hashes[file_hash] = str(path)

            episodes.append({
                "episode_id": f"{DATASET_CONFIG.name}/{path.relative_to(RAW_DIR).as_posix()}",
                "path": (path.relative_to(PROJECT_ROOT).as_posix() if path.is_relative_to(PROJECT_ROOT) else str(path)),
                "label": label,
                "sha256": file_hash,
            })

    return episodes


def create_splits(episodes: list[dict], *, seed: int | None = None):
    """고정 Test와 Development의 교차검증 분할을 만듭니다."""
    rng = random.Random(SEED if seed is None else seed)

    test = []
    development = []
    valid_buckets = [[] for _ in range(N_SPLITS)]

    cursor = 0

    for class_name, label in LABELS.items():
        class_episodes = [
            episode
            for episode in episodes
            if episode["label"] == label
        ]

        rng.shuffle(class_episodes)

        test_count = TEST_COUNTS[class_name]

        if not 0 < test_count < len(class_episodes):
            raise ValueError(
                f"{class_name}: Test 개수는 1 이상이며 "
                "클래스 전체 개수보다 작아야 합니다."
            )

        class_test = class_episodes[:test_count]
        class_development = class_episodes[test_count:]

        if len(class_development) < N_SPLITS:
            raise ValueError(
                f"{class_name}: 모든 Fold의 Valid에 이 클래스를 "
                "포함하기 위한 데이터가 부족합니다."
            )

        test.extend(class_test)
        development.extend(class_development)

        # 클래스별 데이터를 차례로 배정하되,
        # 클래스가 바뀌어도 배정 위치를 이어갑니다.
        for episode in class_development:
            valid_buckets[cursor % N_SPLITS].append(episode)
            cursor += 1

    folds = []

    for fold_number, valid in enumerate(valid_buckets, start=1):
        valid_ids = {
            episode["episode_id"]
            for episode in valid
        }

        train = [
            episode
            for episode in development
            if episode["episode_id"] not in valid_ids
        ]

        folds.append({
            "fold": fold_number,
            "train": train,
            "valid": valid,
        })

    return test, development, folds


def validate_splits(episodes, test, development, folds):
    """중복, 누락, 클래스별 개수와 검증 횟수를 확인합니다."""
    def get_ids(rows):
        return {row["episode_id"] for row in rows}

    def require(condition, message):
        if not condition:
            raise ValueError(message)

    all_ids = get_ids(episodes)
    test_ids = get_ids(test)
    development_ids = get_ids(development)

    require(
        len(all_ids) == len(episodes),
        "에피소드 ID가 중복되어 있습니다.",
    )
    require(
        test_ids.isdisjoint(development_ids),
        "Test와 Development가 겹칩니다.",
    )
    require(
        test_ids | development_ids == all_ids,
        "전체 데이터 분할에 누락이 있습니다.",
    )
    require(
        len(folds) == N_SPLITS,
        "Fold 개수가 설정과 다릅니다.",
    )
    require(
        len(test) == sum(TEST_COUNTS.values()),
        "Test 전체 개수가 설정과 다릅니다.",
    )

    for class_name, label in LABELS.items():
        actual_test_count = sum(
            row["label"] == label for row in test
        )

        require(
            actual_test_count == TEST_COUNTS[class_name],
            f"{class_name}: Test 개수가 설정과 다릅니다.",
        )

    valid_counts = Counter()
    valid_sizes = []

    for fold in folds:
        train_ids = get_ids(fold["train"])
        valid_ids = get_ids(fold["valid"])
        fold_number = fold["fold"]

        require(
            train_ids.isdisjoint(valid_ids),
            f"Fold {fold_number}: Train과 Valid가 겹칩니다.",
        )
        require(
            (train_ids | valid_ids).isdisjoint(test_ids),
            f"Fold {fold_number}: Test가 포함되어 있습니다.",
        )
        require(
            train_ids | valid_ids == development_ids,
            f"Fold {fold_number}: Development에 누락이 있습니다.",
        )

        valid_counts.update(valid_ids)
        valid_sizes.append(len(fold["valid"]))

    require(
        set(valid_counts) == development_ids
        and all(count == 1 for count in valid_counts.values()),
        "각 Development 에피소드는 Valid에 정확히 한 번 "
        "포함되어야 합니다.",
    )
    require(
        max(valid_sizes) - min(valid_sizes) <= 1,
        "Fold별 Valid 개수가 균등하지 않습니다.",
    )


def save_manifest(path: Path, episodes: list[dict]):
    """원본 CSV 경로와 정답을 목록 파일로 저장합니다."""
    fields = ["episode_id", "path", "label"]

    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()

        for episode in sorted(
            episodes,
            key=lambda row: row["episode_id"],
        ):
            writer.writerow({
                field: episode[field]
                for field in fields
            })


def summarize(episodes: list[dict]) -> dict:
    """전체 개수와 클래스별 개수를 계산합니다."""
    summary = {"total": len(episodes)}

    for class_name, label in LABELS.items():
        summary[class_name] = sum(
            episode["label"] == label
            for episode in episodes
        )

    return summary


def run():
    # 기존 Test 분할을 실수로 바꾸지 않도록 보호합니다.
    if SPLIT_DIR.exists() and any(SPLIT_DIR.iterdir()):
        raise FileExistsError(
            f"분할 결과 폴더에 파일이 이미 있습니다: {SPLIT_DIR}\n"
            "기존 분할을 사용해 주세요. "
            "새 분할이 필요하면 SPLIT_DIR을 새 경로로 설정해 주세요."
        )

    episodes = collect_episodes()
    test, development, folds = create_splits(episodes)

    validate_splits(episodes, test, development, folds)

    SPLIT_DIR.mkdir(parents=True, exist_ok=True)

    save_manifest(SPLIT_DIR / "test.csv", test)
    save_manifest(SPLIT_DIR / "development.csv", development)

    for fold in folds:
        fold_dir = SPLIT_DIR / f"fold_{fold['fold']}"
        fold_dir.mkdir(parents=True, exist_ok=True)

        save_manifest(fold_dir / "train.csv", fold["train"])
        save_manifest(fold_dir / "valid.csv", fold["valid"])

    from dataclasses import asdict
    metadata = {
        "dataset": asdict(DATASET_CONFIG),
        "seed": SEED,
        "n_splits": N_SPLITS,
        "labels": LABELS,
        "expected_counts": EXPECTED_COUNTS,
        "test_counts": TEST_COUNTS,
        "test": summarize(test),
        "development": summarize(development),
        "total": summarize(episodes),
        "folds": [
            {
                "fold": fold["fold"],
                "train": summarize(fold["train"]),
                "valid": summarize(fold["valid"]),
            }
            for fold in folds
        ],
        "source_files": episodes,
    }

    with (SPLIT_DIR / "metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metadata, file, ensure_ascii=False, indent=2)

    print(f"분할 목록 저장 완료: {SPLIT_DIR}")
    print(f"Test: {summarize(test)}")
    print(f"Development: {summarize(development)}")

    for fold in folds:
        print(
            f"Fold {fold['fold']} | "
            f"Train: {summarize(fold['train'])} | "
            f"Valid: {summarize(fold['valid'])}"
        )

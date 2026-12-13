"""기존 data1·data2 분할을 data/raw/combine의 복사본에 연결합니다."""

import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/splits_combined"
LABEL_FOLDERS = {0: "fail", 1: "success"}
DATASETS = ("data1", "data2")


def read_pair(relative: str, root: Path = ROOT) -> pd.DataFrame:
    tables: list[pd.DataFrame] = []
    required = ["episode_id", "path", "label"]
    for dataset in DATASETS:
        source = root / "data" / f"splits_{dataset}" / relative
        table = pd.read_csv(source)
        if not set(required).issubset(table.columns):
            raise ValueError(f"{source}: 필요한 컬럼은 {required}입니다.")
        paths: list[str] = []
        for episode_id, original, label in table[required].itertuples(index=False, name=None):
            if not isinstance(original, str) or label not in LABEL_FOLDERS:
                raise ValueError(f"{source}: 에피소드 경로 또는 라벨이 잘못되었습니다.")
            folder = LABEL_FOLDERS[label]
            original_path = Path(original)
            expected = root / "data/raw" / dataset / folder / original_path.name
            if (root / original_path).resolve() != expected.resolve() or not re.fullmatch(
                r"episode_[0-9]+\.csv", original_path.name,
            ):
                raise ValueError(f"{source}: 원본 경로와 라벨을 확인하세요: {original}")
            if episode_id != f"{dataset}/{folder}/{original_path.name}":
                raise ValueError(f"{source}: 원본 경로와 에피소드 ID가 일치하지 않습니다: {episode_id}")
            combined_path = root / "data/raw/combine" / folder / f"{dataset}_{original_path.name}"
            if not combined_path.is_file():
                raise ValueError(f"{source}: 통합 복사본이 없습니다: {combined_path}")
            paths.append(combined_path.relative_to(root).as_posix())
        tables.append(table[required].assign(path=paths, dataset=dataset))
    result = pd.concat(tables, ignore_index=True)
    if result["path"].duplicated().any() or result["episode_id"].duplicated().any():
        raise ValueError(f"{relative}: 중복 에피소드가 있습니다.")
    return result


def build_manifests(root: Path = ROOT) -> dict[str, pd.DataFrame]:
    development, test = read_pair("development.csv", root), read_pair("test.csv", root)
    dev_labels = dict(zip(development["path"], development["label"], strict=True))
    dev_paths, test_paths = set(dev_labels), set(test["path"])
    if dev_paths & test_paths or (len(dev_paths), len(test_paths)) != (75, 16):
        raise ValueError("Development 75개와 Test 16개의 구성 또는 중복을 확인하세요.")
    raw = root / "data/raw/combine"
    available = {path.relative_to(root).as_posix() for folder in LABEL_FOLDERS.values()
                 for path in (raw / folder).glob("*.csv") if path.is_file()}
    if available != dev_paths | test_paths:
        raise ValueError("통합 원본 CSV 목록과 기존 Development·Test 목록이 일치하지 않습니다.")
    tables = {"development.csv": development, "test.csv": test}
    covered: set[str] = set()
    for fold in range(1, 6):
        train_path, valid_path = f"fold_{fold}/train.csv", f"fold_{fold}/valid.csv"
        train, valid = read_pair(train_path, root), read_pair(valid_path, root)
        train_paths, valid_paths = set(train["path"]), set(valid["path"])
        fold_rows = pd.concat([train, valid], ignore_index=True)
        fold_labels = dict(zip(fold_rows["path"], fold_rows["label"], strict=True))
        if train_paths & valid_paths or fold_labels != dev_labels or covered & valid_paths:
            raise ValueError(f"Fold {fold}: Development 구성·라벨 또는 Valid 중복을 확인하세요.")
        covered.update(valid_paths)
        tables.update({train_path: train, valid_path: valid})
    if covered != dev_paths:
        raise ValueError("모든 Development가 정확히 한 번씩 Valid에 들어가야 합니다.")
    return tables


def main() -> None:
    for name, table in build_manifests().items():
        path = OUTPUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".tmp")
        table.to_csv(temporary, index=False)
        temporary.replace(path)
    print(f"{OUTPUT}: Development 75개, 기존 Test 16개, 5-fold")


if __name__ == "__main__":
    main()

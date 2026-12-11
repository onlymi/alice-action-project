"""기존 data1·data2 분할을 합쳐 통합 실험용 목록을 생성합니다."""

from pathlib import Path

import pandas as pd

from export_sim_format import ROOT, SIM, SPLITS, main as export_data1

OUTPUT = ROOT / "data/splits_combined"


def read_pair(relative):
    tables = []
    for dataset, source, raw in (
        ("data1", SPLITS, SIM),
        ("data2", ROOT / "data/splits_data2", ROOT / "data/raw/data2"),
    ):
        table = pd.read_csv(source / relative)
        paths = [(ROOT / item).resolve() for item in table["path"]]
        if any(not path.is_relative_to(raw) or not path.is_file() for path in paths):
            raise ValueError(f"{dataset}/{relative}: 원본 경로를 확인하세요.")
        if any(path.parent.name != {0: "fail", 1: "success"}.get(label)
               for path, label in zip(paths, table["label"], strict=True)):
            raise ValueError(f"{dataset}/{relative}: 라벨과 원본 폴더가 다릅니다.")
        table["path"] = [path.relative_to(ROOT).as_posix() for path in paths]
        tables.append(table.assign(dataset=dataset))
    result = pd.concat(tables, ignore_index=True)
    if result["path"].duplicated().any() or result["episode_id"].duplicated().any():
        raise ValueError(f"{relative}: 중복 에피소드가 있습니다.")
    return result


def main():
    export_data1()
    development, test = read_pair("development.csv"), read_pair("test.csv")
    dev_paths, test_paths = set(development["path"]), set(test["path"])
    if dev_paths & test_paths or (len(dev_paths), len(test_paths)) != (75, 16):
        raise ValueError("Development 75개와 Test 16개의 구성 또는 중복을 확인하세요.")
    tables = {"development.csv": development, "test.csv": test}
    covered = set()
    for fold in range(1, 6):
        train_path, valid_path = f"fold_{fold}/train.csv", f"fold_{fold}/valid.csv"
        train, valid = read_pair(train_path), read_pair(valid_path)
        train_paths, valid_paths = set(train["path"]), set(valid["path"])
        if train_paths & valid_paths or train_paths | valid_paths != dev_paths or covered & valid_paths:
            raise ValueError(f"Fold {fold}: Development 구성이나 Valid 중복을 확인하세요.")
        covered.update(valid_paths)
        tables.update({train_path: train, valid_path: valid})
    if covered != dev_paths:
        raise ValueError("모든 Development가 정확히 한 번씩 Valid에 들어가야 합니다.")
    for name, table in tables.items():
        path = OUTPUT / name
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_suffix(".tmp")
        table.to_csv(temporary, index=False)
        temporary.replace(path)
    print(f"{OUTPUT}: Development 75개, 기존 Test 16개, 5-fold")


if __name__ == "__main__":
    main()

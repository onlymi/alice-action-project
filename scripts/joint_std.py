"""두 데이터셋의 원본 관절값 표준편차를 CSV로 저장합니다."""

import argparse
from datetime import datetime
from pathlib import Path
import json
from statistics import pstdev, stdev

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def read_column_mapping(path: Path) -> dict[str, str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"{path}: 관절 매핑은 JSON 객체여야 합니다.")
    mapping: dict[str, str] = {}
    for canonical, original in raw.items():
        if not isinstance(canonical, str) or not canonical.strip() or not isinstance(original, str) or not original.strip():
            raise ValueError(f"{path}: 관절 매핑에는 비어 있지 않은 문자열 키와 값이 필요합니다.")
        mapping[canonical] = original
    return mapping


def episode_rows(files, columns, mapping, ddof):
    """에피소드 한 개를 26개 관절 표준편차가 있는 한 행으로 변환합니다."""
    calculate_std = pstdev if ddof == 0 else stdev
    for path, split in files:
        frame = pd.read_csv(path)
        original_columns = [mapping.get(column, column) for column in columns]
        joints = frame[original_columns].to_numpy(dtype=float)
        if len(joints) < 2 or not np.isfinite(joints).all():
            raise ValueError(f"{path}: 유한한 관절값이 두 행 이상 필요합니다.")
        yield {
            "path": path.relative_to(ROOT).as_posix(),
            "split": split,
            "label": path.parent.name,
            **{column: calculate_std(values.tolist())
               for column, values in zip(columns, joints.T, strict=True)},
        }


def dataset_files(dataset, split_dir):
    roles = {}
    for split in ("development", "test"):
        for name in pd.read_csv(ROOT / "data" / split_dir / f"{split}.csv")["path"]:
            if not isinstance(name, str) or not name.strip():
                raise ValueError(f"{dataset}/{split}: 비어 있지 않은 에피소드 경로가 필요합니다.")
            path = (ROOT / name).resolve()
            if path in roles:
                raise ValueError(f"{path}: 분할 목록에 중복된 파일입니다.")
            roles[path] = split
    raw = ROOT / "data" / "raw" / dataset
    paths = sorted(path for label in ("fail", "success") for path in (raw / label).glob("*.csv"))
    if set(paths) != roles.keys():
        raise ValueError(f"{dataset}: 원본 파일과 분할 목록이 일치하지 않습니다.")
    return [(path, roles[path]) for path in paths]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, help="새 결과 폴더. 상대 경로는 프로젝트 루트 기준.")
    parser.add_argument("--source", choices=("both", "state", "action"), default="both")
    parser.add_argument("--ddof", type=int, choices=(0, 1), default=0)
    args = parser.parse_args()
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
    output = ROOT / (args.output_dir or Path("outputs/reports") / timestamp)
    mapping = read_column_mapping(ROOT / "config/sim_column_mapping.json")
    sources = ("state", "action") if args.source == "both" else (args.source,)
    datasets = {
        dataset: dataset_files(dataset, split_dir)
        for dataset, split_dir in (("data1", "splits_data1"), ("data2", "splits_data2"))
    }
    results = {}
    for source in sources:
        columns = [column for column in mapping if column.startswith(f"{source}.")]
        if len(columns) != 26 or len({mapping[column] for column in columns}) != 26:
            raise ValueError(f"{source}: 중복 없는 관절 26개가 필요합니다.")

        rows = []
        for dataset, files in datasets.items():
            dataset_mapping = mapping if dataset == "data2" else {}
            rows.extend(
                {"dataset": dataset, **row}
                for row in episode_rows(files, columns, dataset_mapping, args.ddof)
            )
        results[source] = pd.DataFrame(rows)

    output.mkdir(parents=True, exist_ok=False)
    for source, result in results.items():
        path = output / f"episode_joint_std_{source}_ddof{args.ddof}.csv"
        result.to_csv(path, index=False, encoding="utf-8-sig")
        print(f"{path} ({len(result):,}행, 관절 26개)")


if __name__ == "__main__":
    main()

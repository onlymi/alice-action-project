"""기존 특징 CSV에 선택한 한 가지 비지도 군집화를 적용합니다."""
import argparse
from pathlib import Path

import pandas as pd

from models.clustering import cluster_features
from experiment.settings import read_settings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="분석 범위의 행만 포함한 기존 특징 CSV")
    parser.add_argument("--features", nargs="+", required=True, help="군집화에 사용할 특징 열")
    parser.add_argument("--n-clusters", type=int, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        features = args.features
        if len(set(features)) != len(features) or {"label", "episode_id", "path"} & set(features):
            raise ValueError("특징 열의 중복 또는 라벨·식별 열 선택을 확인하세요.")
        if args.output.exists():
            raise FileExistsError(f"기존 출력 파일이 있습니다: {args.output}")
        frame = pd.read_csv(args.input, dtype={"episode_id": str})
        missing = set(features) - set(frame.columns)
        if missing:
            raise ValueError(f"입력 CSV에 없는 특징 열: {sorted(missing)}")
        model = read_settings().get("model") or {}
        method = model.get("name")
        assignments = cluster_features(
            frame[features].to_numpy(dtype=float), method=method,
            n_clusters=args.n_clusters, seed=args.seed,
        )
        result = pd.DataFrame({"input_row": range(len(frame))})
        if "episode_id" in frame:
            result["episode_id"] = frame["episode_id"]
        for name, clusters in assignments.items():
            result[name] = clusters
        args.output.parent.mkdir(parents=True, exist_ok=True)
        result.to_csv(args.output, index=False, mode="x")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"군집화 중단: {exc}\n")
    print(args.output)


if __name__ == "__main__":
    main()

"""Data1 전체 조합의 개별 및 배치 실행 명령."""

import argparse


def main():
    parser = argparse.ArgumentParser(description="Data1 전체 조합 실험")
    parser.add_argument("mode", choices=("individual-cv", "batch-cv", "individual-test", "batch-test"))
    parser.add_argument("--seed", type=int, choices=(42, 43, 44))
    parser.add_argument("--group", choices=("group1", "group2", "group3"))
    parser.add_argument("--model", choices=("logistic_regression_l2", "rbf_svm"))
    parser.add_argument("--method", choices=("none", "jittering", "smooth", "local_time_warp"))
    parser.add_argument("--copies", type=int, choices=(0, 1, 3, 5))
    args = parser.parse_args()
    values = (args.seed, args.group, args.model, args.method, args.copies)
    individual = args.mode.startswith("individual")
    if individual and any(value is None for value in values):
        parser.error("개별 실행에는 --seed, --group, --model, --method, --copies가 필요합니다.")
    if not individual and any(value is not None for value in values):
        parser.error("배치 실행에는 개별 조건을 지정할 수 없습니다.")

    from .conditions import Condition
    from .runner import run
    from training import runner as baseline

    try:
        selected = Condition(*values) if individual else None
        run(baseline, "cv" if args.mode.endswith("cv") else "test", selected)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"실험 중단: {exc}\n")


if __name__ == "__main__":
    main()

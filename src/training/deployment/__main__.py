"""Fit and save an environment-specific deployment pipeline."""
import argparse
from pathlib import Path

from .runner import train_deployment


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(train_deployment(args.config))
    except (ValueError, OSError) as exc:
        parser.exit(1, f"배포 학습 중단: {exc}\n")


if __name__ == "__main__":
    main()

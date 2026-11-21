import argparse
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    recall_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

import sys
import traceback
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime
from typing import TextIO


# 파일 위치: 프로젝트/src/train_baseline.py
PROJECT_ROOT = Path(__file__).resolve().parents[1]

SPLIT_DIR = PROJECT_ROOT / "data" / "splits"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "baseline"

PATH_COLUMN = "path"
LABEL_COLUMN = "label"


def read_joint_columns() -> list[str]:
    """사용할 관절 컬럼명 26개를 읽습니다."""
    path = PROJECT_ROOT / "data" / "joint_columns.txt"

    columns = [
        line.strip()
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip()
    ]

    if len(columns) != 26 or len(set(columns)) != 26:
        raise ValueError(
            "joint_columns.txt에 서로 다른 관절 컬럼명 26개가 필요합니다."
        )

    return columns


def read_manifest(path: Path) -> pd.DataFrame:
    """분할 CSV를 읽고 경로·라벨을 검사합니다."""
    df = pd.read_csv(path)

    required = [PATH_COLUMN, LABEL_COLUMN]

    if not set(required).issubset(df.columns):
        raise ValueError(
            f"{path}: 필요한 컬럼은 {required}입니다."
        )

    if df.empty or df[required].isna().any().any():
        raise ValueError(
            f"{path}: 빈 목록 또는 누락된 값이 있습니다."
        )

    if not df[LABEL_COLUMN].isin([0, 1]).all():
        raise ValueError(
            f"{path}: label은 실패=0, 성공=1이어야 합니다."
        )

    df = df.copy()
    df[LABEL_COLUMN] = df[LABEL_COLUMN].astype(int)

    def resolve_path(value: object) -> str:
        episode_path = Path(str(value))

        if not episode_path.is_absolute():
            episode_path = PROJECT_ROOT / episode_path

        return str(episode_path.resolve())

    df[PATH_COLUMN] = df[PATH_COLUMN].map(resolve_path)

    if df[PATH_COLUMN].duplicated().any():
        raise ValueError(
            f"{path}: 중복된 에피소드 경로가 있습니다."
        )

    for filename in df[PATH_COLUMN]:
        if not Path(filename).is_file():
            raise FileNotFoundError(filename)

    return df.reset_index(drop=True)


def extract_features(
    path: str,
    joint_columns: list[str],
) -> np.ndarray:
    """
    에피소드 하나의 T×26 시계열에서 104개 특징을 추출합니다.

    특징 순서:
    1. 관절별 평균 26개
    2. 관절별 표준편차 26개
    3. 관절별 최솟값 26개
    4. 관절별 최댓값 26개
    """
    df = pd.read_csv(path)

    missing = set(joint_columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"{path}: 관절 컬럼이 없습니다: {sorted(missing)}"
        )

    q = df[joint_columns].to_numpy(dtype=np.float64)

    if q.shape[0] < 2:
        raise ValueError(
            f"{path}: 최소 2개 시점이 필요합니다."
        )

    if not np.isfinite(q).all():
        raise ValueError(
            f"{path}: NaN 또는 무한대 값이 있습니다."
        )

    return np.concatenate([
        q.mean(axis=0),
        q.std(axis=0, ddof=0),
        q.min(axis=0),
        q.max(axis=0),
    ])


def load_dataset(
    manifest: pd.DataFrame,
    joint_columns: list[str],
) -> tuple[np.ndarray, np.ndarray]:
    """에피소드별 특징을 행으로 쌓아 X, y를 만듭니다."""
    X = np.stack([
        extract_features(path, joint_columns)
        for path in manifest[PATH_COLUMN]
    ])

    y = manifest[LABEL_COLUMN].to_numpy(dtype=np.int64)

    return X, y


def make_model() -> Pipeline:
    """새로운 정규화기와 LDA 모델을 생성합니다."""
    return Pipeline([
        ("scaler", StandardScaler()),
        (
            "lda",
            LinearDiscriminantAnalysis(
                solver="lsqr",
                shrinkage="auto",
            ),
        ),
    ])


def predict_labels(
    model: Pipeline,
    X: np.ndarray,
) -> np.ndarray:
    """
    예측 결과의 타입과 형태를 확인합니다.

    반환값을 ndarray로 명확히 하여
    DataFrame 컬럼 할당 시 타입 경고를 방지합니다.
    """
    prediction = model.predict(X)

    if not isinstance(prediction, np.ndarray):
        raise TypeError(
            "예측 결과는 NumPy 배열이어야 합니다."
        )

    if prediction.ndim != 1:
        raise ValueError(
            "예측 결과는 1차원 배열이어야 합니다."
        )

    if len(prediction) != len(X):
        raise ValueError(
            "에피소드마다 예측값이 하나씩 필요합니다."
        )

    if not np.isin(prediction, [0, 1]).all():
        raise ValueError(
            "예측 라벨은 실패=0, 성공=1이어야 합니다."
        )

    return prediction.astype(np.int64)


def evaluate(
    title: str,
    y_true: np.ndarray,
    y_pred: np.ndarray,
) -> dict[str, float]:
    """평가 지표와 혼동행렬을 출력합니다."""
    metrics = {
        "accuracy": float(
            accuracy_score(y_true, y_pred)
        ),
        "balanced_accuracy": float(
            balanced_accuracy_score(y_true, y_pred)
        ),
        "macro_f1": float(
            f1_score(
                y_true,
                y_pred,
                labels=[0, 1],
                average="macro",
                zero_division=0,
            )
        ),
        "failure_recall": float(
            recall_score(
                y_true,
                y_pred,
                pos_label=0,
                zero_division=0,
            )
        ),
    }

    print(f"\n[{title}]")

    for name, value in metrics.items():
        print(f"{name}: {value:.4f}")

    print("혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]")
    print(confusion_matrix(y_true, y_pred, labels=[0, 1]))

    return metrics


def manifest_mapping(
    df: pd.DataFrame,
) -> dict[str, int]:
    """에피소드 경로와 라벨의 대응 관계를 반환합니다."""
    return {
        str(path): int(label)
        for path, label in zip(
            df[PATH_COLUMN],
            df[LABEL_COLUMN],
        )
    }


def validate_class_counts(
    manifest: pd.DataFrame,
    expected: dict[int, int],
    name: str,
) -> None:
    """클래스별 에피소드 수를 검사합니다."""
    counts = manifest[LABEL_COLUMN].value_counts().to_dict()

    if counts != expected:
        raise ValueError(
            f"{name}: 클래스별 개수가 다릅니다. "
            f"예상={expected}, 실제={counts}"
        )


def run_cv(joint_columns: list[str]) -> None:
    """고정 Test를 사용하지 않고 5-fold 학습·검증을 진행합니다."""
    development = read_manifest(
        SPLIT_DIR / "development.csv"
    )

    validate_class_counts(
        development,
        expected={0: 17, 1: 23},
        name="Development",
    )

    dev_mapping = manifest_mapping(development)

    folds: list[tuple[int, pd.DataFrame, pd.DataFrame]] = []
    all_valid_paths: list[str] = []

    # 학습 전에 모든 Fold를 검사합니다.
    for fold in range(1, 6):
        fold_dir = SPLIT_DIR / f"fold_{fold}"

        train = read_manifest(fold_dir / "train.csv")
        valid = read_manifest(fold_dir / "valid.csv")

        train_paths = set(train[PATH_COLUMN])
        valid_paths = set(valid[PATH_COLUMN])

        if train_paths & valid_paths:
            raise ValueError(
                f"Fold {fold}: Train과 Valid가 겹칩니다."
            )

        combined = pd.concat(
            [train, valid],
            ignore_index=True,
        )

        if manifest_mapping(combined) != dev_mapping:
            raise ValueError(
                f"Fold {fold}: Development의 경로나 라벨과 다릅니다."
            )

        if len(train) != 32 or len(valid) != 8:
            raise ValueError(
                f"Fold {fold}: Train=32개, Valid=8개여야 합니다."
            )

        if set(train[LABEL_COLUMN]) != {0, 1}:
            raise ValueError(
                f"Fold {fold}: Train에 두 클래스가 모두 필요합니다."
            )

        if set(valid[LABEL_COLUMN]) != {0, 1}:
            raise ValueError(
                f"Fold {fold}: Valid에 두 클래스가 모두 필요합니다."
            )

        folds.append((fold, train, valid))
        all_valid_paths.extend(valid[PATH_COLUMN].tolist())

    # 모든 Development 에피소드가 Valid에 정확히 한 번 포함되는지 확인
    if (
        len(all_valid_paths) != len(development)
        or set(all_valid_paths) != set(dev_mapping)
    ):
        raise ValueError(
            "각 Development 에피소드는 Valid에 정확히 한 번 필요합니다."
        )

    fold_scores: list[dict[str, int | float]] = []
    oof_results: list[pd.DataFrame] = []

    for fold, train, valid in folds:
        X_train, y_train = load_dataset(
            train,
            joint_columns,
        )
        X_valid, y_valid = load_dataset(
            valid,
            joint_columns,
        )

        print(f"\n{'=' * 40}")
        print(f"Fold {fold}")
        print(f"Train: {X_train.shape}")
        print(f"Valid: {X_valid.shape}")

        # Fold마다 모델과 정규화기를 새로 만듭니다.
        model = make_model()

        # 정규화 통계와 LDA 모두 Train에서만 학습합니다.
        model.fit(X_train, y_train)

        train_pred = predict_labels(model, X_train)
        print(
            "Train accuracy: "
            f"{accuracy_score(y_train, train_pred):.4f}"
        )

        # 학습에 사용하지 않은 Valid를 평가합니다.
        valid_pred = predict_labels(model, X_valid)

        metrics = evaluate(
            f"Fold {fold} Valid",
            y_valid,
            valid_pred,
        )

        fold_scores.append({
            "fold": fold,
            **metrics,
        })

        result = valid[[PATH_COLUMN, LABEL_COLUMN]].copy()
        result["prediction"] = valid_pred
        result["fold"] = fold
        oof_results.append(result)

    scores = pd.DataFrame(fold_scores)
    oof = pd.concat(oof_results, ignore_index=True)

    print("\n[5-fold 평균 ± 표본 표준편차]")

    metric_names = [
        "accuracy",
        "balanced_accuracy",
        "macro_f1",
        "failure_recall",
    ]

    for name in metric_names:
        mean = float(scores[name].mean())
        std = float(scores[name].std(ddof=1))
        print(f"{name}: {mean:.4f} ± {std:.4f}")

    oof_metrics = evaluate(
        "Development 전체 OOF",
        oof[LABEL_COLUMN].to_numpy(dtype=np.int64),
        oof["prediction"].to_numpy(dtype=np.int64),
    )

    scores.to_csv(
        OUTPUT_DIR / "cv_metrics.csv",
        index=False,
    )
    oof.to_csv(
        OUTPUT_DIR / "oof_predictions.csv",
        index=False,
    )
    pd.DataFrame([oof_metrics]).to_csv(
        OUTPUT_DIR / "oof_metrics.csv",
        index=False,
    )

    print(f"\n검증 결과 저장 위치: {OUTPUT_DIR}")


def run_final_test(joint_columns: list[str]) -> None:
    """Development 전체로 학습한 뒤 고정 Test를 평가합니다."""
    development = read_manifest(
        SPLIT_DIR / "development.csv"
    )
    test = read_manifest(SPLIT_DIR / "test.csv")

    validate_class_counts(
        development,
        expected={0: 17, 1: 23},
        name="Development",
    )
    validate_class_counts(
        test,
        expected={0: 4, 1: 4},
        name="Test",
    )

    if set(development[PATH_COLUMN]) & set(test[PATH_COLUMN]):
        raise ValueError(
            "Development와 Test가 겹칩니다."
        )

    X_dev, y_dev = load_dataset(
        development,
        joint_columns,
    )
    X_test, y_test = load_dataset(
        test,
        joint_columns,
    )

    print(f"Development: {X_dev.shape}")
    print(f"Test: {X_test.shape}")

    model = make_model()

    # Development 40개 전체로 최종 학습합니다.
    model.fit(X_dev, y_dev)

    # 고정 Test 8개로 최종 평가합니다.
    prediction = predict_labels(model, X_test)

    metrics = evaluate(
        "최종 Test",
        y_test,
        prediction,
    )

    pd.DataFrame([metrics]).to_csv(
        OUTPUT_DIR / "test_metrics.csv",
        index=False,
    )

    result = test[[PATH_COLUMN, LABEL_COLUMN]].copy()
    result["prediction"] = prediction
    result.to_csv(
        OUTPUT_DIR / "test_predictions.csv",
        index=False,
    )

    # 정규화기, LDA, 특징 추출 정보를 함께 저장합니다.
    joblib.dump(
        {
            "model": model,
            "joint_columns": joint_columns,
            "feature_order": ["mean", "std", "min", "max"],
            "labels": {"fail": 0, "success": 1},
        },
        OUTPUT_DIR / "model.joblib",
    )

    print(f"\n최종 결과 및 모델 저장 위치: {OUTPUT_DIR}")


class Tee:
    """출력 내용을 터미널과 파일에 동시에 기록합니다."""

    def __init__(self, terminal: TextIO, log_file: TextIO) -> None:
        self.terminal = terminal
        self.log_file = log_file

    def write(self, text: str) -> int:
        self.terminal.write(text)
        self.log_file.write(text)
        return len(text)

    def flush(self) -> None:
        self.terminal.flush()
        self.log_file.flush()


def main() -> None:
    parser = argparse.ArgumentParser(
        description="로봇 성공·실패 분류를 위한 LDA 기준 실험"
    )
    parser.add_argument(
        "mode",
        choices=["cv", "test"],
        help="cv: 5-fold 학습·검증 / test: 최종 학습·테스트",
    )
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    log_dir = OUTPUT_DIR / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)

    started_at = datetime.now().astimezone()

    # 실행마다 다른 이름으로 저장합니다.
    timestamp = started_at.strftime("%Y%m%d_%H%M%S_%f")
    log_path = log_dir / f"{args.mode}_{timestamp}.md"

    status = "실패"

    # x 모드: 같은 이름의 파일이 있으면 덮어쓰지 않습니다.
    with log_path.open("x", encoding="utf-8") as log_file:
        log_file.write("# LDA 기준 실험 로그\n\n")
        log_file.write(
            f"- 시작 시각: {started_at.isoformat(timespec='seconds')}\n"
        )
        log_file.write(f"- 실행 모드: `{args.mode}`\n")
        log_file.write("- 모델: LDA\n")
        log_file.write("- Solver: `lsqr`\n")
        log_file.write("- Shrinkage: `auto`\n")
        log_file.write("- 정규화: `StandardScaler`\n")
        log_file.write("- 특징: 관절별 평균·표준편차·최솟값·최댓값\n")
        log_file.write("- 증강: 없음\n\n")

        # Markdown에서 콘솔 출력 형태를 유지합니다.
        log_file.write("## 실행 출력\n\n```text\n")
        log_file.flush()

        stdout_tee = Tee(sys.stdout, log_file)
        stderr_tee = Tee(sys.stderr, log_file)

        try:
            with (
                redirect_stdout(stdout_tee),
                redirect_stderr(stderr_tee),
            ):
                try:
                    joint_columns = read_joint_columns()

                    print(f"관절 컬럼 수: {len(joint_columns)}")
                    print(f"특징 수: {len(joint_columns) * 4}")
                    print("\n사용한 관절 컬럼:")

                    for column in joint_columns:
                        print(f"- {column}")

                    if args.mode == "cv":
                        run_cv(joint_columns)
                    else:
                        run_final_test(joint_columns)

                    status = "성공"

                except Exception:
                    # 오류 내용도 화면과 로그에 함께 기록합니다.
                    traceback.print_exc()
                    raise SystemExit(1)

                except KeyboardInterrupt:
                    status = "사용자 중단"
                    print("\n사용자가 실행을 중단했습니다.")
                    raise SystemExit(130)

        finally:
            finished_at = datetime.now().astimezone()
            elapsed = (finished_at - started_at).total_seconds()

            log_file.write("\n```\n\n")
            log_file.write("## 실행 상태\n\n")
            log_file.write(f"- 상태: {status}\n")
            log_file.write(
                f"- 종료 시각: "
                f"{finished_at.isoformat(timespec='seconds')}\n"
            )
            log_file.write(f"- 실행 시간: {elapsed:.2f}초\n")
            log_file.flush()

            print(f"\nMarkdown 로그 저장 위치: {log_path}")


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    main()
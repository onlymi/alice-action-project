import argparse
import json
import sys
import traceback
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from typing import TextIO

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    recall_score,
)
from sklearn.pipeline import Pipeline

from features.config import FEATURE_NAMES, FeatureConfig
from models import MODEL_CONFIG, ModelConfig, available_models, create_model, model_metadata
from robot.joints import JOINT_SUFFIXES, robot_metadata, validate_joint_positions


# ============================================================
# 1. 프로젝트 경로와 설정
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

SPLIT_DIR = PROJECT_ROOT / "data" / "splits"
OUTPUT_ROOT = PROJECT_ROOT / "outputs" / "baseline"

PATH_COLUMN = "path"
LABEL_COLUMN = "label"

# 동작 특징을 사용하는 경우 실제 task에 맞게 수정하세요.
# 통계 모드에서는 source만 입력 관절 선택에 사용됩니다.
FEATURE_CONFIG = FeatureConfig(
    hand="left",
    source="state",
    timestamp_scale_to_seconds=1.0,
    position_unit="rad",  # CSV 단위를 확인한 뒤 rad로 변경
    validate_urdf_limits=False,  # 이 CSV 손가락 범위는 URDF와 불일치: 분석 문서 참고
    finger_mapping_confirmed=False,  # URDF 손가락 좌표와 직접 대응한다고 가정하지 않음
    opening_calibration="manual",  # episode_000001 영상·state CSV에서 얻은 실험용 기준
    # thumb_y는 초기 대립 동작·놓은 뒤 회전이 포함되어 개방 완료 조건에서 제외합니다.
    finger_joint_suffixes=(
        "hand_index", "hand_middle", "hand_pinky", "hand_ring", "hand_thumb_p",
    ),
    # URDF의 양의 굽힘·엄지 회전 방향을 바탕으로 한 전체 범위 기준 후보입니다.
    # CSV에서 실제 물병 파지/개방 방향을 검증한 값은 아닙니다.
    # manual 모드에서는 사용하지 않으며, urdf_limits 모드에서만 적용됩니다.
    closed_at_upper={
        "hand_index": True,    # 검지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_middle": True,   # 중지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_pinky": True,    # 소지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_ring": True,     # 약지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_thumb_y": True,  # 엄지 metacarpal: 상한 1.57 rad, 대립 회전 후보
        "hand_thumb_p": True,  # 엄지 proximal: 상한 1.03 rad → 굽힘 후보
    },
    opening_start_ratio=0.1,
    opening_complete_ratio=0.9,
    opening_hold_seconds=0.1,
    pre_opening_window_seconds=0.5,
    post_opening_window_seconds=0.5,
    post_velocity_group="wrist",

    # 아래 숫자는 관절 자세의 기준값이며 특정 시각을 나타내지 않습니다.
    # 각 에피소드의 시작·완료는 해당 CSV의 관절 변화로 독립적으로 탐지합니다.
    # 기준 출처·구간·한계: docs/analysis/episode_000001_calibration.md
    closed_positions={
        "hand_index": 1.5432607,
        "hand_middle": 1.5707963,
        "hand_pinky": 1.5707963,
        "hand_ring": 1.5707963,
        "hand_thumb_p": 0.9540282,
    },
    open_positions={
        "hand_index": 9.362675e-08,
        "hand_middle": 0.0,
        "hand_pinky": 0.0,
        "hand_ring": 0.0,
        "hand_thumb_p": 0.0,
    },
)

USE_CUSTOM_FEATURES = bool(FEATURE_NAMES)

FEATURE_MODE = (
    "custom"
    if USE_CUSTOM_FEATURES
    else "statistics"
)

FEATURE_VERSION = (
    "motion_v3"
    if USE_CUSTOM_FEATURES
    else "statistics_v1"
)

# 한쪽 관절 13개
STAT_JOINT_SUFFIXES = JOINT_SUFFIXES

# 좌우 관절 전체 26개
STAT_JOINT_COLUMNS = tuple(
    f"{FEATURE_CONFIG.source}.{side}_{suffix}"
    for side in ("l", "r")
    for suffix in STAT_JOINT_SUFFIXES
)

# 실제 학습에 사용할 특징 이름과 순서
ACTIVE_FEATURE_NAMES = (
    tuple(FEATURE_NAMES)
    if USE_CUSTOM_FEATURES
    else tuple(
        f"{statistic}__{column}"
        for statistic in ("mean", "std", "min", "max")
        for column in STAT_JOINT_COLUMNS
    )
)

METRIC_NAMES = (
    "accuracy",
    "balanced_accuracy",
    "macro_f1",
    "failure_recall",
)


# ============================================================
# 2. 콘솔과 Markdown 동시 출력
# ============================================================

class Tee:
    """출력을 터미널과 로그 파일에 동시에 기록합니다."""

    def __init__(
        self,
        terminal: TextIO,
        log_file: TextIO,
    ) -> None:
        self.terminal = terminal
        self.log_file = log_file

    def write(self, text: str) -> int:
        self.terminal.write(text)
        self.log_file.write(text)
        return len(text)

    def flush(self) -> None:
        self.terminal.flush()
        self.log_file.flush()


# ============================================================
# 3. 설정 검사
# ============================================================

def validate_feature_settings() -> None:
    """특징 이름과 선택한 모드의 설정을 검사합니다."""
    if not ACTIVE_FEATURE_NAMES:
        raise ValueError("사용할 특징이 없습니다.")

    if any(
        not isinstance(name, str) or not name.strip()
        for name in ACTIVE_FEATURE_NAMES
    ):
        raise ValueError(
            "특징 이름은 비어 있지 않은 문자열이어야 합니다."
        )

    if len(ACTIVE_FEATURE_NAMES) != len(
        set(ACTIVE_FEATURE_NAMES)
    ):
        raise ValueError("특징 이름에 중복이 있습니다.")

    reserved_names = {
        PATH_COLUMN,
        LABEL_COLUMN,
        "prediction",
        "fold",
    }

    conflicts = set(ACTIVE_FEATURE_NAMES) & reserved_names

    if conflicts:
        raise ValueError(
            f"결과 저장용 컬럼과 특징 이름이 겹칩니다: {conflicts}"
        )

    # 통계 모드에서는 개방 기준값을 검사하지 않습니다.
    if USE_CUSTOM_FEATURES:
        FEATURE_CONFIG.validate_feature_selection(ACTIVE_FEATURE_NAMES)
        FEATURE_CONFIG.validate_opening_calibration()


# ============================================================
# 4. 분할 CSV 읽기와 검사
# ============================================================

def read_manifest(path: Path) -> pd.DataFrame:
    """분할 CSV를 읽고 경로와 라벨을 검사합니다."""
    if not path.is_file():
        raise FileNotFoundError(path)

    df = pd.read_csv(path)

    required = [PATH_COLUMN, LABEL_COLUMN]

    if not set(required).issubset(df.columns):
        raise ValueError(
            f"{path}: 필요한 컬럼은 {required}입니다."
        )

    if df.empty:
        raise ValueError(
            f"{path}: 분할 목록이 비어 있습니다."
        )

    if df[required].isna().any().any():
        raise ValueError(
            f"{path}: 경로 또는 라벨에 누락된 값이 있습니다."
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
    counts = manifest[
        LABEL_COLUMN
    ].value_counts().to_dict()

    if counts != expected:
        raise ValueError(
            f"{name}: 클래스별 개수가 다릅니다. "
            f"예상={expected}, 실제={counts}"
        )


# ============================================================
# 5. 기존 통계 특징 추출
# ============================================================

def extract_statistical_features(
    path: Path,
) -> dict[str, float]:
    """
    좌우 관절 26개에서 통계 특징 104개를 계산합니다.

    순서:
    - 평균 26개
    - 표준편차 26개
    - 최솟값 26개
    - 최댓값 26개
    """
    df = pd.read_csv(path)

    missing = [
        column
        for column in STAT_JOINT_COLUMNS
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{path}: 관절 컬럼이 없습니다: {missing}"
        )

    if len(df) < 2:
        raise ValueError(
            f"{path}: 최소 2개 시점이 필요합니다."
        )

    try:
        q = df[
            list(STAT_JOINT_COLUMNS)
        ].to_numpy(dtype=np.float64)

    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{path}: 관절값은 숫자여야 합니다."
        ) from error

    if not np.isfinite(q).all():
        raise ValueError(
            f"{path}: 관절값에 NaN 또는 무한대가 있습니다."
        )

    if FEATURE_CONFIG.validate_urdf_limits:
        validate_joint_positions(
            q, STAT_JOINT_COLUMNS, position_unit=FEATURE_CONFIG.position_unit,
            finger_mapping_confirmed=FEATURE_CONFIG.finger_mapping_confirmed,
            tolerance=FEATURE_CONFIG.joint_limit_tolerance_rad,
        )

    statistics = {
        "mean": q.mean(axis=0),
        "std": q.std(axis=0, ddof=0),
        "min": q.min(axis=0),
        "max": q.max(axis=0),
    }

    features: dict[str, float] = {}

    for statistic, values in statistics.items():
        for column, value in zip(
            STAT_JOINT_COLUMNS,
            values,
        ):
            name = f"{statistic}__{column}"
            features[name] = float(value)

    return features


# ============================================================
# 6. 선택한 특징으로 X, y 생성
# ============================================================

def load_dataset(
    manifest: pd.DataFrame,
) -> tuple[np.ndarray, np.ndarray]:
    """
    실험 전체에 동일한 특징 추출 방식을 적용합니다.

    동작 특징이 설정되어 있으면 동작 특징을 사용하고,
    비어 있으면 통계 특징 104개를 사용합니다.
    """
    rows: list[list[float]] = []

    for filename in manifest[PATH_COLUMN]:
        path = Path(str(filename))

        if USE_CUSTOM_FEATURES:
            # 통계 모드에서는 extractor.py가 없어도 됩니다.
            from features.extractor import (
                extract_episode_features,
            )

            features = extract_episode_features(
                path,
                FEATURE_CONFIG,
                feature_names=ACTIVE_FEATURE_NAMES,
            )

        else:
            features = extract_statistical_features(path)

        missing = [
            name
            for name in ACTIVE_FEATURE_NAMES
            if name not in features
        ]

        if missing:
            raise ValueError(
                f"{path}: 추출되지 않은 특징입니다: {missing}"
            )

        row: list[float] = []

        for name in ACTIVE_FEATURE_NAMES:
            try:
                value = float(features[name])

            except (TypeError, ValueError) as error:
                raise ValueError(
                    f"{path}: 특징 '{name}'은 "
                    "숫자 하나여야 합니다."
                ) from error

            if not np.isfinite(value):
                raise ValueError(
                    f"{path}: 특징 '{name}'이 "
                    f"유효하지 않습니다: {value}. "
                    "개방 미완료 또는 관찰 구간 부족 등의 "
                    "처리 정책을 확인하세요."
                )

            row.append(value)

        rows.append(row)

    X = np.asarray(rows, dtype=np.float64)
    y = manifest[LABEL_COLUMN].to_numpy(dtype=np.int64)

    expected_shape = (
        len(manifest),
        len(ACTIVE_FEATURE_NAMES),
    )

    if X.shape != expected_shape:
        raise ValueError(
            f"특징 배열 크기가 잘못되었습니다. "
            f"예상={expected_shape}, 실제={X.shape}"
        )

    return X, y


def make_feature_table(
    manifest: pd.DataFrame,
    X: np.ndarray,
) -> pd.DataFrame:
    """에피소드 경로·라벨·실제 입력 특징을 표로 구성합니다."""
    expected_shape = (
        len(manifest),
        len(ACTIVE_FEATURE_NAMES),
    )

    if X.shape != expected_shape:
        raise ValueError(
            f"저장할 특징 배열 크기가 잘못되었습니다: {X.shape}"
        )

    metadata = manifest[
        [PATH_COLUMN, LABEL_COLUMN]
    ].reset_index(drop=True)

    feature_table = pd.DataFrame(
        X,
        columns=list(ACTIVE_FEATURE_NAMES),
    )

    return pd.concat(
        [metadata, feature_table],
        axis=1,
    )


def save_feature_table(
    manifest: pd.DataFrame,
    X: np.ndarray,
    output_path: Path,
) -> None:
    """계산된 특징을 CSV로 저장합니다."""
    result = make_feature_table(manifest, X)
    result.to_csv(output_path, index=False)


# ============================================================
# 7. 모델 생성과 예측
# ============================================================

def make_model() -> Pipeline:
    """선택한 모델로 독립적인 정규화·분류 파이프라인을 생성합니다."""
    return create_model(MODEL_CONFIG)


def predict_labels(
    model: Pipeline,
    X: np.ndarray,
) -> np.ndarray:
    """예측 결과의 타입과 형태를 검사합니다."""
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


# ============================================================
# 8. 평가
# ============================================================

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

    print(
        "혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]"
    )

    print(
        confusion_matrix(
            y_true,
            y_pred,
            labels=[0, 1],
        )
    )

    return metrics


# ============================================================
# 9. 5-fold 학습·검증
# ============================================================

def run_cv(output_dir: Path) -> None:
    """Test를 사용하지 않고 기존 5-fold로 학습·검증합니다."""
    development = read_manifest(
        SPLIT_DIR / "development.csv"
    )

    validate_class_counts(
        development,
        expected={0: 17, 1: 23},
        name="Development",
    )

    dev_mapping = manifest_mapping(development)

    folds: list[
        tuple[int, pd.DataFrame, pd.DataFrame]
    ] = []

    all_valid_paths: list[str] = []

    # 학습 전에 모든 Fold의 분할을 검사합니다.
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
                f"Fold {fold}: Development의 "
                "경로나 라벨과 다릅니다."
            )

        if len(train) != 32 or len(valid) != 8:
            raise ValueError(
                f"Fold {fold}: "
                "Train=32개, Valid=8개여야 합니다."
            )

        if set(train[LABEL_COLUMN]) != {0, 1}:
            raise ValueError(
                f"Fold {fold}: Train에 "
                "성공·실패가 모두 필요합니다."
            )

        if set(valid[LABEL_COLUMN]) != {0, 1}:
            raise ValueError(
                f"Fold {fold}: Valid에 "
                "성공·실패가 모두 필요합니다."
            )

        folds.append((fold, train, valid))

        all_valid_paths.extend(
            valid[PATH_COLUMN].tolist()
        )

    if (
        len(all_valid_paths) != len(development)
        or set(all_valid_paths) != set(dev_mapping)
    ):
        raise ValueError(
            "각 Development 에피소드는 "
            "Valid에 정확히 한 번 필요합니다."
        )

    fold_scores: list[dict[str, int | float]] = []
    oof_results: list[pd.DataFrame] = []

    for fold, train, valid in folds:
        X_train, y_train = load_dataset(train)
        X_valid, y_valid = load_dataset(valid)

        print(f"\n{'=' * 40}")
        print(f"Fold {fold}")
        print(f"Train: {X_train.shape}")
        print(f"Valid: {X_valid.shape}")

        fold_output_dir = output_dir / f"fold_{fold}"

        fold_output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        save_feature_table(
            train,
            X_train,
            fold_output_dir / "train_features.csv",
        )

        save_feature_table(
            valid,
            X_valid,
            fold_output_dir / "valid_features.csv",
        )

        # Fold마다 정규화기와 모델을 새로 생성합니다.
        model = make_model()

        # Train에서만 정규화와 선택한 분류기를 학습합니다.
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

        result = make_feature_table(valid, X_valid)
        result["prediction"] = valid_pred
        result["fold"] = fold

        oof_results.append(result)

    scores = pd.DataFrame(fold_scores)

    oof = pd.concat(
        oof_results,
        ignore_index=True,
    )

    print("\n[5-fold 평균 ± 표본 표준편차]")

    for name in METRIC_NAMES:
        mean = float(scores[name].mean())
        std = float(scores[name].std(ddof=1))

        print(
            f"{name}: {mean:.4f} ± {std:.4f}"
        )

    oof_metrics = evaluate(
        "Development 전체 OOF",
        oof[LABEL_COLUMN].to_numpy(
            dtype=np.int64
        ),
        oof["prediction"].to_numpy(
            dtype=np.int64
        ),
    )

    scores.to_csv(
        output_dir / "cv_metrics.csv",
        index=False,
    )

    oof.to_csv(
        output_dir / "oof_predictions.csv",
        index=False,
    )

    pd.DataFrame([oof_metrics]).to_csv(
        output_dir / "oof_metrics.csv",
        index=False,
    )

    print(
        f"\n검증 결과 저장 위치: {output_dir}"
    )


# ============================================================
# 10. 최종 학습·Test 평가
# ============================================================

def run_final_test(output_dir: Path) -> None:
    """Development 전체로 학습한 뒤 고정 Test를 평가합니다."""
    development = read_manifest(
        SPLIT_DIR / "development.csv"
    )

    test = read_manifest(
        SPLIT_DIR / "test.csv"
    )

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

    if (
        set(development[PATH_COLUMN])
        & set(test[PATH_COLUMN])
    ):
        raise ValueError(
            "Development와 Test가 겹칩니다."
        )

    X_dev, y_dev = load_dataset(development)
    X_test, y_test = load_dataset(test)

    print(f"Development: {X_dev.shape}")
    print(f"Test: {X_test.shape}")

    save_feature_table(
        development,
        X_dev,
        output_dir / "development_features.csv",
    )

    save_feature_table(
        test,
        X_test,
        output_dir / "test_features.csv",
    )

    model = make_model()

    # Development 40개 전체로 최종 학습합니다.
    model.fit(X_dev, y_dev)

    # 고정 Test 8개를 평가합니다.
    prediction = predict_labels(model, X_test)

    metrics = evaluate(
        "최종 Test",
        y_test,
        prediction,
    )

    pd.DataFrame([metrics]).to_csv(
        output_dir / "test_metrics.csv",
        index=False,
    )

    result = make_feature_table(test, X_test)
    result["prediction"] = prediction

    result.to_csv(
        output_dir / "test_predictions.csv",
        index=False,
    )

    joblib.dump(
        {
            "model": model,
            "model_config": model_metadata(MODEL_CONFIG),
            "feature_mode": FEATURE_MODE,
            "feature_names": list(ACTIVE_FEATURE_NAMES),
            "stat_joint_columns": (
                list(STAT_JOINT_COLUMNS)
                if not USE_CUSTOM_FEATURES
                else None
            ),
            "feature_config": asdict(FEATURE_CONFIG),
            "robot_metadata": robot_metadata(),
            "feature_version": FEATURE_VERSION,
            "labels": {
                "fail": 0,
                "success": 1,
            },
        },
        output_dir / "model.joblib",
    )

    print(
        f"\n최종 결과 및 모델 저장 위치: {output_dir}"
    )


# ============================================================
# 11. 실행 설정 출력
# ============================================================

def print_experiment_settings() -> None:
    print(f"모델: {MODEL_CONFIG.name}")
    print("모델 메타데이터:")
    print(json.dumps(model_metadata(MODEL_CONFIG), ensure_ascii=False, indent=2))
    print(f"특징 버전: {FEATURE_VERSION}")
    print(f"특징 모드: {FEATURE_MODE}")
    print(f"입력 종류: {FEATURE_CONFIG.source}")
    print(f"특징 수: {len(ACTIVE_FEATURE_NAMES)}")

    if USE_CUSTOM_FEATURES:
        print(
            f"사용하는 손: {FEATURE_CONFIG.hand}"
        )
    else:
        print("사용 범위: 좌우 관절 전체 26개")

    print("\n사용한 특징:")

    for name in ACTIVE_FEATURE_NAMES:
        print(f"- {name}")

    print("\n설정:")

    print(
        json.dumps(
            asdict(FEATURE_CONFIG),
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    )


# ============================================================
# 12. 실행 진입점과 로그 저장
# ============================================================

def main() -> None:
    global MODEL_CONFIG
    parser = argparse.ArgumentParser(
        description=(
            "통계 특징 또는 동작 특징을 이용한 "
            "로봇 성공·실패 분류 (LDA / SVM / 결정트리 / KNN / K-means)"
        )
    )

    parser.add_argument(
        "mode",
        choices=["cv", "test", "batch-cv"],
        help=(
            "cv: 5-fold 학습·검증 / "
            "test: 최종 학습·평가 / batch-cv: 특징 그룹 × 모델 비교"
        ),
    )

    parser.add_argument(
        "--model", choices=available_models(), default=None,
        help="모델 설정 파일 대신 지정한 모델의 기본 파라미터로 실행",
    )
    parser.add_argument("--feature-groups", nargs="+", help="batch-cv에서 사용할 그룹 키")
    parser.add_argument("--models", nargs="+", help="batch-cv에서 사용할 모델 설정 키")
    args = parser.parse_args()
    if args.mode == "batch-cv":
        if args.model is not None:
            parser.error("batch-cv에서는 --model 대신 --models를 사용하세요.")
        from batch_cv import run_batch_cv
        try:
            status = run_batch_cv(sys.modules[__name__], args.feature_groups, args.models)
        except ValueError as exc:
            parser.error(str(exc))
        raise SystemExit(status)
    if args.feature_groups is not None or args.models is not None:
        parser.error("--feature-groups와 --models는 batch-cv 전용입니다.")
    if args.model is not None:
        MODEL_CONFIG = ModelConfig(name=args.model)
    metadata = model_metadata(MODEL_CONFIG)

    started_at = datetime.now().astimezone()

    timestamp = started_at.strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    # 특징 모드·특징 수·모델·실행별로 결과를 분리합니다.
    output_dir = (
        OUTPUT_ROOT
        / FEATURE_MODE
        / f"{len(ACTIVE_FEATURE_NAMES)}_features"
        / MODEL_CONFIG.name
        / f"{args.mode}_{timestamp}"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    (output_dir / "robot_joint_info.json").write_text(
        json.dumps(robot_metadata(), ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    (output_dir / "model_config.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8",
    )
    log_path = output_dir / "experiment_log.md"
    status = "실패"

    with log_path.open(
        "x",
        encoding="utf-8",
    ) as log_file:
        log_file.write(f"# {MODEL_CONFIG.name} 분류 실험 로그\n\n")

        log_file.write(
            "- 시작 시각: "
            f"{started_at.isoformat(timespec='seconds')}\n"
        )

        log_file.write(
            f"- 실행 모드: `{args.mode}`\n"
        )

        log_file.write(
            f"- 특징 모드: `{FEATURE_MODE}`\n"
        )

        log_file.write(
            f"- 특징 버전: `{FEATURE_VERSION}`\n"
        )

        log_file.write(f"- 모델: {MODEL_CONFIG.name}\n")
        log_file.write("- 모델 설정: `model_config.json`\n")
        log_file.write("- 정규화: `StandardScaler`\n")

        log_file.write(
            "- 특징 수: "
            f"{len(ACTIVE_FEATURE_NAMES)}\n"
        )

        log_file.write(
            "- 특징: "
            + ", ".join(ACTIVE_FEATURE_NAMES)
            + "\n"
        )

        log_file.write("- 증강: 없음\n\n")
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
                    print_experiment_settings()
                    validate_feature_settings()

                    if args.mode == "cv":
                        run_cv(output_dir)
                    else:
                        run_final_test(output_dir)

                    status = "성공"

                except Exception:
                    traceback.print_exc()
                    raise SystemExit(1)

                except KeyboardInterrupt:
                    status = "사용자 중단"

                    print(
                        "\n사용자가 실행을 중단했습니다."
                    )

                    raise SystemExit(130)

        finally:
            finished_at = datetime.now().astimezone()

            elapsed = (
                finished_at - started_at
            ).total_seconds()

            log_file.write("\n```\n\n")
            log_file.write("## 실행 상태\n\n")
            log_file.write(f"- 상태: {status}\n")

            log_file.write(
                "- 종료 시각: "
                f"{finished_at.isoformat(timespec='seconds')}\n"
            )

            log_file.write(
                f"- 실행 시간: {elapsed:.2f}초\n"
            )

            log_file.flush()

            print(
                "\nMarkdown 로그 저장 위치: "
                f"{log_path}"
            )


if __name__ == "__main__":
    main()

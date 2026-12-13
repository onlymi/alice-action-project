"""학습 모드가 공유하는 특징 추출·분할 검사·모델 평가."""
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any, TextIO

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

from features.config import FEATURE_NAMES, FEATURE_CONFIG
from features.statistics import statistical_features
from features.inputs import SOURCES, active_motion_feature_names, single_source_motion_feature_names, split_motion_feature_name
from models import MODEL_CONFIG, create_model, model_metadata
from robot.joints import JOINT_SUFFIXES, robot_metadata as robot_metadata


# ============================================================
# 1. 프로젝트 경로와 설정
# ============================================================

from experiment.paths import PROJECT_ROOT, resolve_episode_path

from experiment.dataset import read_dataset_config

DATASET_CONFIG = read_dataset_config()
SPLIT_DIR = DATASET_CONFIG.split_path
OUTPUT_ROOT = DATASET_CONFIG.output_path

PATH_COLUMN = "path"
LABEL_COLUMN = "label"


USE_CUSTOM_FEATURES = tuple(FEATURE_NAMES) != ("statistics",)

FEATURE_MODE = (
    "custom"
    if USE_CUSTOM_FEATURES
    else "statistics"
)

FEATURE_VERSION = (
    "motion_v3"
    if USE_CUSTOM_FEATURES
    else ("statistics_working_hand_v1" if FEATURE_CONFIG.hand == "auto" else "statistics_v1")
)

# 통계 모드에서 선택한 한쪽 관절 목록
STAT_JOINT_SUFFIXES = FEATURE_CONFIG.statistics_joint_suffixes

# 선택 관절을 좌우·입력 source별로 확장
STAT_JOINT_COLUMNS = tuple(
    f"{source}.{side}_{suffix}"
    for source in (SOURCES if FEATURE_CONFIG.source == "both" else (FEATURE_CONFIG.source,))
    for side in (("working",) if FEATURE_CONFIG.hand == "auto" else ("l", "r"))
    for suffix in STAT_JOINT_SUFFIXES
)

# 실제 학습에 사용할 특징 이름과 순서
ACTIVE_FEATURE_NAMES = (
    active_motion_feature_names(FEATURE_NAMES, FEATURE_CONFIG.source)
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
        raise ValueError("feature_names가 비어 있습니다. 특징을 선택하세요. 선택한 실험 JSON의 feature_names를 지정하세요.")

    if any(
        not isinstance(name, str) or not name.strip()
        for name in ACTIVE_FEATURE_NAMES
    ):
        raise ValueError("특징을 선택하세요. 특징 이름은 비어 있지 않은 문자열이어야 합니다.")

    if USE_CUSTOM_FEATURES and "statistics" in ACTIVE_FEATURE_NAMES:
        raise ValueError('통계 특징은 feature_names=["statistics"]로 단독 선택하세요.')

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
        if FEATURE_CONFIG.source == "both":
            selections = [split_motion_feature_name(name) for name in ACTIVE_FEATURE_NAMES]
            base_names = {name for _, name in selections}
            if "statistics" in base_names or reserved_names.intersection(base_names):
                raise ValueError("통계 특징은 단독으로 선택하고 결과 저장용 이름은 사용하지 마세요.")
            for source in SOURCES:
                names = tuple(name for selected, name in selections if (selected or "state") == source)
                if names:
                    FEATURE_CONFIG.validate_feature_selection(names)
        else:
            names = single_source_motion_feature_names(ACTIVE_FEATURE_NAMES, FEATURE_CONFIG.source)
            if "statistics" in names or reserved_names.intersection(names):
                raise ValueError("통계 특징은 단독으로 선택하고 결과 저장용 이름은 사용하지 마세요.")
            FEATURE_CONFIG.validate_feature_selection(names)
        FEATURE_CONFIG.validate_opening_calibration()


# ============================================================
# 4. 분할 CSV 읽기와 검사
# ============================================================

def read_manifest(path: Path, *, enforce_dataset_root: bool = True) -> pd.DataFrame:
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

    if np.asarray(df[required].isna()).any():
        raise ValueError(
            f"{path}: 경로 또는 라벨에 누락된 값이 있습니다."
        )

    if not np.asarray(df[LABEL_COLUMN].isin([0, 1])).all():
        raise ValueError(
            f"{path}: label은 실패=0, 성공=1이어야 합니다."
        )

    df = df.copy()
    df[LABEL_COLUMN] = df[LABEL_COLUMN].astype(int)

    def resolve_path(value: object) -> str:
        episode_path = Path(str(value))

        if not episode_path.is_absolute():
            episode_path = PROJECT_ROOT / episode_path

        return str(resolve_episode_path(episode_path))

    df[PATH_COLUMN] = df[PATH_COLUMN].map(resolve_path)
    if enforce_dataset_root and DATASET_CONFIG.name != 'data1' and any(
        not Path(p).is_relative_to(DATASET_CONFIG.raw_path) for p in df[PATH_COLUMN]
    ):
        raise ValueError('선택한 데이터셋 원본 경로 밖의 에피소드가 manifest에 있습니다.')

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
    return statistical_features(path, FEATURE_CONFIG, STAT_JOINT_COLUMNS)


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
    # scikit-learn accepts numeric zero_division; its inferred signature is str-only.
    zero_division_options: dict[str, Any] = {"zero_division": 0}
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
                **zero_division_options,
            )
        ),
        "failure_recall": float(
            recall_score(
                y_true,
                y_pred,
                pos_label=0,
                **zero_division_options,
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


def run_cv(output_dir: Path) -> None:
    """배치와 단독 실행이 공유하는 일반 CV 진입점."""
    from .cv.runner import run_cv as execute_cv

    execute_cv(sys.modules[__name__], output_dir)


def run_final_test(output_dir: Path) -> None:
    """현재 설정으로 최종 모델을 새로 학습하고 고정 Test를 평가합니다."""
    from .test.runner import run_final_test as execute_test

    execute_test(sys.modules[__name__], output_dir)


# ============================================================
# 11. 실행 설정 출력
# ============================================================

def print_experiment_settings() -> None:
    from augmentation.config import read_augmentation

    print(f"데이터셋: {DATASET_CONFIG.name} / 분할: {SPLIT_DIR} / 출력: {OUTPUT_ROOT}")
    print(f"모델: {MODEL_CONFIG.name}")
    print("모델 메타데이터:")
    print(json.dumps(model_metadata(MODEL_CONFIG), ensure_ascii=False, indent=2))
    print(f"특징 버전: {FEATURE_VERSION}")
    print(f"특징 모드: {FEATURE_MODE}")
    print(f"입력 종류: {FEATURE_CONFIG.source}")
    print(f"특징 수: {len(ACTIVE_FEATURE_NAMES)}")
    augmentation = read_augmentation()
    print("\n증강 설정:")
    print(json.dumps(asdict(augmentation), ensure_ascii=False, indent=2, allow_nan=False))
    if augmentation.enabled:
        print("적용 범위: 각 Fold Train만 증강, 원본 유지 / Valid 원본 유지")
        if augmentation.method == 'local_time_warp':
            print(f"변형: Action/State 관절 공동 시간축, "
                  f"구간 수 {augmentation.warp_segments_range}, 구간당 삽입 수 {augmentation.warp_rows_range}")
        else:
            parts = '손목·팔·설정된 손가락' if augmentation.include_fingers else '손목·팔'
            noise_label = "프레임별 독립 균등 잡음 (Jittering)" if augmentation.method == "jittering" else "부드러운 잡음"
            print(f"변형: 선택한 손의 {parts}에 {noise_label}, action/state 동일 적용 / timestamp 유지")
            if augmentation.include_fingers:
                print('손가락 변형 후 개방 시작·완료를 다시 검출합니다. 관찰 구간 변경으로 추종 오차 특징도 달라질 수 있습니다.')
            else:
                print('손가락 유지: 개방 검출 시점 유지')
            spacing_label = ("프레임마다 독립 표본, knot_spacing_seconds 미사용" if augmentation.method == "jittering"
                             else f"기준점 간격 {augmentation.knot_spacing_seconds}초")
            print(f"원본당 증강 {augmentation.copies_per_original}개 / "
                  f"위치 잡음 상한 ±{augmentation.amplitude_rad} rad / "
                  f"{spacing_label} / seed={augmentation.seed}")
    else:
        print("증강: 비활성 (원본만 학습)")

    if USE_CUSTOM_FEATURES:
        print(
            f"사용하는 손: {FEATURE_CONFIG.hand}"
        )
    elif FEATURE_CONFIG.hand == "auto":
        print("사용 범위: 에피소드별 state 네 손가락 평균 표준편차가 더 큰 손의 설정 관절")
    else:
        print("사용 범위: 좌우의 설정 관절")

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



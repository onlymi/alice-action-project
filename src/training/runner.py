"""특징 추출과 단독 CV·최종 평가 실행."""
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any, TextIO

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

from features.config import FEATURE_NAMES, FEATURE_CONFIG
from features.episode import read_joint_frame
from features.inputs import SOURCES, active_motion_feature_names, single_source_motion_feature_names, split_motion_feature_name
from models import MODEL_CONFIG, create_model, model_metadata
from robot.joints import JOINT_SUFFIXES, robot_metadata, validate_joint_positions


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
    else "statistics_v1"
)

# 통계 모드에서 선택한 한쪽 관절 목록
STAT_JOINT_SUFFIXES = FEATURE_CONFIG.statistics_joint_suffixes

# 선택 관절을 좌우·입력 source별로 확장
STAT_JOINT_COLUMNS = tuple(
    f"{source}.{side}_{suffix}"
    for source in (SOURCES if FEATURE_CONFIG.source == "both" else (FEATURE_CONFIG.source,))
    for side in ("l", "r")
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
    if DATASET_CONFIG.name != 'data1' and any(not Path(p).is_relative_to(DATASET_CONFIG.raw_path) for p in df[PATH_COLUMN]):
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
    """
    설정된 좌우 관절에서 mean/std/min/max를 계산합니다.

    순서:
    각 통계는 STAT_JOINT_COLUMNS 순서를 따릅니다.
    """
    df = read_joint_frame(path, FEATURE_CONFIG)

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


# ============================================================
# 9. 5-fold 학습·검증
# ============================================================

def run_cv(output_dir: Path) -> None:
    """Test를 사용하지 않고 기존 5-fold로 학습·검증합니다."""
    from augmentation.config import read_augmentation
    augmentation = read_augmentation()
    if augmentation.enabled and not USE_CUSTOM_FEATURES:
        raise ValueError('시계열 증강은 custom 동작 특징에서만 지원합니다.')
    (output_dir / 'augmentation_config.json').write_text(
        json.dumps(asdict(augmentation), ensure_ascii=False, indent=2), encoding='utf-8')
    development = read_manifest(
        SPLIT_DIR / "development.csv"
    )

    validate_class_counts(
        development,
        expected=DATASET_CONFIG.development_counts,
        name="Development",
    )

    dev_mapping = manifest_mapping(development)

    folds: list[
        tuple[int, pd.DataFrame, pd.DataFrame]
    ] = []

    all_valid_paths: list[str] = []

    # 학습 전에 모든 Fold의 분할을 검사합니다.
    for fold in range(1, DATASET_CONFIG.n_splits + 1):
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

        if len(valid) not in DATASET_CONFIG.valid_sizes or len(train)+len(valid) != len(development):
            raise ValueError(
                f"Fold {fold}: "
                f"Development={len(development)}개와 {DATASET_CONFIG.n_splits}-fold에 맞는 Train/Valid가 필요합니다."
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

    if USE_CUSTOM_FEATURES:
        from features.opening_diagnostics import save_opening_diagnostics
        save_opening_diagnostics({"development": development}, FEATURE_CONFIG, output_dir)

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
        X_fit, y_fit = X_train, y_train
        if augmentation.enabled:
            from augmentation.training import augment_train
            X_fit, y_fit = augment_train(train, X_train, y_train, FEATURE_CONFIG,
                                        ACTIVE_FEATURE_NAMES, augmentation, fold, fold_output_dir)
            print(f'Train 증강: 원본 {len(y_train)} + 증강 {len(y_fit)-len(y_train)} = {len(y_fit)}')
        model.fit(X_fit, y_fit)

        train_pred = predict_labels(model, X_train)

        print(
            "Train accuracy: "
            f"{accuracy_score(y_train, train_pred):.4f}"
        )

        # 학습에 사용하지 않은 Valid를 평가합니다.
        valid_pred = predict_labels(model, X_valid)

        from visualization.kmeans import save_kmeans_visualization
        save_kmeans_visualization(
            model, X_train, y_train, train, X_valid, y_valid, valid,
            ACTIVE_FEATURE_NAMES, fold_output_dir, FEATURE_CONFIG,
        )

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

    print(f"\n[{DATASET_CONFIG.n_splits}-fold 평균 ± 표본 표준편차]")

    for name in METRIC_NAMES:
        values = np.asarray(scores[name], dtype=float)
        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1))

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
    from augmentation.config import read_augmentation
    if read_augmentation().enabled:
        raise ValueError('이번 증강 실험은 Development CV 전용입니다. test를 실행하지 마세요.')
    development = read_manifest(
        SPLIT_DIR / "development.csv"
    )

    test = read_manifest(
        SPLIT_DIR / "test.csv"
    )

    validate_class_counts(
        development,
        expected=DATASET_CONFIG.development_counts,
        name="Development",
    )

    validate_class_counts(
        test,
        expected=DATASET_CONFIG.test_label_counts,
        name="Test",
    )

    if (
        set(development[PATH_COLUMN])
        & set(test[PATH_COLUMN])
    ):
        raise ValueError(
            "Development와 Test가 겹칩니다."
        )

    if USE_CUSTOM_FEATURES:
        from features.opening_diagnostics import save_opening_diagnostics
        save_opening_diagnostics({"development": development, "test": test}, FEATURE_CONFIG, output_dir)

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

    development.to_csv(output_dir / "development_manifest.csv", index=False)
    # 선택한 Development 전체로 최종 학습합니다.
    model.fit(X_dev, y_dev)

    # 선택한 데이터셋의 고정 Test를 평가합니다.
    prediction = predict_labels(model, X_test)

    from visualization.kmeans import save_kmeans_visualization
    save_kmeans_visualization(
        model, X_dev, y_dev, development, X_test, y_test, test,
        ACTIVE_FEATURE_NAMES, output_dir, FEATURE_CONFIG, eval_name="test",
    )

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
    if "dataset" in test.columns:
        result["dataset"] = test["dataset"].to_numpy()
        domain_metrics = []
        for dataset, group in result.groupby("dataset"):
            scores = evaluate(f"Test {dataset}", group[LABEL_COLUMN].to_numpy(),
                              group["prediction"].to_numpy())
            domain_metrics.append({"dataset": dataset, "episodes": len(group), **scores})
        pd.DataFrame(domain_metrics).to_csv(output_dir / "test_metrics_by_dataset.csv", index=False)

    result.to_csv(
        output_dir / "test_predictions.csv",
        index=False,
    )

    joblib.dump(
        {
            "model": model,
            "model_config": model_metadata(MODEL_CONFIG),
            "dataset": asdict(DATASET_CONFIG),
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



"""Development 전체로 새 모델을 학습하고 고정 Test를 평가합니다."""

from dataclasses import asdict
from pathlib import Path

import joblib
import pandas as pd

from models import model_metadata
from robot.joints import robot_metadata

from ..evaluation import save_evaluation_config


def run_final_test(baseline, output_dir: Path, *, train_augmentation: bool = False,
                   augmentation_fn=None, before_fit=None, after_fit=None) -> None:
    """Development 전체로 학습한 뒤 고정 Test를 평가합니다."""
    from augmentation.config import read_augmentation
    augmentation = read_augmentation()
    if augmentation.enabled and not train_augmentation:
        raise ValueError('이번 증강 실험은 Development CV 전용입니다. test를 실행하지 마세요.')
    if augmentation.enabled and not baseline.USE_CUSTOM_FEATURES:
        raise ValueError('시계열 증강은 custom 동작 특징에서만 지원합니다.')
    development = baseline.read_manifest(
        baseline.SPLIT_DIR / "development.csv"
    )

    manifest_path = baseline.SPLIT_DIR / "test.csv"
    test = baseline.read_manifest(manifest_path)

    baseline.validate_class_counts(
        development,
        expected=baseline.DATASET_CONFIG.development_counts,
        name="Development",
    )

    baseline.validate_class_counts(
        test,
        expected=baseline.DATASET_CONFIG.test_label_counts,
        name="Test",
    )

    if (
        set(development[baseline.PATH_COLUMN])
        & set(test[baseline.PATH_COLUMN])
    ):
        raise ValueError(
            "Development와 Test가 겹칩니다."
        )

    if train_augmentation:
        from experiment.paths import episode_identity_path
        development_ids = [episode_identity_path(path) for path in development[baseline.PATH_COLUMN]]
        test_ids = [episode_identity_path(path) for path in test[baseline.PATH_COLUMN]]
        if len(set(development_ids)) != len(development_ids) or len(set(test_ids)) != len(test_ids):
            raise ValueError('Development 또는 Test에 중복 원본 에피소드가 있습니다.')
        if set(development_ids) & set(test_ids):
            raise ValueError('Development와 Test의 원본 에피소드가 겹칩니다.')

    if baseline.USE_CUSTOM_FEATURES:
        from features.opening.diagnostics import save_opening_diagnostics
        save_opening_diagnostics({"development": development, "test": test}, baseline.FEATURE_CONFIG, output_dir)

    X_dev, y_dev = baseline.load_dataset(development)
    X_test, y_test = baseline.load_dataset(test)

    print(f"Development: {X_dev.shape}")
    print(f"Test: {X_test.shape}")

    baseline.save_feature_table(
        development,
        X_dev,
        output_dir / "development_features.csv",
    )

    baseline.save_feature_table(
        test,
        X_test,
        output_dir / "test_features.csv",
    )

    model = baseline.make_model()

    development.to_csv(output_dir / "development_manifest.csv", index=False)
    # 선택한 Development 전체로 최종 학습합니다.
    X_fit, y_fit = X_dev, y_dev
    if augmentation.enabled:
        from augmentation.training import augment_train
        augment = augmentation_fn or augment_train
        X_fit, y_fit = augment(
            development, X_dev, y_dev, baseline.FEATURE_CONFIG,
            baseline.ACTIVE_FEATURE_NAMES, augmentation, None, output_dir,
        )
    if before_fit is not None:
        before_fit(None)
    model.fit(X_fit, y_fit)
    if after_fit is not None:
        after_fit(None, model)

    # 선택한 데이터셋의 고정 Test를 평가합니다.
    prediction = baseline.predict_labels(model, X_test)

    from visualization.kmeans import save_kmeans_visualization
    save_kmeans_visualization(
        model, X_dev, y_dev, development, X_test, y_test, test,
        baseline.ACTIVE_FEATURE_NAMES, output_dir, baseline.FEATURE_CONFIG, eval_name="test",
    )

    metrics = baseline.evaluate(
        "현재 설정으로 학습한 모델의 고정 Test",
        y_test,
        prediction,
    )

    pd.DataFrame([metrics]).to_csv(
        output_dir / "test_metrics.csv",
        index=False,
    )

    result = baseline.make_feature_table(test, X_test)
    result["prediction"] = prediction
    if "dataset" in test.columns:
        result["dataset"] = test["dataset"].to_numpy()
        domain_metrics = []
        for dataset, group in result.groupby("dataset"):
            scores = baseline.evaluate(f"Test {dataset}", group[baseline.LABEL_COLUMN].to_numpy(),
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
            "model_config": model_metadata(baseline.MODEL_CONFIG),
            "dataset": asdict(baseline.DATASET_CONFIG),
            "feature_mode": baseline.FEATURE_MODE,
            "feature_names": list(baseline.ACTIVE_FEATURE_NAMES),
            "stat_joint_columns": (
                list(baseline.STAT_JOINT_COLUMNS)
                if not baseline.USE_CUSTOM_FEATURES
                else None
            ),
            "feature_config": asdict(baseline.FEATURE_CONFIG),
            "robot_metadata": robot_metadata(),
            "feature_version": baseline.FEATURE_VERSION,
            "labels": {
                "fail": 0,
                "success": 1,
            },
        },
        output_dir / "model.joblib",
    )

    save_evaluation_config(
        output_dir, protocol="test", evaluation_split="fixed_test",
        model_source="development_refit", manifest_path=manifest_path,
        evaluated_episodes=len(test), dataset=baseline.DATASET_CONFIG.name,
        test_manifest=str(manifest_path), retrained=True,
    )

    print(
        f"\n현재 설정으로 학습한 모델과 고정 Test 결과: {output_dir}"
    )

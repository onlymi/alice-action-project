"""일반 교차검증을 실행하고 Development OOF 결과를 저장합니다."""

import json
from dataclasses import asdict
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score

from ..evaluation import save_evaluation_config


def run_cv(baseline, output_dir: Path, *, augmentation_fn=None, before_fit=None, after_fit=None) -> None:
    """Test를 사용하지 않고 기존 5-fold로 학습·검증합니다."""
    from augmentation.config import read_augmentation
    augmentation = read_augmentation()
    if augmentation.enabled and not baseline.USE_CUSTOM_FEATURES:
        raise ValueError('시계열 증강은 custom 동작 특징에서만 지원합니다.')
    (output_dir / 'augmentation_config.json').write_text(
        json.dumps(asdict(augmentation), ensure_ascii=False, indent=2), encoding='utf-8')
    manifest_path = baseline.SPLIT_DIR / "development.csv"
    development = baseline.read_manifest(manifest_path)

    baseline.validate_class_counts(
        development,
        expected=baseline.DATASET_CONFIG.development_counts,
        name="Development",
    )

    dev_mapping = baseline.manifest_mapping(development)

    folds: list[
        tuple[int, pd.DataFrame, pd.DataFrame]
    ] = []

    all_valid_paths: list[str] = []

    # 학습 전에 모든 Fold의 분할을 검사합니다.
    for fold in range(1, baseline.DATASET_CONFIG.n_splits + 1):
        fold_dir = baseline.SPLIT_DIR / f"fold_{fold}"

        train = baseline.read_manifest(fold_dir / "train.csv")
        valid = baseline.read_manifest(fold_dir / "valid.csv")

        train_paths = set(train[baseline.PATH_COLUMN])
        valid_paths = set(valid[baseline.PATH_COLUMN])

        if train_paths & valid_paths:
            raise ValueError(
                f"Fold {fold}: Train과 Valid가 겹칩니다."
            )

        combined = pd.concat(
            [train, valid],
            ignore_index=True,
        )

        if baseline.manifest_mapping(combined) != dev_mapping:
            raise ValueError(
                f"Fold {fold}: Development의 "
                "경로나 라벨과 다릅니다."
            )

        if len(valid) not in baseline.DATASET_CONFIG.valid_sizes or len(train)+len(valid) != len(development):
            raise ValueError(
                f"Fold {fold}: "
                f"Development={len(development)}개와 {baseline.DATASET_CONFIG.n_splits}-fold에 맞는 Train/Valid가 필요합니다."
            )

        if set(train[baseline.LABEL_COLUMN]) != {0, 1}:
            raise ValueError(
                f"Fold {fold}: Train에 "
                "성공·실패가 모두 필요합니다."
            )

        if set(valid[baseline.LABEL_COLUMN]) != {0, 1}:
            raise ValueError(
                f"Fold {fold}: Valid에 "
                "성공·실패가 모두 필요합니다."
            )

        folds.append((fold, train, valid))

        all_valid_paths.extend(
            valid[baseline.PATH_COLUMN].tolist()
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

    if baseline.USE_CUSTOM_FEATURES:
        from features.opening.diagnostics import save_opening_diagnostics
        save_opening_diagnostics({"development": development}, baseline.FEATURE_CONFIG, output_dir)

    for fold, train, valid in folds:
        X_train, y_train = baseline.load_dataset(train)
        X_valid, y_valid = baseline.load_dataset(valid)

        print(f"\n{'=' * 40}")
        print(f"Fold {fold}")
        print(f"Train: {X_train.shape}")
        print(f"Valid: {X_valid.shape}")

        fold_output_dir = output_dir / f"fold_{fold}"

        fold_output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        baseline.save_feature_table(
            train,
            X_train,
            fold_output_dir / "train_features.csv",
        )

        baseline.save_feature_table(
            valid,
            X_valid,
            fold_output_dir / "valid_features.csv",
        )

        # Fold마다 정규화기와 모델을 새로 생성합니다.
        model = baseline.make_model()

        # Train에서만 정규화와 선택한 분류기를 학습합니다.
        X_fit, y_fit = X_train, y_train
        if augmentation.enabled:
            from augmentation.training import augment_train
            augment = augmentation_fn or augment_train
            X_fit, y_fit = augment(train, X_train, y_train, baseline.FEATURE_CONFIG,
                                   baseline.ACTIVE_FEATURE_NAMES, augmentation, fold, fold_output_dir)
            print(f'Train 증강: 원본 {len(y_train)} + 증강 {len(y_fit)-len(y_train)} = {len(y_fit)}')
        if before_fit is not None:
            before_fit(fold)
        model.fit(X_fit, y_fit)
        if after_fit is not None:
            after_fit(fold, model)

        train_pred = baseline.predict_labels(model, X_train)

        print(
            "Train accuracy: "
            f"{accuracy_score(y_train, train_pred):.4f}"
        )

        # 학습에 사용하지 않은 Valid를 평가합니다.
        valid_pred = baseline.predict_labels(model, X_valid)

        from visualization.kmeans import save_kmeans_visualization
        save_kmeans_visualization(
            model, X_train, y_train, train, X_valid, y_valid, valid,
            baseline.ACTIVE_FEATURE_NAMES, fold_output_dir, baseline.FEATURE_CONFIG,
        )

        metrics = baseline.evaluate(
            f"Fold {fold} Valid",
            y_valid,
            valid_pred,
        )

        fold_scores.append({
            "fold": fold,
            **metrics,
        })

        result = baseline.make_feature_table(valid, X_valid)
        result["prediction"] = valid_pred
        result["fold"] = fold

        oof_results.append(result)

    scores = pd.DataFrame(fold_scores)

    oof = pd.concat(
        oof_results,
        ignore_index=True,
    )

    print(f"\n[{baseline.DATASET_CONFIG.n_splits}-fold 평균 ± 표본 표준편차]")

    for name in baseline.METRIC_NAMES:
        values = np.asarray(scores[name], dtype=float)
        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1))

        print(
            f"{name}: {mean:.4f} ± {std:.4f}"
        )

    oof_metrics = baseline.evaluate(
        "Development 전체 OOF",
        oof[baseline.LABEL_COLUMN].to_numpy(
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

    save_evaluation_config(
        output_dir, protocol="cv", evaluation_split="development_oof",
        model_source="fold_refit", manifest_path=manifest_path,
        evaluated_episodes=len(oof), dataset=baseline.DATASET_CONFIG.name,
    )

    print(
        f"\nDevelopment OOF 결과 저장 위치: {output_dir}"
    )

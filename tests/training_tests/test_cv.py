"""일반 CV가 원본 Valid를 평가하고 Train에서만 전처리를 학습하는지 검증합니다."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from augmentation.config import AugmentationConfig, augmentation_settings
from experiment.dataset import DatasetConfig
from models import ModelConfig, create_model
from training import runner

from .fixtures import development_folds, synthetic_features


class CrossValidationTest(unittest.TestCase):
    def test_oof_keeps_original_valid_and_scaler_fits_augmented_train(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            splits, output = root / "splits", root / "results"
            output.mkdir()
            dataset = DatasetConfig(expected_counts={"fail": 6, "success": 6},
                                    test_counts={"fail": 2, "success": 2}, n_splits=2)
            development = development_folds(splits, n_fail=4, n_success=4, n_splits=2)
            models = []
            expected_means = []

            def make_model():
                model = create_model(ModelConfig("decision_tree", {"random_state": 42}))
                models.append(model)
                return model

            def augment(manifest, X, y, feature_config, names, config, fold, output_dir):
                expected_train = pd.read_csv(splits / f"fold_{fold}/train.csv")
                pd.testing.assert_frame_equal(manifest, expected_train)
                X_fit = np.vstack([X, X + 100])
                expected_means.append(X_fit.mean(axis=0))
                return X_fit, np.concatenate([y, y])

            with (
                augmentation_settings(AugmentationConfig(enabled=True)),
                patch.object(runner, "DATASET_CONFIG", dataset),
                patch.object(runner, "SPLIT_DIR", splits),
                patch.object(runner, "load_dataset", side_effect=synthetic_features),
                patch.object(runner, "make_model", side_effect=make_model),
                patch("augmentation.training.augment_train", side_effect=augment),
                patch("features.opening.diagnostics.save_opening_diagnostics"),
            ):
                runner.run_cv(output)

            self.assertEqual(len(models), 2)
            self.assertIsNot(models[0].named_steps["scaler"], models[1].named_steps["scaler"])
            for model, mean in zip(models, expected_means, strict=True):
                np.testing.assert_allclose(model.named_steps["scaler"].mean_, mean)
            oof = pd.read_csv(output / "oof_predictions.csv").set_index("path")
            self.assertTrue(oof.index.is_unique)
            self.assertEqual(set(oof.index), set(development.path))
            for fold in (1, 2):
                valid = pd.read_csv(splits / f"fold_{fold}/valid.csv")
                expected, _ = synthetic_features(valid)
                selected = oof.loc[valid.path]
                self.assertTrue(selected["fold"].eq(fold).all())
                np.testing.assert_array_equal(selected["post_opening_arm_speed"].to_numpy(), expected[:, 0])
            info = json.loads((output / "evaluation_config.json").read_text())
            self.assertEqual(info["evaluation_split"], "development_oof")
            self.assertEqual(info["manifest_path"], str((splits / "development.csv").resolve()))

    def test_overlap_is_rejected_before_any_model_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            splits, output = root / "splits", root / "results"
            output.mkdir()
            dataset = DatasetConfig(expected_counts={"fail": 6, "success": 6},
                                    test_counts={"fail": 2, "success": 2}, n_splits=2)
            development_folds(splits, n_fail=4, n_success=4, n_splits=2)
            train = pd.read_csv(splits / "fold_1/train.csv")
            train.to_csv(splits / "fold_1/valid.csv", index=False)
            with (
                patch.object(runner, "DATASET_CONFIG", dataset),
                patch.object(runner, "SPLIT_DIR", splits),
                patch.object(runner, "make_model") as make_model,
                self.assertRaisesRegex(ValueError, "Train과 Valid가 겹칩니다"),
            ):
                runner.run_cv(output)
            make_model.assert_not_called()
            self.assertFalse((output / "oof_metrics.csv").exists())

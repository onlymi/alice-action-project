"""합성 입력으로 최종 학습 전처리와 원본 Test 경계를 검증합니다."""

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
from training.test.runner import run_final_test

from tests.training_tests.fixtures import development_folds, synthetic_features


class FinalAugmentationTest(unittest.TestCase):
    def test_opt_in_fits_augmented_development_and_evaluates_original_test(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            splits, output = root / "splits", root / "result"
            output.mkdir()
            dataset = DatasetConfig(
                expected_counts={"fail": 6, "success": 6},
                test_counts={"fail": 2, "success": 2},
                n_splits=2,
            )
            development = development_folds(splits, n_fail=4, n_success=4, n_splits=2)
            test = pd.DataFrame({
                "path": [str(splits / f"episode_{i:06}.csv") for i in range(8, 12)],
                "label": [0, 0, 1, 1],
            })
            for path in test.path:
                Path(path).touch()
            test.to_csv(splits / "test.csv", index=False)
            model_config = ModelConfig("decision_tree", {"random_state": 42})
            model = create_model(model_config)
            expected_means = []

            def augment(manifest, X, y, feature_config, names, config, fold, output_dir):
                pd.testing.assert_frame_equal(manifest, development)
                self.assertIsNone(fold)
                X_fit = np.vstack((X, X + 100))
                expected_means.append(X_fit.mean(axis=0))
                return X_fit, np.concatenate((y, y))

            with (
                augmentation_settings(AugmentationConfig(enabled=True)),
                patch.object(runner, "DATASET_CONFIG", dataset),
                patch.object(runner, "SPLIT_DIR", splits),
                patch.object(runner, "MODEL_CONFIG", model_config),
                patch.object(runner, "USE_CUSTOM_FEATURES", True),
                patch.object(runner, "ACTIVE_FEATURE_NAMES", ("synthetic_feature",)),
                patch.object(runner, "load_dataset", side_effect=synthetic_features),
                patch.object(runner, "make_model", return_value=model),
                patch("augmentation.training.augment_train", side_effect=augment),
                patch("features.opening.diagnostics.save_opening_diagnostics"),
                patch("visualization.kmeans.save_kmeans_visualization"),
            ):
                with self.assertRaisesRegex(ValueError, "CV 전용"):
                    run_final_test(runner, output)
                run_final_test(runner, output, train_augmentation=True)

            np.testing.assert_allclose(model.named_steps["scaler"].mean_, expected_means[0])
            predictions = pd.read_csv(output / "test_predictions.csv")
            self.assertEqual(set(predictions.path), {str(Path(path).resolve()) for path in test.path})
            expected, _ = synthetic_features(test)
            np.testing.assert_array_equal(predictions.synthetic_feature, expected[:, 0])


if __name__ == "__main__":
    unittest.main()

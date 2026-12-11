import sys
import tempfile
import unittest
from pathlib import Path
from dataclasses import asdict
from unittest.mock import patch
import joblib
import pandas as pd
from sklearn.dummy import DummyClassifier
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from features.config import FeatureConfig
from training import runner
from training.test.saved_model import evaluate_saved_model


class SavedTest(unittest.TestCase):
    def test_prediction_uses_saved_model_without_fit(self):
        model = DummyClassifier(strategy='constant', constant=1).fit([[0], [1]], [0, 1])
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            model_path = folder / 'model.joblib'
            joblib.dump({'model': model, 'feature_names': ['pre_opening_arm_speed'],
                         'feature_config': asdict(FeatureConfig())}, model_path)
            manifest = pd.DataFrame({'path': [f'episode_{i}.csv' for i in range(8)], 'label': [0]*4+[1]*4})
            with patch.object(runner, 'read_manifest', return_value=manifest), \
                    patch('training.test.saved_model.extract_episode_features', return_value={'pre_opening_arm_speed': .2}), \
                    patch('training.test.saved_model.save_opening_diagnostics'), \
                    patch.object(DummyClassifier, 'fit', side_effect=AssertionError('재학습 발생')):
                out = evaluate_saved_model(runner, model_path, folder / 'test.csv')
            predictions = pd.read_csv(out / 'test_predictions.csv')
            self.assertEqual(predictions.prediction.tolist(), [1]*8)
            self.assertEqual(pd.read_csv(out / 'test_metrics.csv').accuracy.iloc[0], .5)

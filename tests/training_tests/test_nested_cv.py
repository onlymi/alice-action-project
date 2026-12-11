import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from training import runner
from training.nested_cv.runner import run_nested_cv

from .fixtures import development_folds, synthetic_features


class NestedCVTest(unittest.TestCase):
    def test_outer_valid_never_enters_inner_manifests(self):
        settings = {'inner_splits': 3, 'selection_metric': 'accuracy', 'seed': 42,
                    'feature_groups': {'arm': {'features': ('pre_opening_arm_speed',),
                                               'augmentation_enabled': False}},
                    'models': {'lda': {'name': 'lda', 'parameters': {}},
                               'tree': {'name': 'decision_tree', 'parameters': {'max_depth': 2}}}}
        original_features = runner.ACTIVE_FEATURE_NAMES
        with (
            tempfile.TemporaryDirectory() as directory,
            patch('training.nested_cv.runner.nested_settings', return_value=settings),
            patch.object(runner, 'OUTPUT_ROOT', Path(directory)),
            patch.object(runner, 'SPLIT_DIR', Path(directory) / 'splits'),
            patch.object(runner, 'load_dataset', side_effect=synthetic_features),
        ):
            development_folds(runner.SPLIT_DIR, n_fail=17, n_success=23, n_splits=5)
            self.assertEqual(run_nested_cv(runner), 0)
            out = next((Path(directory) / 'nested_cv').iterdir())
            self.assertEqual(len(pd.read_csv(out / 'inner_candidates.csv')), 10)
            self.assertEqual(len(pd.read_csv(out / 'outer_metrics.csv')), 5)
            self.assertTrue((out / 'final/candidate_comparison.md').is_file())
            for metric in ('accuracy', 'balanced_accuracy', 'macro_f1', 'failure_recall'):
                matrix = pd.read_csv(out / 'final' / f'matrix_{metric}.csv', index_col=0)
                self.assertEqual(matrix.shape, (1, 2))
                self.assertTrue(matrix.map(lambda value: '±' in value).all().all())
                self.assertTrue((out / 'outer_1' / f'matrix_{metric}.csv').is_file())
            self.assertEqual(len(pd.read_csv(out / 'oof_predictions.csv')), 40)
            import json
            import joblib
            selected = json.loads((out / 'final/selected_config.json').read_text())
            self.assertEqual(selected['n_original_training_episodes'], 40)
            self.assertEqual(len(pd.read_csv(out / 'final/selection_candidates.csv')), 2)
            saved = joblib.load(out / 'final/model.joblib')
            self.assertEqual(saved['feature_names'], ['pre_opening_arm_speed'])
            self.assertEqual(len(pd.read_csv(out / 'final/development_manifest.csv')), 40)
            for folder in out.glob('outer_[1-5]'):
                valid = set(pd.read_csv(folder / 'valid_manifest.csv').path)
                train = set(pd.read_csv(folder / 'train_manifest.csv').path)
                for fold in range(1, 4):
                    inner_train = set(pd.read_csv(folder / f'inner_{fold}_train.csv').path)
                    inner_valid = set(pd.read_csv(folder / f'inner_{fold}_valid.csv').path)
                    self.assertFalse(inner_train & inner_valid)
                    self.assertFalse((inner_train | inner_valid) & valid)
                    self.assertEqual(inner_train | inner_valid, train)
        self.assertEqual(runner.ACTIVE_FEATURE_NAMES, original_features)

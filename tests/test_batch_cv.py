import sys
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import train_baseline as baseline
from batch_cv import experiment_settings, run_batch_cv, select_entries
from models import ModelConfig, create_model


class BatchCVTest(unittest.TestCase):
    def test_settings_restore_after_error_and_statistics_fallback(self):
        before = (baseline.MODEL_CONFIG, baseline.ACTIVE_FEATURE_NAMES, baseline.FEATURE_MODE)
        with self.assertRaises(RuntimeError):
            with experiment_settings(baseline, (), ModelConfig()):
                self.assertEqual(len(baseline.ACTIVE_FEATURE_NAMES), 104)
                self.assertEqual(baseline.FEATURE_MODE, 'statistics')
                raise RuntimeError('test')
        self.assertEqual(before, (baseline.MODEL_CONFIG, baseline.ACTIVE_FEATURE_NAMES, baseline.FEATURE_MODE))

    def test_invalid_selection(self):
        for selection in ([], ['a', 'a'], ['unknown']):
            with self.assertRaises(ValueError):
                select_entries({'a': ()}, selection, 'test')
        with self.assertRaises(ValueError):
            select_entries({'../bad': ()}, None, 'test')

    def test_both_nu_kernels_fit(self):
        X = np.array([[-2], [-1], [1], [2]])
        for kernel in ('linear', 'rbf'):
            model = create_model(ModelConfig('nu_svm', {'kernel': kernel}))
            model.fit(X, [0, 0, 1, 1])
            self.assertEqual(model.named_steps['classifier'].kernel, kernel)
            np.testing.assert_array_equal(model.predict(X), [0, 0, 1, 1])

    def test_cartesian_product_failure_summary_and_restore(self):
        groups = {'a': ('post_opening_arm_speed',), 'b': ('post_opening_wrist_speed',)}
        models = {'lda': ModelConfig(), 'nu_linear': ModelConfig('nu_svm', {'kernel': 'linear'})}
        calls = []
        original = baseline.ACTIVE_FEATURE_NAMES
        def fake_cv(folder):
            calls.append((baseline.ACTIVE_FEATURE_NAMES, baseline.MODEL_CONFIG.name))
            if folder.parent.name == 'a' and folder.name == 'lda':
                raise ValueError('intentional failure')
            pd.DataFrame([{metric: v for metric in baseline.METRIC_NAMES} for v in [.5, .75]]).to_csv(folder / 'cv_metrics.csv', index=False)
            pd.DataFrame([{metric: .6 for metric in baseline.METRIC_NAMES}]).to_csv(folder / 'oof_metrics.csv', index=False)
        with tempfile.TemporaryDirectory() as directory, patch('batch_cv.FEATURE_GROUPS', groups), patch('batch_cv.MODEL_VARIANTS', models), patch.object(baseline, 'OUTPUT_ROOT', Path(directory)), patch.object(baseline, 'run_cv', side_effect=fake_cv), patch.object(baseline, 'print_experiment_settings'):
            self.assertEqual(run_batch_cv(baseline), 1)
            folder = next((Path(directory) / 'batch_cv').iterdir())
            summary = pd.read_csv(folder / 'summary.csv')
            self.assertEqual(len(calls), 4)
            self.assertEqual(summary.status.to_list(), ['failed', 'success', 'success', 'success'])
            self.assertAlmostEqual(summary.iloc[1].accuracy_mean, .625)
            self.assertAlmostEqual(summary.iloc[1].accuracy_std, np.std([.5, .75], ddof=1))
            self.assertEqual(pd.read_csv(folder / 'matrix_accuracy.csv', index_col=0).shape, (2, 2))
            self.assertIn('실패', (folder / 'comparison.md').read_text())
        self.assertEqual(baseline.ACTIVE_FEATURE_NAMES, original)


if __name__ == '__main__':
    unittest.main()

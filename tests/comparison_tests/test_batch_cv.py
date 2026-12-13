import json
from dataclasses import asdict, replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from training import runner as baseline
from comparison.runner import experiment_settings, run_batch_cv, select_entries
from models import ModelConfig, create_model
from models import model_metadata
from features.config import FEATURE_CONFIG, FEATURE_NAMES
from features.inputs import active_motion_feature_names
from comparison.report import configuration_sections
from comparison.oof import CHANGE_TYPES, save_oof_comparison


class BatchCVTest(unittest.TestCase):
    def test_oof_comparison_checks_identity_and_counts_prediction_flips(self):
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            reference, candidate = folder / 'reference.csv', folder / 'candidate.csv'
            rows = pd.DataFrame({
                'path': [f'old/episode_{index}.csv' for index in range(5)],
                'label': [0, 0, 1, 1, 1],
                'prediction': [1, 0, 1, 0, 1],
                'fold': [1, 2, 3, 4, 5],
            })
            rows.to_csv(reference, index=False)
            rows['path'] = rows['path'].str.replace('old/', 'new/')
            rows['prediction'] = [0, 1, 0, 1, 1]
            rows.iloc[::-1].to_csv(candidate, index=False)
            self.assertEqual(save_oof_comparison(reference, candidate, folder),
                             dict.fromkeys((*CHANGE_TYPES, 'unchanged'), 1))
            rows.loc[0, 'fold'] = 2
            rows.to_csv(candidate, index=False)
            with self.assertRaisesRegex(ValueError, 'fold'):
                save_oof_comparison(reference, candidate, folder)

    def test_group_schema_requires_boolean_and_features(self):
        from experiment.settings import validate_feature_group
        for value in ({'features': ['post_opening_arm_speed']},
                      {'features': ['post_opening_arm_speed'], 'augmentation_enabled': 'false'},
                      {'features': ['post_opening_arm_speed'], 'augmentation_enabled': 1}):
            with self.subTest(value=value), self.assertRaises(ValueError):
                validate_feature_group(value, 'batch.feature_groups.test')

    def test_group_augmentation_overrides_and_restores_with_legacy_support(self):
        from augmentation.config import AugmentationConfig, read_augmentation, augmentation_settings
        common = AugmentationConfig(enabled=False)
        groups = {
            'off': {'features': ('post_opening_arm_speed',), 'augmentation_enabled': False},
            'on': {'features': ('post_opening_arm_speed',), 'augmentation_enabled': True},
            'legacy': ('post_opening_arm_speed',),
        }
        seen = []
        def fake_cv(folder):
            active = read_augmentation()
            seen.append(active.enabled)
            self.assertEqual(active.seed, common.seed)
            pd.DataFrame([{m: .5 for m in baseline.METRIC_NAMES}]*5).to_csv(folder/'cv_metrics.csv', index=False)
            pd.DataFrame([{m: .5 for m in baseline.METRIC_NAMES}]).to_csv(folder/'oof_metrics.csv', index=False)
        with tempfile.TemporaryDirectory() as directory, \
                augmentation_settings(common), \
                patch('comparison.runner.FEATURE_GROUPS', groups), \
                patch('comparison.runner.MODEL_VARIANTS', {'lda': ModelConfig('lda')}), \
                patch.object(baseline, 'OUTPUT_ROOT', Path(directory)), \
                patch.object(baseline, 'run_cv', side_effect=fake_cv), \
                patch.object(baseline, 'print_experiment_settings'):
            self.assertEqual(run_batch_cv(baseline), 0)
            self.assertEqual(seen, [False, True, False])
            self.assertIs(read_augmentation(), common)
            folder = next((Path(directory)/'batch_cv').iterdir())
            snapshot = json.loads((folder/'batch_config.json').read_text())
            self.assertEqual(tuple(snapshot['feature_groups']['on']),
                             active_motion_feature_names(('post_opening_arm_speed',), FEATURE_CONFIG.source))
            self.assertTrue(snapshot['group_augmentation']['on']['enabled'])
            self.assertIn('그룹별 실제 증강 설정', (folder/'comparison.md').read_text())
            for name, enabled in zip(groups, seen):
                actual = json.loads((folder/name/'lda'/'augmentation_config.json').read_text())
                self.assertEqual(actual['enabled'], enabled)

    def test_augmentation_context_restores_after_error(self):
        from augmentation.config import AugmentationConfig, read_augmentation, augmentation_settings
        original = read_augmentation()
        with self.assertRaises(RuntimeError):
            with augmentation_settings(AugmentationConfig(enabled=not original.enabled)):
                raise RuntimeError('test')
        self.assertEqual(read_augmentation(), original)

    def test_shared_feature_configuration(self):
        self.assertIs(baseline.FEATURE_CONFIG, FEATURE_CONFIG)
        self.assertEqual(baseline.ACTIVE_FEATURE_NAMES,
                         active_motion_feature_names(FEATURE_NAMES, FEATURE_CONFIG.source))

    def test_report_uses_saved_settings_and_all_model_defaults(self):
        config = asdict(replace(FEATURE_CONFIG, pre_opening_window_seconds=1.25,
                                post_opening_window_seconds=2.75))
        snapshot = {
            'feature_config': config,
            'feature_groups': {'motion': ('opening_duration_s', 'post_opening_arm_speed'),
                               'statistics': ('statistics',)},
            'models': {'nu_linear': model_metadata(ModelConfig('nu_svm', {'kernel': 'linear'})),
                       'nu_rbf': model_metadata(ModelConfig('nu_svm', {'kernel': 'rbf'}))},
        }
        report = '\n'.join(configuration_sections(snapshot))
        self.assertIn('개방 완료 후 2.75초', report)
        self.assertIn('개방 완료 시각 − 시작 시각', report)
        self.assertIn('| `pre_opening_window_seconds` | `1.25` |', report)
        self.assertIn('closed_positions', report)
        self.assertIn(f'통계 특징 {208 if config["source"] == "both" else 104}개', report)
        self.assertIn('"kernel": "linear"', report)
        self.assertIn('"kernel": "rbf"', report)
        self.assertIn('"nu": 0.5', report)
        self.assertIn('resolved_parameters', report)

    def test_working_hand_statistics_report_matches_input_count(self):
        snapshot = {
            'feature_config': {
                'hand': 'auto', 'source': 'state',
                'statistics_joint_suffixes': ('sh_p', 'sh_r', 'sh_y', 'el_p', 'wr_y', 'wr_p', 'wr_r'),
            },
            'feature_groups': {'statistics': ('statistics',)},
            'models': {},
        }
        report = '\n'.join(configuration_sections(snapshot))
        self.assertIn('통계 특징 28개', report)
        self.assertIn('에피소드별 작업 손의 설정 관절', report)
        snapshot['feature_config']['source'] = 'both'
        self.assertIn('통계 특징 56개', '\n'.join(configuration_sections(snapshot)))

    def test_settings_restore_after_error_and_explicit_statistics(self):
        before = (baseline.MODEL_CONFIG, baseline.ACTIVE_FEATURE_NAMES, baseline.FEATURE_MODE)
        with self.assertRaises(RuntimeError):
            with experiment_settings(baseline, ('statistics',), ModelConfig(name="lda")):
                self.assertEqual(len(baseline.ACTIVE_FEATURE_NAMES),
                                 208 if FEATURE_CONFIG.source == "both" else 104)
                self.assertEqual(baseline.FEATURE_MODE, 'statistics')
                raise RuntimeError('test')
        self.assertEqual(before, (baseline.MODEL_CONFIG, baseline.ACTIVE_FEATURE_NAMES, baseline.FEATURE_MODE))

    def test_empty_feature_group_is_rejected_before_training(self):
        with tempfile.TemporaryDirectory() as directory, patch('comparison.runner.FEATURE_GROUPS', {'empty': ()}), patch('comparison.runner.MODEL_VARIANTS', {'lda': ModelConfig('lda')}), patch.object(baseline, 'OUTPUT_ROOT', Path(directory)), patch.object(baseline, 'run_cv') as train:
            with self.assertRaisesRegex(ValueError, '특징을 선택하세요'):
                run_batch_cv(baseline, model_names=['lda'])
            train.assert_not_called()
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_missing_batch_selection_has_field_specific_error(self):
        with patch('comparison.runner.FEATURE_GROUPS', {}):
            with self.assertRaisesRegex(ValueError, 'batch.feature_groups.*비어'):
                run_batch_cv(baseline)
        with patch('comparison.runner.FEATURE_GROUPS', {'arm': ('post_opening_arm_speed',)}), patch('comparison.runner.MODEL_VARIANTS', {}):
            with self.assertRaisesRegex(ValueError, 'batch.models.*비어'):
                run_batch_cv(baseline)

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
        models = {'lda': ModelConfig(name="lda"), 'nu_linear': ModelConfig('nu_svm', {'kernel': 'linear'})}
        calls = []
        original = baseline.ACTIVE_FEATURE_NAMES
        def fake_cv(folder):
            calls.append((baseline.ACTIVE_FEATURE_NAMES, baseline.MODEL_CONFIG.name))
            if folder.parent.name == 'a' and folder.name == 'lda':
                raise ValueError('intentional failure')
            pd.DataFrame([{metric: v for metric in baseline.METRIC_NAMES} for v in [.5, .75]]).to_csv(folder / 'cv_metrics.csv', index=False)
            pd.DataFrame([{metric: .6 for metric in baseline.METRIC_NAMES}]).to_csv(folder / 'oof_metrics.csv', index=False)
        with tempfile.TemporaryDirectory() as directory, patch('comparison.runner.FEATURE_GROUPS', groups), patch('comparison.runner.MODEL_VARIANTS', models), patch.object(baseline, 'OUTPUT_ROOT', Path(directory)), patch.object(baseline, 'run_cv', side_effect=fake_cv), patch.object(baseline, 'print_experiment_settings'):
            self.assertEqual(run_batch_cv(baseline), 1)
            folder = next((Path(directory) / 'batch_cv').iterdir())
            timing = json.loads((folder / 'batch_runtime.json').read_text())
            self.assertEqual(timing['status'], 'partial_failure')
            self.assertGreaterEqual(timing['elapsed_seconds'], 0)
            self.assertIn('started_at', timing)
            self.assertIn('finished_at', timing)
            self.assertIn('batch-cv 전체 실행 시간', (folder / 'comparison.md').read_text())
            summary = pd.read_csv(folder / 'summary.csv')
            self.assertEqual(len(calls), 4)
            self.assertEqual(summary.status.to_list(), ['failed', 'success', 'success', 'success'])
            self.assertAlmostEqual(summary.iloc[1].accuracy_mean, .625)
            self.assertAlmostEqual(summary.iloc[1].accuracy_std, np.std([.5, .75], ddof=1))
            self.assertEqual(pd.read_csv(folder / 'matrix_accuracy.csv', index_col=0).shape, (2, 2))
            self.assertIn('실패', (folder / 'comparison.md').read_text())
            self.assertIn('특징 계산 기준 (실제 적용값)', (folder / 'comparison.md').read_text())
            self.assertIn('0.6250 ± 0.1768<br>범위: 0.5000~0.7500',
                          (folder / 'comparison.md').read_text())
            matrix = pd.read_csv(folder / 'matrix_accuracy.csv', index_col=0)
            self.assertEqual(matrix.loc['a', 'lda'], '실패')
            self.assertEqual(matrix.loc['b', 'lda'], '0.6250 ± 0.1768')
            self.assertFalse(any('_min' in c or '_max' in c for c in summary.columns))
        self.assertEqual(baseline.ACTIVE_FEATURE_NAMES, original)

    def test_timing_is_saved_on_interruption(self):
        with tempfile.TemporaryDirectory() as directory, \
                patch('comparison.runner.FEATURE_GROUPS', {'arm': ('post_opening_arm_speed',)}), \
                patch('comparison.runner.MODEL_VARIANTS', {'lda': ModelConfig('lda')}), \
                patch.object(baseline, 'OUTPUT_ROOT', Path(directory)), \
                patch.object(baseline, 'run_cv', side_effect=KeyboardInterrupt), \
                patch.object(baseline, 'print_experiment_settings'):
            with self.assertRaises(KeyboardInterrupt):
                run_batch_cv(baseline)
            folder = next((Path(directory) / 'batch_cv').iterdir())
            timing = json.loads((folder / 'batch_runtime.json').read_text())
            self.assertEqual(timing['status'], 'interrupted')
            self.assertGreaterEqual(timing['elapsed_seconds'], 0)
            self.assertIn('전체 소요 시간', (folder / 'comparison.md').read_text())


if __name__ == '__main__':
    unittest.main()

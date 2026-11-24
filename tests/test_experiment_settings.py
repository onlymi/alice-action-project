import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from experiment_settings import read_settings, validate_value

ROOT = Path(__file__).resolve().parents[1]


class ExperimentSettingsTest(unittest.TestCase):
    def test_local_file_controls_all_execution_settings(self):
        config = {
            'model': {'name': 'kmeans', 'parameters': {'n_clusters': 3}},
            'feature_names': ['post_opening_arm_speed'],
            'feature_config': {'pre_opening_window_seconds': 1.25,
                               'post_opening_window_seconds': .75,
                               'finger_joint_suffixes': ['hand_index'],
                               'closed_positions': {'hand_index': 1},
                               'open_positions': {'hand_index': 0}},
            'batch': {'feature_groups': {'arm': ['post_opening_arm_speed'], 'stats': []},
                      'models': {'knn3': {'name': 'knn', 'parameters': {'n_neighbors': 3}}}},
        }
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'experiment.json'
            path.write_text(json.dumps(config))
            result = subprocess.run([sys.executable, '-c', '''
import sys
sys.path.insert(0, 'src')
import train_baseline as b
from batch_config import FEATURE_GROUPS, MODEL_VARIANTS
assert b.MODEL_CONFIG.name == 'kmeans'
assert b.MODEL_CONFIG.parameters == {'n_clusters': 3}
assert b.ACTIVE_FEATURE_NAMES == ('post_opening_arm_speed',)
assert b.FEATURE_CONFIG.post_opening_window_seconds == .75
assert b.FEATURE_CONFIG.finger_joint_suffixes == ('hand_index',)
assert b.FEATURE_CONFIG.closed_positions == {'hand_index': 1.0}
assert FEATURE_GROUPS == {'arm': ('post_opening_arm_speed',), 'stats': ()}
assert MODEL_VARIANTS['knn3'].parameters['n_neighbors'] == 3
'''], cwd=ROOT, env={**os.environ, 'ALICE_EXPERIMENT_CONFIG': str(path)},
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_bad_settings_fail_instead_of_silently_using_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'config.json'
            with patch.dict(os.environ, {'ALICE_EXPERIMENT_CONFIG': str(path)}):
                with self.assertRaisesRegex(ValueError, '파일이 없습니다'):
                    read_settings()
                for data in [{'typo': 1}, {'batch': {'typo': {}}},
                             {'model': {'name': 'knn', 'parameters': []}},
                             {'feature_names': 'post_opening_arm_speed'}]:
                    path.write_text(json.dumps(data))
                    with self.assertRaises(ValueError):
                        read_settings()
                path.write_text('{ invalid json')
                with self.assertRaises(ValueError):
                    read_settings()
        for value in ('1', True, float('inf')):
            with self.assertRaises(ValueError):
                validate_value(value, float, 'window')

    def test_without_local_file_returns_empty_overrides(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {}, clear=True), patch('experiment_settings.ROOT', Path(folder)):
            self.assertEqual(read_settings(), {})


if __name__ == '__main__':
    unittest.main()

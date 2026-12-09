"""패키지 이동 후 기존 명령·새 진입점·프로젝트 경로 회귀 검사."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class PackageEntrypointsTest(unittest.TestCase):
    def test_legacy_and_package_commands_support_same_modes(self):
        commands = ([sys.executable, str(ROOT / 'src/train_baseline.py'), '--help'],
                    [sys.executable, '-m', 'training', '--help'],
                    [str(Path(sys.executable).parent / 'alice-train'), '--help'])
        with tempfile.TemporaryDirectory() as directory:
            for command in commands:
                with self.subTest(command=command):
                    result = subprocess.run(command, cwd=directory, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn('batch-cv', result.stdout)
                    self.assertIn('--feature-groups', result.stdout)

    def test_scatter_legacy_and_module_help(self):
        for command in ([sys.executable, str(ROOT / 'src/plot_feature_scatter.py'), '--help'],
                        [sys.executable, '-m', 'visualization.scatter', '--help']):
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('--annotate', result.stdout)

    def test_root_paths_and_defaults_are_independent_of_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            settings = Path(directory) / 'local.json'
            settings.write_text('{}')
            code = '''
from pathlib import Path
from experiment.paths import PROJECT_ROOT
from experiment.settings import settings_path
from training import runner
from visualization.scatter import ROOT
from comparison.config import FEATURE_GROUPS, MODEL_VARIANTS
assert PROJECT_ROOT == Path(__import__('sys').argv[1])
assert runner.SPLIT_DIR == PROJECT_ROOT / 'data/splits'
assert runner.OUTPUT_ROOT == PROJECT_ROOT / 'outputs/data1/baseline'
assert ROOT == PROJECT_ROOT
assert runner.MODEL_CONFIG.name == ""
assert runner.ACTIVE_FEATURE_NAMES == ()
assert FEATURE_GROUPS == {}
assert MODEL_VARIANTS == {}
'''
            result = subprocess.run([sys.executable, '-c', code, str(ROOT)], cwd=directory,
                env={**os.environ, 'ALICE_EXPERIMENT_CONFIG': str(settings)}, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()

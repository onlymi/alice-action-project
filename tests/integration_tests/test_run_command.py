"""실험 단축 명령의 프로필과 옵션 전달을 확인합니다."""

from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tests import ROOT


class RunCommandTest(unittest.TestCase):
    def test_forwards_mode_profile_and_saved_model_path(self):
        with TemporaryDirectory() as temporary:
            root = Path(temporary).resolve() / "workspace with spaces"
            scripts = root / "scripts"
            scripts.mkdir(parents=True)
            shutil.copy2(ROOT / "scripts/run_profile.sh", scripts)
            command = shutil.copy2(ROOT / "run", root)
            config = root / "experiment.data2.local.json"
            config.touch()
            python = root / ".venv/bin/python"
            python.parent.mkdir(parents=True)
            python.write_text('#!/bin/sh\nprintf "%s\\n" "$ALICE_EXPERIMENT_CONFIG" "$@"\n')
            python.chmod(0o755)
            arguments = ["saved-test", "--model-file", "models/my model.joblib"]
            response = subprocess.run(
                [command, "data2", *arguments], cwd=temporary, text=True, capture_output=True, check=True,
            )
            self.assertEqual(response.stdout.splitlines(), [str(config), "-m", "training", *arguments])
            missing = subprocess.run([command, "data1", "cv"], text=True, capture_output=True)
            self.assertEqual(missing.returncode, 2)
            self.assertIn("experiment.data1.local.json", missing.stderr)

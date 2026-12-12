"""짧은 명령이 선택한 프로필과 방식을 증강 모듈에 전달하는지 검증합니다."""

import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tests import ROOT


class AugmentCommandTest(unittest.TestCase):
    def test_selects_profile_without_running_augmentation(self):
        with TemporaryDirectory() as temporary:
            project = Path(temporary).resolve() / "workspace with spaces"
            bin_dir = project / ".venv/bin"
            bin_dir.mkdir(parents=True)
            executable = bin_dir / "python"
            executable.write_text(
                '#!/bin/sh\nprintf "%s\\n" "$ALICE_EXPERIMENT_CONFIG" "$PYTHONPATH" "$@"\n',
                encoding="utf-8",
            )
            executable.chmod(0o755)
            (project / "scripts").mkdir()
            shutil.copy2(ROOT / "scripts/run_profile.sh", project / "scripts")
            command = shutil.copy2(ROOT / "augment", project)
            for profile, config in (
                ("default", "experiment.local.json"),
                ("combined", "experiment.combined.local.json"),
                ("data1", "experiment.data1.local.json"),
                ("data2", "experiment.data2.local.json"),
            ):
                with self.subTest(profile=profile):
                    (project / config).touch()
                    result = subprocess.run(
                        [command, profile, "jittering", "--fold", "1"], cwd=temporary, text=True, capture_output=True,
                        env={**os.environ, "ALICE_EXPERIMENT_CONFIG": "other.json"}, check=True,
                    )
                    self.assertEqual(result.stdout.splitlines(), [
                        str(project / config), str(project / "src"), "-m", "augmentation.generate", "jittering", "--fold", "1",
                    ])
            invalid = subprocess.run([command, "data2", "unknown"], capture_output=True)
            development = subprocess.run([command, "data2", "local_time_warp", "--development"],
                                         cwd=temporary, text=True, capture_output=True, check=True)
            self.assertEqual(development.stdout.splitlines()[-4:],
                             ["-m", "augmentation.generate", "local_time_warp", "--development"])
            test_export = subprocess.run([command, "data2", "local_time_warp", "--test"],
                                         cwd=temporary, text=True, capture_output=True, check=True)
            self.assertEqual(test_export.stdout.splitlines()[-4:],
                             ["-m", "augmentation.generate", "local_time_warp", "--test"])
            self.assertEqual(invalid.returncode, 2)
            retired = subprocess.run([command, "data1_sim", "smooth"], capture_output=True)
            self.assertEqual(retired.returncode, 2)

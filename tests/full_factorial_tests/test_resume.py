import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from training.full_factorial import runner
from training.full_factorial.conditions import Condition
from training.full_factorial.provenance import result_files, validate_completion
from training import runner as baseline


class ResumeTest(unittest.TestCase):
    def test_completion_rejects_modified_result(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            output = root / "attempt"
            output.mkdir()
            (output / "scores.csv").write_text("accuracy\n1\n")
            marker = root / "complete.json"
            marker.write_text(json.dumps({"fingerprint": "abc", "files": result_files(output)}))
            self.assertTrue(validate_completion(marker, "abc", ("scores.csv",)))
            with self.assertRaisesRegex(ValueError, "입력이"):
                validate_completion(marker, "other", ("scores.csv",))
            (output / "scores.csv").write_text("accuracy\n0\n")
            with self.assertRaisesRegex(ValueError, "변경"):
                validate_completion(marker, "abc", ("scores.csv",))

    def test_same_condition_is_reused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            condition = Condition(42, "group1", "rbf_svm", "none", 0)
            dummy = pd.DataFrame({"path": [str(root / "episode.csv")], "label": [0]})
            calls = []

            def fake_cv(baseline, output, *, augmentation_fn, before_fit, after_fit):
                calls.append(1)
                before_fit(1)
                for name in runner._required("cv"):
                    path = output / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text("synthetic", encoding="utf-8")

            with (
                patch.object(runner, "OUTPUT_ROOT", root),
                patch.object(runner, "read_partition", return_value=(dummy, dummy, [])),
                patch.object(runner, "run_cv", side_effect=fake_cv),
                patch.object(baseline, "validate_feature_settings"),
            ):
                runner._run_one(baseline, condition, "cv", root, "seed-fp", "code-fp", "individual")
                runner._run_one(baseline, condition, "cv", root, "seed-fp", "code-fp", "batch")
                self.assertEqual(len(calls), 1)
                self.assertEqual(len((root / "fit_events.jsonl").read_text().splitlines()), 1)
                with self.assertRaisesRegex(ValueError, "입력이"):
                    runner._run_one(baseline, condition, "cv", root, "changed", "code-fp", "batch")

    def test_test_barrier_rejects_incomplete_cv(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            condition = Condition(42, "group1", "rbf_svm", "none", 0)
            with (
                patch.object(runner, "OUTPUT_ROOT", root / "outputs"),
                patch.object(runner, "RAW_DIR", baseline.DATASET_CONFIG.raw_path),
                patch.object(runner, "prepare_partition", return_value=root),
                patch.object(runner, "fingerprint_inputs", return_value="seed-fp"),
                patch.object(runner, "fingerprint_code", return_value="code-fp"),
                patch.object(runner, "_all_cv_complete", return_value=False),
                patch.object(runner, "_run_one") as run_one,
            ):
                with self.assertRaisesRegex(ValueError, "180개 CV"):
                    runner.run(baseline, "test", condition)
                run_one.assert_not_called()


if __name__ == "__main__":
    unittest.main()

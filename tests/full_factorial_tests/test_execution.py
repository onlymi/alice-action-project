"""격리된 합성 파일을 사용한 전체 조합 실행 경로 검증."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from dataset_split import splitter
from training import runner as baseline
from training.full_factorial import runner
from training.full_factorial.conditions import Condition


class ExecutionTest(unittest.TestCase):
    def test_augmented_cv_and_test_paths_use_and_reuse_cache(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw, split, output = root / "raw", root / "split", root / "output"
            episodes = []
            for label_name, label, count in (("success", 1, 27), ("fail", 0, 21)):
                (raw / label_name).mkdir(parents=True)
                for index in range(count):
                    path = raw / label_name / f"episode_{index:06}.csv"
                    pd.DataFrame({"value": [float(index + label * 30)]}).to_csv(path, index=False)
                    episodes.append({
                        "episode_id": f"data1/{label_name}/{path.name}",
                        "path": str(path), "label": label,
                    })
            test, development, folds = splitter.create_splits(episodes, seed=43)
            split.mkdir()
            splitter.save_manifest(split / "test.csv", test)
            splitter.save_manifest(split / "development.csv", development)
            for fold in folds:
                folder = split / f"fold_{fold['fold']}"
                folder.mkdir()
                splitter.save_manifest(folder / "train.csv", fold["train"])
                splitter.save_manifest(folder / "valid.csv", fold["valid"])
            condition = Condition(43, "group1", "rbf_svm", "jittering", 1)

            def load(manifest):
                x = np.array([float(pd.read_csv(path)["value"].iloc[0]) for path in manifest.path])
                return np.column_stack([x + index for index in range(5)]), manifest.label.to_numpy()

            def transform(frame, feature_config, config, rng):
                result = frame.copy()
                result["value"] += 1
                return result

            def extract(path, config, feature_names):
                value = float(pd.read_csv(path)["value"].iloc[0])
                return {name: value + index for index, name in enumerate(feature_names)}

            with (
                patch.object(runner, "OUTPUT_ROOT", output),
                patch.object(runner, "RAW_DIR", raw),
                patch.object(baseline, "load_dataset", side_effect=load),
                patch("training.full_factorial.cache.resolve_episode_hand", side_effect=lambda path, config: config),
                patch("training.full_factorial.cache.augment_frame", side_effect=transform) as make,
                patch("training.full_factorial.cache.extract_episode_features", side_effect=extract),
                patch("features.opening.diagnostics.save_opening_diagnostics"),
                patch("visualization.kmeans.save_kmeans_visualization"),
            ):
                runner._run_one(baseline, condition, "cv", split, "seed-fp", "code-fp", "individual")
                self.assertEqual(make.call_count, 40)
                runner._run_one(baseline, condition, "test", split, "seed-fp", "code-fp", "individual")
                self.assertEqual(make.call_count, 40)
                logistic = Condition(43, "group1", "logistic_regression_l2", "none", 0)
                runner._run_one(baseline, logistic, "cv", split, "seed-fp", "code-fp", "individual")
                smooth = Condition(43, "group1", "logistic_regression_l2", "smooth", 1)
                runner._run_one(baseline, smooth, "cv", split, "seed-fp", "code-fp", "individual")
                self.assertEqual(make.call_count, 80)
                self.assertEqual(len((output / "fit_events.jsonl").read_text().splitlines()), 16)
                self.assertTrue(runner._complete(condition, "cv", "seed-fp"))
                self.assertTrue(runner._complete(condition, "test", "seed-fp"))
                self.assertTrue(runner._complete(logistic, "cv", "seed-fp"))
                self.assertTrue(runner._complete(smooth, "cv", "seed-fp"))


if __name__ == "__main__":
    unittest.main()

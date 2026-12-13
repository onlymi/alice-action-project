"""Deployment artifacts keep their training rows and cannot be overwritten."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import joblib
import pandas as pd

from training.deployment import runner


class DeploymentTest(unittest.TestCase):
    def test_all_originals_and_copies_are_fitted_and_saved(self):
        with TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root / "splits").mkdir()
            for label, name, split in ((0, "fail", "development"), (1, "success", "test")):
                relative = f"raw/{name}/episode_{label}.csv"
                path = root / relative
                path.parent.mkdir(parents=True)
                path.write_text(f"value\n{label * 10}\n", encoding="utf-8")
                (root / "splits" / f"{split}.csv").write_text(
                    f"episode_id,path,label\nfixture/{name}/{path.name},{relative},{label}\n",
                    encoding="utf-8",
                )
            config_path = root / "config.json"
            config_path.write_text(json.dumps(dict(
                domain="fixture", dataset="fixture", raw_dir="raw", split_dir="splits",
                output_dir="result", expected_counts={"success": 1, "fail": 1},
                feature_names=["value"], feature_config={"hand": "left"},
                model={"name": "logistic_regression", "parameters": {}},
                augmentation={"enabled": True, "save_timeseries": True, "copies_per_original": 1},
            )), encoding="utf-8")

            def extract(path, config, *, feature_names):
                return {"value": float(pd.read_csv(path)["value"].iloc[0])}

            with (patch.object(runner, "PROJECT_ROOT", root),
                  patch.object(runner, "episode_identity_path", side_effect=lambda path: root / path),
                  patch.object(runner, "episode_key", side_effect=lambda path: path.relative_to(root).as_posix()),
                  patch.object(runner, "augment_frame", side_effect=lambda frame, *_: frame + 2),
                  patch.object(runner, "extract_episode_features", side_effect=extract),
                  patch.object(runner.subprocess, "check_output", return_value="fixture-sha")):
                directory = runner.train_deployment(config_path)
                with self.assertRaises(FileExistsError):
                    runner.train_deployment(config_path)

            model = joblib.load(directory / "model.joblib")
            self.assertEqual(model["training_metadata"]["existing_test_count"], 1)
            self.assertEqual(model["training_metadata"]["training_shape"], [4, 1])
            self.assertEqual(model["pipeline"].named_steps["scaler"].mean_.tolist(), [6.0])
            self.assertEqual(pd.read_csv(directory / "training_features.csv")["value"].tolist(),
                             [0.0, 2.0, 10.0, 12.0])

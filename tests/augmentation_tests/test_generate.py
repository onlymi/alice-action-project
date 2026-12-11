"""학습과 별개로 재현 가능한 증강 CSV 및 출처 목록을 생성하는지 검증합니다."""

import json
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from augmentation.config import AugmentationConfig
from augmentation.generate import generate
from experiment.dataset import DatasetConfig
from features.config import FeatureConfig


class GenerateAugmentationTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.dataset = DatasetConfig(
            name="synthetic",
            raw_dir=str(self.root / "raw"),
            split_dir=str(self.root / "splits"),
            output_root=str(self.root / "results"),
            expected_counts={"fail": 3, "success": 3},
            test_counts={"fail": 1, "success": 1},
            n_splits=2,
        )
        self.features = FeatureConfig(hand="right", position_unit="rad")
        times = np.array([0.0, 0.1, 0.3, 0.6])
        self.frame = pd.DataFrame({"timestamp": times})
        for joint in self.features.arm_joint_suffixes + self.features.wrist_joint_suffixes:
            self.frame[f"state.r_{joint}"] = times
            self.frame[f"action.r_{joint}"] = times + 0.25
        self.dataset.split_path.mkdir()
        self.output = self.root / "augmentation"
        splits: dict[str, list[dict[str, str | int]]] = {"development": [], "test": []}
        for label, name in ((0, "fail"), (1, "success")):
            folder = self.dataset.raw_path / name
            folder.mkdir(parents=True)
            for index in range(3):
                path = folder / f"episode_{index}.csv"
                split = "test" if index == 2 else "development"
                if split == "test":
                    path.touch()  # Test 시계열을 읽으면 빈 파일 오류가 납니다.
                else:
                    self.frame.to_csv(path, index=False)
                splits[split].append({"path": str(path), "label": label, "episode_id": f"{name}/{index}"})
        for split, rows in splits.items():
            pd.DataFrame(rows).to_csv(self.dataset.split_path / f"{split}.csv", index=False)

    def test_both_methods_save_reproducible_development_copies(self):
        copies = {}
        for method in ("smooth", "jittering"):
            with self.subTest(method=method):
                config = AugmentationConfig(method=method, copies_per_original=2, save_timeseries=False)
                first = generate(self.dataset, self.features, config, self.output)
                second = generate(self.dataset, self.features, config, self.output)
                manifest = pd.read_csv(first / "augmentation_manifest.csv")
                self.assertEqual(first.parent.name, method)
                self.assertEqual(len(manifest), 8)
                self.assertEqual(manifest.source_episode_id.nunique(), 4)
                self.assertEqual(set(manifest.working_hand), {"right"})
                self.assertTrue(all(not name.endswith("/2") for name in manifest.source_episode_id))
                for source, relative in manifest[["source_path", "augmented_path"]].itertuples(index=False, name=None):
                    assert isinstance(source, str) and isinstance(relative, str)
                    self.assertEqual((first / relative).read_bytes(), (second / relative).read_bytes())
                    augmented = pd.read_csv(first / relative)
                    pd.testing.assert_frame_equal(pd.read_csv(source), self.frame)
                    np.testing.assert_array_equal(augmented.timestamp, self.frame.timestamp)
                    np.testing.assert_allclose(augmented["action.r_wr_y"] - augmented["state.r_wr_y"], 0.25)
                metadata = json.loads((first / "augmentation_config.json").read_text())
                self.assertEqual(metadata["augmented_episodes"], 8)
                self.assertTrue(metadata["augmentation"]["save_timeseries"])
                copies[method] = (first / str(manifest.augmented_path.iloc[0])).read_bytes()
        self.assertNotEqual(copies["smooth"], copies["jittering"])

    def test_overlap_stops_before_creating_output(self):
        path = self.dataset.split_path / "test.csv"
        test = pd.read_csv(path)
        dev = pd.read_csv(self.dataset.split_path / "development.csv")
        test.loc[0, "path"] = dev.loc[0, "path"]
        test.to_csv(path, index=False)
        with self.assertRaisesRegex(ValueError, "Development와 Test"):
            generate(self.dataset, self.features, AugmentationConfig(), self.output)
        self.assertFalse(self.output.exists())

    def test_invalid_input_does_not_publish_partial_generation(self):
        invalid = self.dataset.raw_path / "success" / "episode_1.csv"
        self.frame.drop(columns="state.r_wr_y").to_csv(invalid, index=False)
        with self.assertRaisesRegex(ValueError, "state.r_wr_y"):
            generate(self.dataset, self.features, replace(AugmentationConfig(), seed=3), self.output)
        self.assertEqual(list((self.output / self.dataset.name / "smooth").iterdir()), [])

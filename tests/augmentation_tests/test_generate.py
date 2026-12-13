"""학습과 별개로 재현 가능한 증강 CSV 및 출처 목록을 생성하는지 검증합니다."""

import json
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from augmentation.config import AugmentationConfig
from augmentation.generate import generate, main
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

        fold_dir = self.dataset.split_path / "fold_1"
        fold_dir.mkdir()
        development = pd.DataFrame(splits["development"])
        development.iloc[[0, 2]].to_csv(fold_dir / "train.csv", index=False)
        development.iloc[[1, 3]].to_csv(fold_dir / "valid.csv", index=False)
        fold_dir = self.dataset.split_path / "fold_2"
        fold_dir.mkdir()
        development.iloc[[1, 3]].to_csv(fold_dir / "train.csv", index=False)
        development.iloc[[0, 2]].to_csv(fold_dir / "valid.csv", index=False)

    def test_both_methods_save_reproducible_development_copies(self):
        copies = {}
        for method in ("smooth", "jittering"):
            with self.subTest(method=method):
                config = AugmentationConfig(method=method, copies_per_original=2, save_timeseries=False)
                first = generate(self.dataset, self.features, config, self.output, 1)
                before = {p.relative_to(first): p.read_bytes() for p in first.rglob("*.csv")}
                (first / "fail" / "stale.csv").write_text("old")
                (first / "2025-01-01").mkdir()
                second = generate(self.dataset, self.features, config, self.output, 1)
                self.assertEqual(first, second)
                self.assertFalse((first / "fail" / "stale.csv").exists())
                self.assertTrue((first / "2025-01-01").is_dir())
                self.assertEqual(before, {p.relative_to(second): p.read_bytes() for p in second.rglob("*.csv")})
                manifest = pd.read_csv(first / "augmentation_manifest.csv")
                self.assertEqual(first.name, "fold_1")
                self.assertEqual(len(manifest), 4)
                self.assertEqual(manifest.source_episode_id.nunique(), 2)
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
                self.assertEqual(metadata["augmented_episodes"], 4)
                self.assertTrue(metadata["augmentation"]["save_timeseries"])
                copies[method] = (first / str(manifest.augmented_path.iloc[0])).read_bytes()
        self.assertNotEqual(copies["smooth"], copies["jittering"])

    def test_development_and_folds_have_separate_sources(self):
        config = AugmentationConfig(copies_per_original=1)
        for fold, expected in ((1, 2), (2, 2), (None, 4)):
            output = generate(self.dataset, self.features, config, self.output, fold)
            manifest = pd.read_csv(output / "augmentation_manifest.csv")
            self.assertEqual(len(manifest), expected)
            self.assertTrue(all(not name.endswith("/2") for name in manifest.source_episode_id))
            self.assertEqual(output.name, "development" if fold is None else f"fold_{fold}")

    def test_development_command_requests_every_fold_and_development(self):
        with patch("sys.argv", ["generate", "smooth", "--development"]), \
             patch("augmentation.generate.read_dataset_config", return_value=self.dataset), \
             patch("augmentation.generate.read_augmentation", return_value=AugmentationConfig()), \
             patch("augmentation.generate.generate", return_value=self.output) as mocked:
            main()
        self.assertEqual([call.args[4] for call in mocked.call_args_list], [1, 2, None])

    def test_test_export_uses_only_test_sources_and_records_purpose(self):
        for label in ("fail", "success"):
            self.frame.to_csv(self.dataset.raw_path / label / "episode_2.csv", index=False)
        config = AugmentationConfig(method="jittering", copies_per_original=2)
        output = generate(self.dataset, self.features, config, self.output, None, test_export=True)
        self.assertEqual(output.name, "test")
        manifest = pd.read_csv(output / "augmentation_manifest.csv")
        self.assertEqual(len(manifest), 4)
        self.assertEqual(set(manifest.source_episode_id), {"fail/2", "success/2"})
        metadata = json.loads((output / "augmentation_config.json").read_text())
        self.assertEqual(metadata["source_split"], "test")
        self.assertEqual(metadata["purpose"], "external_sharing_only")
        self.assertIsNone(metadata["train_manifest"])
        self.assertEqual(metadata["source_manifest"], str(self.dataset.split_path / "test.csv"))
        with self.assertRaises(ValueError):
            generate(self.dataset, self.features, config, self.output, 1, test_export=True)

    def test_test_command_requests_only_test_export(self):
        with patch("sys.argv", ["generate", "smooth", "--test"]), \
             patch("augmentation.generate.read_dataset_config", return_value=self.dataset), \
             patch("augmentation.generate.read_augmentation", return_value=AugmentationConfig()), \
             patch("augmentation.generate.generate", return_value=self.output) as mocked:
            main()
        self.assertEqual(mocked.call_count, 1)
        self.assertIsNone(mocked.call_args.args[4])
        self.assertTrue(mocked.call_args.kwargs["test_export"])

    def test_failed_regeneration_preserves_existing_output(self):
        config = AugmentationConfig()
        output = generate(self.dataset, self.features, config, self.output, 1)
        previous = {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()}
        invalid = self.dataset.raw_path / "success" / "episode_0.csv"
        self.frame.drop(columns="state.r_wr_y").to_csv(invalid, index=False)
        with self.assertRaises(ValueError):
            generate(self.dataset, self.features, config, self.output, 1)
        self.assertEqual(previous, {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()})

    def test_warp_records_plans_and_rejects_fold_overlap(self):
        for name in ("fail", "success"):
            path = self.dataset.raw_path / name / "episode_0.csv"
            frame = pd.read_csv(path)
            for source in ("action", "state"):
                for suffix in self.features.finger_joint_suffixes:
                    frame[f"{source}.r_{suffix}"] = frame.timestamp
            frame.to_csv(path, index=False)
        config = AugmentationConfig(method="local_time_warp", copies_per_original=3)
        output = generate(self.dataset, self.features, config, self.output, 1)
        manifest = pd.read_csv(output / "augmentation_manifest.csv")
        self.assertEqual(len(manifest), 6)
        for _, group in manifest.groupby("source_episode_id"):
            plans = [tuple((x["original_edge"], x["inserted_rows"]) for x in json.loads(value))
                     for value in group.insertion_plan]
            self.assertEqual(len(set(plans)), 3)
            self.assertTrue(group.duration_increase_seconds.gt(0).all())
        fold_dir = self.dataset.split_path / "fold_1"
        train = pd.read_csv(fold_dir / "train.csv")
        train.to_csv(fold_dir / "valid.csv", index=False)
        with self.assertRaisesRegex(ValueError, "Train/Valid"):
            generate(self.dataset, self.features, config, self.output, 1)

    def test_overlap_stops_before_creating_output(self):
        path = self.dataset.split_path / "test.csv"
        test = pd.read_csv(path)
        dev = pd.read_csv(self.dataset.split_path / "development.csv")
        test.loc[0, "path"] = dev.loc[0, "path"]
        test.to_csv(path, index=False)
        with self.assertRaisesRegex(ValueError, "Development와 Test"):
            generate(self.dataset, self.features, AugmentationConfig(), self.output, 1)
        self.assertFalse(self.output.exists())

    def test_invalid_input_does_not_publish_partial_generation(self):
        invalid = self.dataset.raw_path / "success" / "episode_0.csv"
        self.frame.drop(columns="state.r_wr_y").to_csv(invalid, index=False)
        with self.assertRaisesRegex(ValueError, "state.r_wr_y"):
            generate(self.dataset, self.features, replace(AugmentationConfig(), seed=3), self.output, 1)
        self.assertEqual(list((self.output / self.dataset.name / "smooth" / "fold_1").iterdir()), [])

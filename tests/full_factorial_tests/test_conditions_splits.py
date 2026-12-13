from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pandas as pd

from dataset_split import splitter
from training.full_factorial.conditions import Condition, all_conditions
from training.full_factorial.splits import prepare_partition, validate_partition


class ConditionsAndSplitsTest(unittest.TestCase):
    def test_conditions_and_hyperparameters(self):
        conditions = all_conditions()
        self.assertEqual(len(conditions), 180)
        self.assertEqual(len({(c.seed, c.key) for c in conditions}), 180)
        self.assertEqual(Counter(c.seed for c in conditions), {42: 60, 43: 60, 44: 60})
        self.assertEqual(sum(c.copies == 0 for c in conditions), 18)
        for condition in conditions:
            self.assertEqual(len(condition.features), 10 if condition.feature_group == "group3" else 5)
            self.assertEqual(condition.model_config.parameters["C"], 1.0)
            self.assertEqual(condition.model_config.parameters["random_state"], 42)
            self.assertEqual(condition.augmentation.seed, 42)
            self.assertTrue(condition.augmentation.save_timeseries)
            self.assertEqual(condition.augmentation.enabled, bool(condition.copies))
            if condition.copies:
                self.assertEqual(condition.augmentation.copies_per_original, condition.copies)
                self.assertEqual(condition.augmentation.amplitude_rad, 0.05 if condition.method == "smooth" else 0.005)
        with self.assertRaises(ValueError):
            Condition(42, "group1", "rbf_svm", "smooth", 0)

    def make_data(self, tmp_path):
        raw = tmp_path / "data1_sim"
        episodes = []
        for cls, label, count in (("success", 1, 27), ("fail", 0, 21)):
            folder = raw / cls
            folder.mkdir(parents=True)
            for index in range(count):
                path = folder / f"episode_{index:06}.csv"
                path.write_text("synthetic\n", encoding="utf-8")
                episodes.append({
                    "episode_id": f"data1/{cls}/{path.name}",
                    "path": str(path),
                    "label": label,
                })
        return raw, episodes

    def test_split_seed_and_leakage(self):
        with tempfile.TemporaryDirectory() as temp:
            raw, episodes = self.make_data(Path(temp))
            for seed in (42, 43, 44):
                test, development, folds = splitter.create_splits(episodes, seed=seed)
                cv = [(pd.DataFrame(f["train"]), pd.DataFrame(f["valid"])) for f in folds]
                dev, held_out = pd.DataFrame(development), pd.DataFrame(test)
                validate_partition(dev, held_out, cv, raw)
                bad_test = held_out.copy()
                bad_test.iloc[0] = dev.iloc[0]
                with self.assertRaisesRegex(ValueError, "겹칩니다"):
                    validate_partition(dev, bad_test, cv, raw)
                train, valid = cv[0]
                bad_train = train.copy()
                bad_train.iloc[0] = valid.iloc[0]
                with self.assertRaisesRegex(ValueError, "겹칩니다"):
                    validate_partition(dev, held_out, [(bad_train, valid), *cv[1:]], raw)

    def test_foreign_path_and_label_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw, episodes = self.make_data(root)
            test, development, folds = splitter.create_splits(episodes, seed=43)
            dev, held_out = pd.DataFrame(development), pd.DataFrame(test)
            cv = [(pd.DataFrame(f["train"]), pd.DataFrame(f["valid"])) for f in folds]
            bad = dev.copy()
            bad.loc[0, "label"] = 1 - bad.loc[0, "label"]
            with self.assertRaisesRegex(ValueError, "라벨"):
                validate_partition(bad, held_out, cv, raw)
            foreign = root / "episode.csv"
            foreign.write_text("synthetic\n", encoding="utf-8")
            bad = dev.copy()
            bad.loc[0, "path"] = str(foreign)
            with self.assertRaisesRegex(ValueError, "경로"):
                validate_partition(bad, held_out, cv, raw)

    def test_created_partition_is_reused_only_with_matching_seed_and_sources(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            raw, episodes = self.make_data(root)
            for row in episodes:
                row['sha256'] = row['episode_id']
            destination = root / 'seed_43'
            with patch.object(splitter, 'RAW_DIR', raw), patch.object(splitter, 'collect_episodes', return_value=episodes):
                prepare_partition(43, destination, raw, root / 'unused')
                prepare_partition(43, destination, raw, root / 'unused')
                episodes[0]['sha256'] = 'changed'
                with self.assertRaisesRegex(ValueError, '원본 해시'):
                    prepare_partition(43, destination, raw, root / 'unused')


if __name__ == "__main__":
    unittest.main()

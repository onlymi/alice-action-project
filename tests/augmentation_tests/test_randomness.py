import unittest

import numpy as np
import pandas as pd

from augmentation.config import AugmentationConfig
from augmentation.randomness import copy_rng
from augmentation.transforms import augment_frame
from features.config import FeatureConfig


class RandomnessTest(unittest.TestCase):
    def setUp(self):
        self.feature = FeatureConfig()
        self.config = AugmentationConfig(method='local_time_warp', warp_segments_range=(1, 2))
        self.frame = pd.DataFrame({'timestamp': np.arange(8, dtype=float) * 0.037})
        for source in ('action', 'state'):
            for suffix in (self.feature.wrist_joint_suffixes + self.feature.arm_joint_suffixes
                           + self.feature.finger_joint_suffixes):
                self.frame[f'{source}.{self.feature.side}_{suffix}'] = self.frame.timestamp ** 2

    def copies(self, name, count):
        plans, results = set(), []
        for number in range(1, count + 1):
            rng, entropy = copy_rng(42, name, number)
            result = augment_frame(self.frame, self.feature, self.config, rng, plans)
            results.append((result, entropy))
        return results

    def test_stable_distinct_and_original(self):
        original = self.frame.copy()
        first = self.copies('data1/fail/episode.csv', 3)
        self.copies('data2/fail/episode.csv', 2)
        second = self.copies('data1/fail/episode.csv', 5)
        plans = []
        for (left, entropy), (right, entropy2) in zip(first, second):
            pd.testing.assert_frame_equal(left, right)
            self.assertEqual(entropy, entropy2)
            segments = left.attrs['local_time_warp']
            plan = tuple((item['original_edge'], item['inserted_rows']) for item in segments)
            self.assertEqual(len(plan), len({edge for edge, _ in plan}))
            self.assertTrue(all(1 <= n <= 3 for _, n in plan))
            expected = sum((self.frame.timestamp.iloc[edge + 1] - self.frame.timestamp.iloc[edge]) * n
                           for edge, n in plan)
            self.assertAlmostEqual(left.attrs['duration_increase_seconds'], expected)
            plans.append(plan)
        self.assertEqual(len(set(plans)), 3)
        pd.testing.assert_frame_equal(original, self.frame)

    def test_episode_processing_order_and_copy_count(self):
        names = ('data1/fail/episode.csv', 'data2/success/episode.csv')
        forward = {name: self.copies(name, 3) for name in names}
        reverse = {name: self.copies(name, 5) for name in reversed(names)}
        for name in names:
            for (before, entropy), (after, later_entropy) in zip(forward[name], reverse[name]):
                pd.testing.assert_frame_equal(before, after)
                self.assertEqual(before.attrs, after.attrs)
                self.assertEqual(entropy, later_entropy)

    def test_exhaustion(self):
        self.frame = self.frame.iloc[:2].copy()
        self.config = AugmentationConfig(method='local_time_warp', warp_rows_range=(1, 1))
        with self.assertRaisesRegex(ValueError, 'No distinct'):
            self.copies('episode', 2)


if __name__ == '__main__':
    unittest.main()

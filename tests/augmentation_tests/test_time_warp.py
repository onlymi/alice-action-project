import unittest

import numpy as np
import pandas as pd

from augmentation.config import AugmentationConfig
from augmentation.time_warp import kinematics, plot_comparison, quintic
from augmentation.transforms import augment_frame
from features.config import FeatureConfig


class TimeWarpTest(unittest.TestCase):
    def setUp(self):
        self.feature = FeatureConfig(timestamp_scale_to_seconds=0.001)
        self.config = AugmentationConfig(method='local_time_warp', warp_rows_range=[3, 3])
        self.frame = pd.DataFrame({'timestamp': [0, 37]})
        for source, factor in [('action', 1), ('state', -2)]:
            for suffix in (self.feature.wrist_joint_suffixes + self.feature.arm_joint_suffixes
                           + self.feature.finger_joint_suffixes):
                self.frame[f'{source}.{self.feature.side}_{suffix}'] = [0, factor]

    def warp(self, config=None):
        return augment_frame(self.frame, self.feature, config or self.config,
                             np.random.default_rng(42))

    def test_quintic_boundaries(self):
        h = 0.037
        p0, p1, v0, v1, a0, a1 = [np.array([x, -2*x]) for x in (2, 3, 4, -1, 7, 9)]
        coeff = quintic(p0, p1, v0, v1, a0, a1, h)
        for degree, (left, right) in enumerate(((p0, p1), (v0, v1), (a0, a1))):
            derivative = np.polynomial.polynomial.polyder(coeff, m=degree) / h**degree
            np.testing.assert_allclose(derivative[0], left)
            np.testing.assert_allclose(derivative.sum(axis=0), right, atol=1e-9)

    def test_shared_clock_and_derivatives(self):
        warped = self.warp()
        np.testing.assert_allclose(warped.timestamp, [0, 37, 74, 111, 148])
        for column in self.frame.columns[1:]:
            np.testing.assert_allclose(warped[column], np.linspace(0, self.frame[column][1], 5))
        column = self.frame.columns[1]
        v, a, j = kinematics(warped.timestamp.to_numpy() / 1000, warped[column].to_numpy())
        np.testing.assert_allclose(v, 1 / 0.148)
        np.testing.assert_allclose([a, j], 0, atol=1e-8)
        fig = plot_comparison(self.frame, warped, 'timestamp', 0.001, column)
        self.assertEqual([len(ax.lines) for ax in fig.axes], [2] * 4)

    def test_invalid_clock(self):
        for end in (0, -1, np.nan, np.inf):
            with self.subTest(end=end), self.assertRaises(ValueError):
                self.frame.loc[1, 'timestamp'] = end
                self.warp()
        self.frame.loc[1, 'timestamp'] = 37
        with self.assertRaisesRegex(ValueError, 'gap'):
            self.warp(AugmentationConfig(method='local_time_warp', max_gap_seconds=0.01))

    def test_multiple_segments_and_boundary_diagnostics(self):
        self.frame = pd.concat([self.frame.iloc[[0]], self.frame.iloc[[0]],
                                self.frame.iloc[[1]], self.frame.iloc[[0]]], ignore_index=True)
        self.frame['timestamp'] = [0, 37, 90, 121]
        result = self.warp(AugmentationConfig(method='local_time_warp',
                           warp_segments_range=[2, 2], warp_rows_range=[3, 3]))
        diagnostics = result.attrs['local_time_warp']
        edges = {row['original_edge'] for row in diagnostics}
        self.assertEqual(len(result), 10)
        steps = np.diff(self.frame.timestamp)
        np.testing.assert_allclose(np.diff(result.timestamp),
                                   np.repeat(steps, [4 if i in edges else 1 for i in range(3)]))
        originals = np.r_[0, np.cumsum([4 if i in edges else 1 for i in range(3)])]
        np.testing.assert_array_equal(result.iloc[originals, 1:], self.frame.iloc[:, 1:])
        self.assertTrue(any(row['boundary_max_abs_delta']['jerk'] > 0 for row in diagnostics))
        self.assertTrue(any(row['max_sample_overshoot'] > 0 for row in diagnostics))

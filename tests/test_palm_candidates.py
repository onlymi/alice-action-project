import sys
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch
import unittest

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from features.extractor import extract_episode_features
from features.motion.palm import path_efficiency, progress_dispersion_mean
import test_extended_features as fixtures


class PalmCandidatesTest(unittest.TestCase):
    setUp = fixtures.ExtendedFeaturesTest.setUp

    def test_path_straight_return_and_turn(self):
        times = np.array([0., .4, 1.])
        self.assertAlmostEqual(path_efficiency(times, np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0]]), 0, 1, .001), 1)
        self.assertAlmostEqual(path_efficiency(times, np.array([[0, 0, 0], [1, 0, 0], [0, 0, 0]]), 0, 1, .001), 0)
        self.assertAlmostEqual(path_efficiency(times, np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0]]), 0, 1, .001), np.sqrt(2)/2)

    def test_path_small_distance_and_partial_intervals(self):
        times = np.array([0., 1., 2.])
        for distance in (0, .0005, .001):
            xyz = np.column_stack((times * distance/2, times*0, times*0))
            self.assertEqual(path_efficiency(times, xyz, 0, 2, .001), 0)
        xyz = np.array([[0, 0, 0], [1, 0, 0], [0, 0, 0]])
        # .5 -> 1 -> .75, path .75, net .25.
        self.assertAlmostEqual(path_efficiency(times, xyz, .5, 1.25, .001), 1/3)
        with self.assertRaisesRegex(ValueError, 'palm_path_min_travel_m'):
            path_efficiency(times, xyz, 0, 2, None)
        with self.assertRaises(ValueError):
            path_efficiency(times, xyz, 1, 1, .001)
        with self.assertRaisesRegex(ValueError, '관찰 구간'):
            path_efficiency(times, xyz, -1, 2, .001)

    def test_dispersion_time_weight_and_normalization(self):
        times = np.array([0., 1., 3.])
        progress = np.array([[0., 0.], [0., 2.], [0., 2.]])
        # Population std = [0,1,1]. Integral = .5+2, not sample mean 2/3.
        self.assertAlmostEqual(progress_dispersion_mean(times, progress, 0, 3), 2.5/3)
        self.assertAlmostEqual(progress_dispersion_mean(times, progress, .5, 2), 1.375/1.5)
        self.assertEqual(progress_dispersion_mean(times, np.ones((3, 5)), 0, 3), 0)
        with self.assertRaises(ValueError):
            progress_dispersion_mean(times, progress, 1, 1)

    def test_fk_path_and_post_tilt_range_through_extractor(self):
        t = self.df.timestamp.to_numpy()
        transforms = np.tile(np.eye(4), (len(t), 1, 1))
        transforms[:, 0, 3] = 2*t
        transforms[:, :3, :3] = Rotation.from_euler('y', (.2*t)[:, None]).as_matrix()
        names = ('opening_palm_path_efficiency', 'post_opening_palm_tilt_range_rad')
        config = replace(self.config, position_unit='rad', palm_tilt_axis='z',
                         palm_path_min_travel_m=.001, post_opening_window_seconds=.45)
        with patch('features.motion.palm.forward_transforms', return_value=transforms):
            values = extract_episode_features(self.path, config, feature_names=names)
        np.testing.assert_allclose(list(values.values()), [1, .09], atol=1e-12)
        # Include interior tilt maximum even when start and end tilt agree.
        angles = .2 + 2*np.maximum(0, .2 - np.abs(t-1.4))
        transforms[:, :3, :3] = Rotation.from_euler('y', angles[:, None]).as_matrix()
        with patch('features.motion.palm.forward_transforms', return_value=transforms):
            values = extract_episode_features(self.path, config, feature_names=names)
        self.assertAlmostEqual(values[names[1]], .4)
        with patch('features.motion.palm.forward_transforms', return_value=transforms):
            with self.assertRaisesRegex(ValueError, '관찰 구간'):
                extract_episode_features(self.path, replace(config, post_opening_window_seconds=10), feature_names=names)

    def test_tracking_error_slope_signed_l2_and_excludes_start(self):
        name = 'pre_opening_tracking_error_slope'
        # Use irregular timestamps to distinguish time regression from frame regression.
        times = self.df.timestamp.to_numpy() ** 2
        self.df['timestamp'] = times
        for direction in (-1, 0, 1):
            for suffix in self.config.arm_joint_suffixes:
                self.df[f'state.l_{suffix}'] = 0.
                self.df[f'action.l_{suffix}'] = 3 + direction*times + np.where(times >= 1, 100, 0)
            self.df.to_csv(self.path, index=False)
            config = replace(self.config, source='state', post_velocity_group='arm')
            value = extract_episode_features(self.path, config, feature_names=(name,))[name]
            self.assertAlmostEqual(value, 2*direction, places=10)
        with self.assertRaisesRegex(ValueError, '관찰 구간'):
            extract_episode_features(self.path, replace(config, pre_opening_window_seconds=10), feature_names=(name,))
        with self.assertRaisesRegex(ValueError, '샘플'):
            extract_episode_features(self.path, replace(config, pre_opening_window_seconds=.2), feature_names=(name,))

    def test_both_keeps_tracking_once_and_progress_separate(self):
        names = ('pre_opening_tracking_error_slope', 'opening_finger_progress_dispersion_mean')
        # Same state fingers, action fingers differ by one normalized unit.
        self.df['action.l_hand_index'] += 1
        self.df.to_csv(self.path, index=False)
        config = replace(self.config, source='both', position_unit='unconfirmed')
        result = extract_episode_features(self.path, config, feature_names=names)
        self.assertEqual(tuple(result), (names[0], 'state__'+names[1], 'action__'+names[1]))
        np.testing.assert_allclose(list(result.values()), [0, 0, .5], atol=1e-12)

    def test_path_floor_config_validation(self):
        for value in (0, -1, float('nan'), float('inf')):
            with self.assertRaisesRegex(ValueError, 'palm_path_min_travel_m'):
                replace(self.config, palm_path_min_travel_m=value)


if __name__ == '__main__':
    unittest.main()

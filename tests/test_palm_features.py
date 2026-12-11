import sys
import unittest
from pathlib import Path
from dataclasses import replace
from unittest.mock import patch

import numpy as np
from scipy.spatial.transform import Rotation

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from features.config import FeatureConfig
from features.extractor import extract_episode_features
from features.motion.palm import midpoint_spread, motion_onset
import test_extended_features as fixtures


class PalmFeaturesTest(unittest.TestCase):
    setUp = fixtures.ExtendedFeaturesTest.setUp

    def test_fk_features_through_extractor(self):
        t = self.df.timestamp.to_numpy()
        transforms = np.tile(np.eye(4), (len(t), 1, 1))
        transforms[:, :3, :3] = Rotation.from_euler('y', (.2*t)[:, None]).as_matrix()
        transforms[:, 2, 3] = 2*t
        transforms[:, 0, 3] = np.maximum(t-1.2, 0)*.1
        names = ('opening_start_palm_tilt_rad', 'opening_palm_tilt_change_rad',
                 'opening_palm_vertical_velocity_mean',
                 'post_opening_palm_horizontal_displacement_m', 'opening_finger_midpoint_spread_s')
        config = replace(self.config, position_unit='rad', palm_tilt_axis='z')
        with patch('features.motion.palm.forward_transforms', return_value=transforms):
            result = extract_episode_features(self.path, config, feature_names=names)
        np.testing.assert_allclose(list(result.values()), [.2, .04, 2, .05, 0], atol=1e-12)
        with patch('features.motion.palm.forward_transforms', return_value=transforms):
            with self.assertRaisesRegex(ValueError, 'palm_tilt_axis'):
                extract_episode_features(self.path, replace(config, palm_tilt_axis=None), feature_names=names[:1])

    def test_both_sources_and_returning_motion(self):
        t = self.df.timestamp.to_numpy()
        transforms = np.tile(np.eye(4), (len(t), 1, 1))
        transforms[:, 2, 3] = -t
        # A round trip has zero net displacement despite nonzero travel.
        transforms[:, 0, 3] = np.maximum(0, .25 - np.abs(t-1.45))
        config = replace(self.config, position_unit='rad', source='both')
        names = ('opening_palm_vertical_velocity_mean',
                 'post_opening_palm_horizontal_displacement_m')
        with patch('features.motion.palm.forward_transforms', return_value=transforms):
            result = extract_episode_features(self.path, config, feature_names=names)
        np.testing.assert_allclose(list(result.values()), [-1, -1, 0, 0], atol=1e-12)
        self.assertEqual(tuple(result), ('state__'+names[0], 'action__'+names[0],
                                         'state__'+names[1], 'action__'+names[1]))

    def test_midpoint_interpolates_first_crossing(self):
        t = np.array([0., .1, .3, .6])
        progress = np.array([[0, 0], [.8, .2], [.1, .8], [1, 1]])
        self.assertAlmostEqual(midpoint_spread(t, progress, .1, .6), .2-.0625)
        with self.assertRaisesRegex(ValueError, '50%'):
            midpoint_spread(t, np.ones((4, 2)), .1, .6)

    def test_onset_signed_delay_hold_and_no_detection(self):
        t = np.arange(31) / 10
        config = replace(self.config, pre_opening_window_seconds=1,
                         post_opening_window_seconds=1,
                         palm_motion_speed_threshold_m_s=.05, palm_motion_hold_seconds=.2)
        for onset in (.8, 1.4):
            palm = np.column_stack((.1*np.maximum(t-onset, 0), t*0, t*0))
            self.assertAlmostEqual(motion_onset(t, palm, 1, 1.2, config), onset-1.2)
        self.assertIsNone(motion_onset(t, np.zeros((31, 3)), 1, 1.2, config))
        self.assertIsNone(motion_onset(t, np.column_stack((t, t*0, t*0)), 1, 1.2, config))
        with self.assertRaisesRegex(ValueError, '지정'):
            motion_onset(t, np.zeros((31, 3)), 1, 1.2, self.config)

    def test_detected_pair_distinguishes_missing_and_zero_delay(self):
        names = ('palm_motion_onset_detected', 'palm_motion_onset_relative_to_opening_complete_s')
        config = replace(self.config, position_unit='rad', source='both',
                         palm_motion_speed_threshold_m_s=.02, palm_motion_hold_seconds=.1)
        transforms = np.tile(np.eye(4), (len(self.df), 1, 1))
        for delay, expected in ((None, [0, 0, 0, 0]), (0., [1, 1, 0, 0]),
                                (-.2, [1, 1, -.2, -.2])):
            with patch('features.motion.palm.forward_transforms', return_value=transforms), \
                 patch('features.motion.palm.motion_onset', return_value=delay):
                values = extract_episode_features(self.path, config, feature_names=names)
            np.testing.assert_allclose(list(values.values()), expected)
        for source in ('state', 'both'):
            for single in names:
                with self.assertRaisesRegex(ValueError, '함께 선택'):
                    extract_episode_features(self.path, replace(config, source=source), feature_names=(single,))
        with self.assertRaisesRegex(ValueError, '함께 선택'):
            config.validate_feature_selection(('state__'+names[0], 'action__'+names[1]))
        # Missing settings and truncated records remain genuine errors.
        with self.assertRaisesRegex(ValueError, '지정'):
            with patch('features.motion.palm.forward_transforms', return_value=transforms):
                extract_episode_features(self.path, replace(config, source='state', palm_motion_hold_seconds=None), feature_names=names)
        with self.assertRaisesRegex(ValueError, '관찰 구간'):
            with patch('features.motion.palm.forward_transforms', return_value=transforms):
                extract_episode_features(self.path, replace(config, source='state', post_opening_window_seconds=100), feature_names=names)

    def test_new_settings_require_positive_finite_values(self):
        for key in ('palm_motion_speed_threshold_m_s', 'palm_motion_hold_seconds'):
            for value in (0, -1, float('nan'), float('inf')):
                with self.assertRaises(ValueError):
                    replace(self.config, **{key: value})
        with self.assertRaises(ValueError):
            replace(self.config, palm_tilt_axis='invalid')


if __name__ == '__main__':
    unittest.main()

import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.spatial.transform import Rotation

from features.config import FeatureConfig
from features.motion.phase_features import HAND_SUFFIXES, phase_features, post_release_angular_speed
from features.motion.phases import _smooth, estimate_phases


class PhaseFeatureAuditTest(unittest.TestCase):
    def test_grasp_max_hand_closure_uses_six_joints_until_opening(self):
        config = FeatureConfig(position_unit='rad', source='state')
        times = np.arange(6, dtype=float)
        hand = np.zeros((6, len(HAND_SUFFIXES)))
        hand[1] = .4
        hand[2] = .7
        hand[3] = .9
        hand[4] = 1.2  # opening starts here and must be excluded
        hand[5] = 1.5
        def get_positions(columns):
            return hand if len(columns) == len(HAND_SUFFIXES) else np.zeros((6, 7))
        episode = SimpleNamespace(timestamps=times, get_positions=get_positions)
        transforms = np.tile(np.eye(4), (6, 1, 1))
        phases = np.array(['approach', 'grasp', 'grasp', 'lift', 'lift', 'place'])
        with patch('features.motion.phase_features.load_episode', return_value=episode), \
             patch('features.motion.phase_features.forward_transforms', return_value=transforms), \
             patch('features.motion.phase_features.estimate_phases', return_value=phases):
            result = phase_features(Path('unused.csv'), config, ('grasp_max_hand_closure',), opening_start=4.)
        self.assertAlmostEqual(result['grasp_max_hand_closure'], .9)

    def test_smoothing_preserves_constant_endpoints(self):
        np.testing.assert_allclose(_smooth(np.ones(30)), 1)
        # Constant closure must take the low-signal branch rather than invent a grasp.
        palm = np.zeros((30, 3))
        self.assertEqual(len(estimate_phases(palm, np.ones(30), np.arange(30) / 30)), 30)

    def test_true_rotation_angle_and_release_boundaries(self):
        times = np.array([0., 1., 2., 3.])
        rotations = Rotation.from_euler('z', np.array([0, 90, 90, 120])[:, None], degrees=True).as_matrix()
        # The 90-degree interval ending at release must not leak into the post window.
        self.assertAlmostEqual(post_release_angular_speed(times, rotations, 1, 2), 0)
        # Include the interval containing a fractional endpoint, exclude the one starting there.
        self.assertAlmostEqual(post_release_angular_speed(times, rotations, 1, 2.5), np.pi / 6)
        # sin(theta) is not theta for a large inter-frame rotation.
        self.assertAlmostEqual(post_release_angular_speed(times, rotations, 0, 1), np.pi / 2)

    def test_thumb_gap_preserves_negative_difference(self):
        config = FeatureConfig(position_unit='rad', source='state')
        times = np.arange(6, dtype=float)
        hand = np.tile([-1., 1., -1., 1., -.2, .4], (6, 1))
        hand[0] = 100  # outside grasp/lift; must be excluded
        def get_positions(columns):
            return hand if len(columns) == len(HAND_SUFFIXES) else np.zeros((6, 7))
        episode = SimpleNamespace(timestamps=times, get_positions=get_positions)
        transforms = np.tile(np.eye(4), (6, 1, 1))
        name = 'grasp_lift_thumb_finger_gap_mean'
        with patch('features.motion.phase_features.load_episode', return_value=episode), \
             patch('features.motion.phase_features.forward_transforms', return_value=transforms), \
             patch('features.motion.phase_features.estimate_phases', return_value=np.array(
                 ['approach', 'grasp', 'lift', 'lift', 'carry_right', 'place'])):
            result = phase_features(Path('unused.csv'), config, (name,))
        self.assertAlmostEqual(result[name], -.7)


if __name__ == '__main__':
    unittest.main()

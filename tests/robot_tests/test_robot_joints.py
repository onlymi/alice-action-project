import json
from pathlib import Path
import tempfile
import unittest

import numpy as np
import pandas as pd

from robot.joints import (JOINT_SUFFIXES, load_joint_info, csv_joint_name,
                          validate_joint_positions, robot_metadata)
from features.config import FeatureConfig
from features.episode import load_episode
from features.opening.events import calculate_opening_progress


class RobotJointsTest(unittest.TestCase):
    def test_both_mode_validates_opening_reference_as_state(self):
        config = FeatureConfig(
            source='both', position_unit='rad', finger_joint_suffixes=('hand_index',),
            validate_urdf_limits=True, finger_mapping_confirmed=True,
            closed_positions={'hand_index': 1.0}, open_positions={'hand_index': 0.0},
        )
        config.validate_opening_calibration()

    def test_document_counts_and_joint_types(self):
        joints = load_joint_info()
        self.assertEqual(len(joints), 76)
        self.assertEqual(sum(j.joint_type == 'revolute' for j in joints.values()), 43)
        self.assertEqual(sum(j.independent for j in joints.values()), 33)
        self.assertIsNone(joints['l_hand'].lower)
        self.assertFalse(joints['l_hand'].independent)
        self.assertIsNone(joints['left_wheel_joint'].upper)
        self.assertEqual(joints['left_index_distal_joint'].mimic_multiplier, 1.155)
        self.assertEqual(joints['left_index_distal_joint'].mimic_joint, 'left_index_proximal_joint')

    def test_asymmetric_limits_and_metadata(self):
        joints = load_joint_info()
        left, right = joints['l_wr_r'].lower, joints['r_wr_r'].lower
        assert left is not None and right is not None
        self.assertAlmostEqual(left, -np.pi / 2)
        self.assertAlmostEqual(right, -np.pi / 9)
        self.assertEqual(joints['l_sh_p'].effort, 120)
        self.assertEqual(joints['l_sh_p'].velocity, 13.3)
        metadata = json.loads(json.dumps(robot_metadata()))
        self.assertEqual(len(metadata['urdf_sha256']), 64)
        self.assertEqual(len(metadata['joints']), 76)

    def test_missing_link_elements_and_attributes(self):
        for connection in ('<parent link="a"/>', '<parent/><child link="b"/>'):
            with self.subTest(connection=connection), tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'broken.urdf'
                path.write_text('<robot name="test"><joint name="broken" type="fixed">'
                                + connection + '</joint></robot>')
                with self.assertRaisesRegex(ValueError, 'parent 또는 child'):
                    load_joint_info(path)

    def test_all_csv_aliases(self):
        for side in ('l', 'r'):
            for suffix in JOINT_SUFFIXES:
                name = csv_joint_name(f'action.{side}_{suffix}', finger_mapping_confirmed=True)
                self.assertTrue(load_joint_info()[name].independent)
        with self.assertRaisesRegex(ValueError, '대응 확인'):
            csv_joint_name('state.l_hand_thumb_y')

    def test_position_validation_and_units(self):
        validate_joint_positions([[0], [-1]], ['state.l_el_p'], position_unit='rad')
        with self.assertRaisesRegex(ValueError, 'URDF 범위'):
            validate_joint_positions([[.1]], ['state.l_el_p'], position_unit='rad')
        with self.assertRaisesRegex(ValueError, 'rad'):
            validate_joint_positions([[0]], ['state.l_el_p'], position_unit='unconfirmed')

    def test_explicit_limit_calibration(self):
        config = FeatureConfig(
            position_unit='rad', finger_mapping_confirmed=True,
            opening_calibration='urdf_limits', finger_joint_suffixes=('hand_index',),
            closed_at_upper={'hand_index': True}, validate_urdf_limits=True,
        )
        closed, opened = config.opening_reference_positions()
        self.assertEqual(closed, {'hand_index': 1.41})
        self.assertEqual(opened, {'hand_index': 0})
        np.testing.assert_allclose(calculate_opening_progress(np.array([[1.41], [.705], [0]]), config),
                                   [[0], [.5], [1]])
        with self.assertRaisesRegex(ValueError, '방향'):
            FeatureConfig(position_unit='rad', opening_calibration='urdf_limits')
        with self.assertRaisesRegex(ValueError, '동시에'):
            FeatureConfig(opening_calibration='urdf_limits', closed_positions={'hand_index': 1})

    def test_episode_range_check(self):
        config = FeatureConfig(position_unit='rad', validate_urdf_limits=True,
                               finger_mapping_confirmed=True)
        df = pd.DataFrame({column: [0, 0] for column in config.required_columns})
        df['timestamp'] = [0, 1]
        df['action.l_wr_y'] = [0, 10]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'episode.csv'
            df.to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, 'action.l_wr_y'):
                load_episode(path, config)


if __name__ == '__main__':
    unittest.main()

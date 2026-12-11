import sys
import tempfile
from pathlib import Path
from dataclasses import replace
import unittest
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from robot.kinematics import forward_positions
from features.config import FeatureConfig
from features.extractor import extract_episode_features
from features.descriptions import describe_feature
from features.motion.spatial import LOW_WRIST_MOTION_DELAY, LOW_WRIST_MOTION_DURATION, low_wrist_motion_features
from dataclasses import asdict


class ForwardKinematicsTest(unittest.TestCase):
    def test_alice_zero_pose_and_shoulder_rotation(self):
        for side,y in [('l',.24),('r',-.24)]:
            q={f'{side}_{j}':np.zeros(3) for j in ('sh_p','sh_r','sh_y','el_p','wr_y','wr_p','wr_r')}
            q[f'{side}_sh_p'][1]=np.pi/2
            q[f'{side}_el_p'][2]=np.pi/2
            prefix='left' if side=='l' else 'right'
            elbow=forward_positions(q,f'{prefix}_arm_link_4')
            wrist=forward_positions(q,f'{prefix}_arm_link_5')
            np.testing.assert_allclose(elbow,[[0,y,-.26],[-.26,y,0],[0,y,-.26]],atol=1e-12)
            np.testing.assert_allclose(wrist,[[0,y,-.515],[-.515,y,0],[-.255,y,-.26]],atol=1e-12)

    def test_origin_rotation_then_axis_rotation_and_missing_values(self):
        xml='''<robot name="test"><link name="root"/><link name="a"/><link name="tip"/>
        <joint name="turn" type="continuous"><parent link="root"/><child link="a"/>
        <origin xyz="1 0 0" rpy="0 0 1.5707963267948966"/><axis xyz="0 0 1"/></joint>
        <joint name="end" type="fixed"><parent link="a"/><child link="tip"/><origin xyz="1 0 0"/></joint></robot>'''
        with tempfile.TemporaryDirectory() as folder:
            path=Path(folder)/'test.urdf';path.write_text(xml)
            actual=forward_positions({'turn':[0,np.pi/2]},'tip',reference_link='root',urdf_path=path)
            np.testing.assert_allclose(actual,[[1,1,0],[0,0,0]],atol=1e-12)
            with self.assertRaisesRegex(ValueError,'관절값이 없습니다'):
                forward_positions({'other':[0]},'tip',reference_link='root',urdf_path=path)
            with self.assertRaisesRegex(ValueError,'경로'):
                forward_positions({'turn':[0]},'tip',reference_link='unknown',urdf_path=path)


class SpatialFeaturesTest(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.path=Path(self.temp.name)/'episode.csv'
        self.config=FeatureConfig(source='state',position_unit='rad',
            finger_joint_suffixes=('hand_index','hand_thumb_p'),
            closed_positions={'hand_index':0,'hand_thumb_p':1},
            open_positions={'hand_index':1,'hand_thumb_p':0})
        t=np.arange(21)/10;self.df=pd.DataFrame({'timestamp':t})
        progress=np.where(t<1,0,np.where(t<1.2,.5,1))
        for suffix in self.config.arm_joint_suffixes+self.config.wrist_joint_suffixes:
            self.df[self.config.column_name(suffix)]=0.
        self.df['state.l_hand_index']=progress
        self.df['state.l_hand_thumb_p']=1-progress
        self.df.to_csv(self.path,index=False)

    def test_height_speed_and_normalized_direction(self):
        names=('opening_start_elbow_height_m','opening_start_wrist_height_m',
               'opening_elbow_linear_speed_m_s','opening_wrist_linear_speed_m_s',
               'opening_mean_finger_progress_rate__hand_index',
               'opening_mean_finger_progress_rate__hand_thumb_p')
        actual=extract_episode_features(self.path,self.config,feature_names=names)
        np.testing.assert_allclose(list(actual.values()),[-.26,-.515,0,0,2.5,2.5],atol=1e-12)
        self.assertEqual(tuple(actual),names)
        self.assertTrue(all('사용자 정의' not in describe_feature(n,asdict(self.config)) for n in names))
        from visualization.pairwise import axis_label
        self.assertIn('(m)',axis_label(names[0],{}))
        self.assertIn('(m/s)',axis_label(names[2],{}))
        self.assertIn('(1/s)',axis_label(names[4],{}))

    def test_spatial_speed_is_euclidean_path_length(self):
        self.df['state.l_sh_p']=self.df.timestamp # 1 rad/s shoulder pitch
        self.df.to_csv(self.path,index=False)
        names=('opening_elbow_linear_speed_m_s','opening_wrist_linear_speed_m_s')
        actual=extract_episode_features(self.path,self.config,feature_names=names)
        # sample chords, not analytic arc length: radius * 2*sin(dt/2)/dt
        expected=2*np.sin(.1/2)/.1*np.array([.26,.515])
        np.testing.assert_allclose(list(actual.values()),expected,atol=1e-12)

    def test_thumb_rotation_needs_explicit_calibration_and_preserves_sign(self):
        name='opening_mean_finger_progress_rate__hand_thumb_y'
        self.df['state.l_hand_thumb_y']=-self.df.timestamp
        self.df.to_csv(self.path,index=False)
        with self.assertRaisesRegex(ValueError,'hand_thumb_y.*기준값'):
            extract_episode_features(self.path,self.config,feature_names=(name,))
        c=replace(self.config,closed_positions={**self.config.closed_positions,'hand_thumb_y':0},
                  open_positions={**self.config.open_positions,'hand_thumb_y':1})
        actual=extract_episode_features(self.path,c,feature_names=(name,))
        self.assertAlmostEqual(actual[name],-1)
        with self.assertRaisesRegex(ValueError,'rad'):
            extract_episode_features(self.path,replace(self.config,position_unit='deg'),feature_names=('opening_start_wrist_height_m',))

    def test_wrist_completion_height_and_signed_change(self):
        complete_name = 'opening_complete_wrist_height_m'
        change_name = 'opening_wrist_height_change_m'
        shoulder = self.config.column_name('sh_p')
        for start_angle, end_angle in ((0.0, np.pi / 2), (np.pi / 2, 0.0)):
            with self.subTest(start_angle=start_angle, end_angle=end_angle):
                self.df[shoulder] = np.where(self.df.timestamp < 1.2, start_angle, end_angle)
                self.df.to_csv(self.path, index=False)
                start_height = -.515 * np.cos(start_angle)
                end_height = -.515 * np.cos(end_angle)
                for name, expected in ((complete_name, end_height),
                                       (change_name, end_height - start_height)):
                    actual = extract_episode_features(self.path, self.config, feature_names=(name,))
                    self.assertAlmostEqual(actual[name], expected)

    def test_low_wrist_motion_uses_latest_contiguous_interval(self):
        config = replace(self.config, pre_opening_window_seconds=4.0,
                         pre_opening_low_wrist_height_threshold_m=-0.25,
                         pre_opening_low_wrist_min_horizontal_speed_m_s=0.5)
        times = np.arange(6, dtype=float)
        xyz = np.column_stack(([0, 1, 1, 2, 3, 3], np.zeros(6), np.full(6, -.4)))
        actual = low_wrist_motion_features(times, xyz, 4.5, config)
        self.assertEqual(actual, {LOW_WRIST_MOTION_DURATION: 2.0, LOW_WRIST_MOTION_DELAY: 0.5})
        actual = low_wrist_motion_features(times, xyz, 4.0, config)
        self.assertEqual(actual[LOW_WRIST_MOTION_DELAY], 0.0)

    def test_low_wrist_stationary_episode_has_no_motion(self):
        config = replace(self.config, pre_opening_window_seconds=0.5,
                         pre_opening_low_wrist_height_threshold_m=-0.25,
                         pre_opening_low_wrist_min_horizontal_speed_m_s=0.1)
        names = (LOW_WRIST_MOTION_DURATION, LOW_WRIST_MOTION_DELAY)
        actual = extract_episode_features(self.path, config, feature_names=names)
        self.assertEqual(actual, {LOW_WRIST_MOTION_DURATION: 0.0, LOW_WRIST_MOTION_DELAY: -1.0})
        with self.assertRaisesRegex(ValueError, 'pre_opening_low_wrist_height_threshold_m'):
            extract_episode_features(self.path, self.config, feature_names=names)


if __name__=='__main__':unittest.main()

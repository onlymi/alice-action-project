import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from features.config import FeatureConfig
from features.extractor import extract_episode_features


class ExtendedFeaturesTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'episode.csv'
        self.config = FeatureConfig(
            finger_joint_suffixes=('hand_index', 'hand_middle'),
            closed_positions={'hand_index': 0, 'hand_middle': 0},
            open_positions={'hand_index': 1, 'hand_middle': 1},
            still_speed_threshold=0.01,
            stage_column='stage', stage_names=('approach', 'release'),
        )
        t = np.arange(21) / 10
        self.df = pd.DataFrame({'timestamp': t, 'stage': np.where(t < 1, 'approach', 'release')})
        for source in ('action', 'state'):
            for suffix in self.config.finger_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = np.where(t < 1, 0, np.where(t < 1.2, 0.5, 1))
            for suffix in self.config.wrist_joint_suffixes + self.config.arm_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = 2 * t + (0.25 if source == 'action' else 0)
        self.df.to_csv(self.path, index=False)

    def extract(self, names):
        return extract_episode_features(self.path, self.config, feature_names=names)

    def test_constant_velocity_and_stages(self):
        names = (
            "pre_opening_joint_speed", "post_opening_max_joint_speed",
            "post_opening_joint_travel", "finger_completion_spread_s",
            "opening_progress_reversal", "pre_opening_still_duration_s",
            "post_opening_mean_abs_acceleration", "post_opening_max_abs_acceleration",
            "tracking_error_mae", "tracking_error_max_abs", "opening_joint_velocity_std",
            "stage_duration_s__approach", "stage_duration_s__release",
        )
        values = self.extract(names)
        self.assertEqual(tuple(values), names)
        expected = {
            'pre_opening_joint_speed': 2, 'post_opening_max_joint_speed': 2,
            'post_opening_joint_travel': 1, 'finger_completion_spread_s': 0,
            'opening_progress_reversal': 0, 'pre_opening_still_duration_s': 0,
            'post_opening_mean_abs_acceleration': 0,
            'post_opening_max_abs_acceleration': 0, 'tracking_error_mae': .25,
            'tracking_error_max_abs': .25, 'opening_joint_velocity_std': 0,
            'stage_duration_s__approach': 1, 'stage_duration_s__release': 1,
        }
        for name, value in expected.items():
            with self.subTest(name=name):
                self.assertAlmostEqual(values[name], value)

    def test_opening_at_different_times_and_durations(self):
        # 에피소드마다 시작 시각·개방 시간을 바꾸어 고정 시간대에 의존하지 않음을 확인합니다.
        for start, duration in ((.8, .2), (4.2, .7), (12.0, 1.1)):
            with self.subTest(start=start, duration=duration):
                t = np.round(np.arange(201) / 10, 8)
                df = pd.DataFrame({'timestamp': t})
                for source in ('action', 'state'):
                    for suffix in self.config.finger_joint_suffixes:
                        df[f'{source}.l_{suffix}'] = np.where(
                            t < start, 0, np.where(t < start + duration - 1e-8, .5, 1))
                    for suffix in self.config.wrist_joint_suffixes + self.config.arm_joint_suffixes:
                        df[f'{source}.l_{suffix}'] = 2 * t
                df.to_csv(self.path, index=False)
                values = self.extract(('opening_duration_s', 'post_opening_joint_speed'))
                self.assertAlmostEqual(values['opening_duration_s'], duration)
                self.assertAlmostEqual(values['post_opening_joint_speed'], 2)

    def test_unknown_feature(self):
        with self.assertRaisesRegex(ValueError, "지원하지 않는 특징"):
            self.extract(("unknown_feature",))

    def test_original_call(self):
        values = extract_episode_features(self.path, self.config)
        self.assertEqual(set(values), {"opening_duration_s", "post_opening_joint_speed"})
        self.assertAlmostEqual(values["opening_duration_s"], .2)
        self.assertAlmostEqual(values["post_opening_joint_speed"], 2)

    def test_lazy_selection_and_missing_state(self):
        self.df = self.df.drop(columns=[c for c in self.df if c.startswith('state.')])
        self.df.to_csv(self.path, index=False)
        self.assertAlmostEqual(self.extract(('opening_duration_s',))['opening_duration_s'], .2)
        with self.assertRaisesRegex(ValueError, '컬럼'):
            self.extract(('tracking_error_mae',))

    def test_missing_threshold_and_insufficient_window(self):
        with self.assertRaisesRegex(ValueError, 'still_speed_threshold'):
            extract_episode_features(self.path, replace(self.config, still_speed_threshold=None),
                                     feature_names=('pre_opening_still_duration_s',))
        with self.assertRaisesRegex(ValueError, '관찰 구간'):
            extract_episode_features(self.path, replace(self.config, post_opening_window_seconds=2),
                                     feature_names=('post_opening_joint_travel',))

    def test_reversal_and_completion_spread(self):
        for source in ('action', 'state'):
            self.df[f'{source}.l_hand_index'] = [0]*10 + [.5, .3, 1, 1] + [1]*7
            self.df[f'{source}.l_hand_middle'] = [0]*10 + [.5, .5, .5, .5, 1, 1] + [1]*5
        self.df.to_csv(self.path, index=False)
        values = self.extract(('opening_progress_reversal', 'finger_completion_spread_s'))
        self.assertAlmostEqual(values['opening_progress_reversal'], .1)
        self.assertAlmostEqual(values['finger_completion_spread_s'], .2)


if __name__ == '__main__':
    unittest.main()

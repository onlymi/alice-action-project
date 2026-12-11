import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from features.config import FeatureConfig
from features.extractor import extract_episode_features


class OpeningFixture(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / 'episode.csv'
        self.config = FeatureConfig(
            # 합성 데이터는 전후 0.5초 창에 맞춰 만들어져 있습니다.
            pre_opening_window_seconds=0.5,
            post_opening_window_seconds=0.5,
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



class ExtendedFeaturesTest(OpeningFixture):
    def test_both_uses_the_same_state_selected_hand_for_motion_features(self):
        from working_hand import FINGERS

        time = self.df.timestamp.to_numpy()
        progress = self.df["state.l_hand_index"].to_numpy()
        for suffix in FINGERS:
            self.df[f"state.l_{suffix}"] = 0
            self.df[f"state.r_{suffix}"] = progress
            self.df[f"action.l_{suffix}"] = 10 * progress
            self.df[f"action.r_{suffix}"] = progress
        for suffix in self.config.arm_joint_suffixes + self.config.wrist_joint_suffixes:
            self.df[f"state.r_{suffix}"] = 3 * time
            self.df[f"action.r_{suffix}"] = 5 * time
        self.df.to_csv(self.path, index=False)
        config = replace(self.config, hand="auto", source="both")
        names = ("action__pre_opening_arm_speed", "state__pre_opening_arm_speed")
        values = extract_episode_features(self.path, config, feature_names=names)
        self.assertEqual(tuple(values), names)
        np.testing.assert_allclose(list(values.values()), [5, 3])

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

    def test_wrist_still_arm_moving(self):
        t = self.df.timestamp.to_numpy()
        for source in ('action', 'state'):
            for suffix in self.config.wrist_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = 0
            for suffix in self.config.arm_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = 3 * t
        self.df.to_csv(self.path, index=False)
        # 이름으로 지정한 부위는 일반 설정이 wrist여도 각각 독립적으로 계산합니다.
        values = self.extract(('post_opening_wrist_speed', 'post_opening_arm_speed'))
        self.assertAlmostEqual(values['post_opening_wrist_speed'], 0)
        self.assertAlmostEqual(values['post_opening_arm_speed'], 3)
        for group, speed in (('wrist', 0), ('arm', 3), ('wrist_and_arm', 12 / 7)):
            config = replace(self.config, post_velocity_group=group)
            values = extract_episode_features(self.path, config, feature_names=(
                'pre_opening_joint_speed', 'post_opening_joint_travel', 'post_opening_max_joint_speed'))
            self.assertAlmostEqual(values['pre_opening_joint_speed'], speed)
            self.assertAlmostEqual(values['post_opening_joint_travel'], .5 * speed)
            self.assertAlmostEqual(values['post_opening_max_joint_speed'], 0 if group == 'wrist' else 3)

    def test_travel_is_speed_times_window_for_every_group(self):
        # 비선형 위치·불규칙 시간 간격에서 경계의 부분 구간까지 검증합니다.
        self.df['timestamp'] = np.arange(len(self.df)) ** 1.2 / 10
        t = self.df.timestamp.to_numpy()
        for source in ('action', 'state'):
            for i, suffix in enumerate(self.config.wrist_joint_suffixes + self.config.arm_joint_suffixes):
                self.df[f'{source}.l_{suffix}'] = np.sin(t * (i + 1))
        self.df.to_csv(self.path, index=False)
        for group in ('wrist', 'arm', 'wrist_and_arm'):
            for window in (.37, .5, .73):
                with self.subTest(group=group, window=window):
                    config = replace(self.config, post_velocity_group=group, post_opening_window_seconds=window)
                    speed = extract_episode_features(self.path, config, feature_names=('post_opening_joint_speed',))
                    travel = extract_episode_features(self.path, config, feature_names=('post_opening_joint_travel',))
                    self.assertAlmostEqual(travel['post_opening_joint_travel'],
                                           window * speed['post_opening_joint_speed'])

    def test_pre_wrist_and_arm_use_pre_window_and_ignore_general_group(self):
        t = self.df.timestamp.to_numpy()
        for source in ('action', 'state'):
            for suffix in self.config.wrist_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = np.where(t <= 1, t, 1 + 2 * (t - 1))
            for suffix in self.config.arm_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = np.where(t <= 1, 3 * t, 3 + 5 * (t - 1))
        self.df.to_csv(self.path, index=False)
        names = ('pre_opening_wrist_speed', 'pre_opening_arm_speed',
                 'post_opening_wrist_speed', 'post_opening_arm_speed')
        for group in ('wrist', 'arm', 'wrist_and_arm'):
            config = replace(self.config, post_velocity_group=group)
            values = extract_episode_features(self.path, config, feature_names=names)
            for name, expected in zip(names, (1, 3, 2, 5)):
                self.assertAlmostEqual(values[name], expected)
        combined = extract_episode_features(self.path,
            replace(self.config, post_velocity_group='wrist_and_arm'),
            feature_names=('pre_opening_joint_speed', 'post_opening_joint_speed'))
        self.assertAlmostEqual(combined['pre_opening_joint_speed'], (3 * 1 + 4 * 3) / 7)
        self.assertAlmostEqual(combined['post_opening_joint_speed'], (3 * 2 + 4 * 5) / 7)

    def test_pre_separate_speed_rejects_short_recording_and_reports_description(self):
        from dataclasses import asdict
        from features.descriptions import describe_feature
        config = replace(self.config, pre_opening_window_seconds=2)
        for name in ('pre_opening_wrist_speed', 'pre_opening_arm_speed'):
            with self.assertRaisesRegex(ValueError, '관찰 구간'):
                extract_episode_features(self.path, config, feature_names=(name,))
            text = describe_feature(name, asdict(config))
            self.assertIn('개방 시작 직전 2초', text)
            self.assertIn('손목' if 'wrist' in name else '팔', text)

    def test_redundant_speed_and_travel_rejected(self):
        for speed in ('post_opening_joint_speed', 'post_opening_wrist_speed'):
            with self.assertRaisesRegex(ValueError, '둘 중 하나'):
                self.extract((speed, 'post_opening_joint_travel'))
        # 서로 다른 부위는 중복되지 않으므로 함께 선택할 수 있습니다.
        self.extract(('post_opening_arm_speed', 'post_opening_joint_travel'))
        config = replace(self.config, post_velocity_group='arm')
        with self.assertRaisesRegex(ValueError, '둘 중 하나'):
            extract_episode_features(self.path, config, feature_names=(
                'post_opening_arm_speed', 'post_opening_joint_travel'))

    def test_unknown_feature(self):
        with self.assertRaisesRegex(ValueError, "지원하지 않는 특징"):
            self.extract(("unknown_feature",))

    def test_pre_finger_mean_positions_are_separate_and_time_weighted(self):
        from features.kinematics import mean_position
        # 불규칙 기록에서 구간 양 끝이 샘플과 어긋나도 선형 함수의 정확한 평균입니다.
        t = np.array([0., .15, .9, 1.4, 2.])
        q = np.column_stack([2 * t - 3, -4 * t + 1])
        np.testing.assert_allclose(mean_position(t, q, .23, 1.71), [-1.06, -2.88])
        names = ('pre_opening_mean_finger_position__hand_index',
                 'pre_opening_mean_finger_position__hand_middle')
        for source in ('action', 'state'):
            self.df[f'{source}.l_hand_index'] = np.where(self.df.timestamp < 1, -.1, self.df[f'{source}.l_hand_index'])
            self.df[f'{source}.l_hand_middle'] = np.where(self.df.timestamp < 1, -.2, self.df[f'{source}.l_hand_middle'])
        self.df.to_csv(self.path, index=False)
        values = self.extract(names)
        self.assertEqual(tuple(values), names)
        # 마지막 0.1초는 닫힌 위치에서 개방 시작 샘플(.5)까지 선형 변화합니다.
        self.assertAlmostEqual(values[names[0]], -.1 + (.5 + .1) * .1)
        self.assertAlmostEqual(values[names[1]], -.2 + (.5 + .2) * .1)
        # 개방 후 관찰 시간이 확보되지 않아도 개방 전 위치만 추출할 수 있습니다.
        extract_episode_features(self.path, replace(self.config, post_opening_window_seconds=100), feature_names=names)
        with self.assertRaisesRegex(ValueError, '관찰 구간'):
            extract_episode_features(self.path, replace(self.config, pre_opening_window_seconds=3), feature_names=names)
        with self.assertRaisesRegex(ValueError, 'finger_joint_suffixes'):
            self.extract(('pre_opening_mean_finger_position__hand_unknown',))

    def test_original_call(self):
        values = extract_episode_features(self.path, self.config)
        self.assertEqual(set(values), {"opening_duration_s", "post_opening_joint_speed"})
        self.assertAlmostEqual(values["opening_duration_s"], .2)
        self.assertAlmostEqual(values["post_opening_joint_speed"], 2)

    def test_finger_speeds_do_not_cancel_and_aggregate_all_configured_fingers(self):
        t = np.array([0., .2, .6, 1., 1.2, 1.4, 1.8, 2.])
        df = pd.DataFrame({'timestamp': t})
        # Both fingers move and return to their initial position before opening.
        first = np.array([0., -.4, 0., .5, 1., 1., 1., 1.])
        second = np.array([0., -.8, 0., .5, 1., 1., 1., 1.])
        for source in ('action', 'state'):
            for suffix, q in zip(self.config.finger_joint_suffixes, (first, second)):
                df[f'{source}.l_{suffix}'] = q
            for suffix in self.config.wrist_joint_suffixes + self.config.arm_joint_suffixes:
                df[f'{source}.l_{suffix}'] = 0
        df.to_csv(self.path, index=False)
        config = replace(self.config, pre_opening_window_seconds=.9)
        names = ('pre_opening_mean_finger_speed__hand_index',
                 'pre_opening_mean_finger_speed__hand_middle',
                 'pre_opening_mean_finger_speed')
        values = extract_episode_features(self.path, config, feature_names=names)
        # [.1, 1.0]: partial first interval + return movement + movement to start.
        self.assertAlmostEqual(values[names[0]], (0.2 + 0.4 + 0.5) / .9)
        self.assertAlmostEqual(values[names[1]], (0.4 + 0.8 + 0.5) / .9)
        self.assertAlmostEqual(values[names[2]], (values[names[0]] + values[names[1]]) / 2)
        # Aggregate stays over all configured fingers, even if only one is also selected.
        fewer = extract_episode_features(self.path, config, feature_names=(names[0], names[2]))
        self.assertAlmostEqual(fewer[names[2]], values[names[2]])

    def test_finger_speed_input_and_windows_are_independent_of_arm_settings(self):
        name = 'pre_opening_mean_finger_speed__hand_index'
        expected = self.extract((name,))[name]
        for group in ('wrist', 'arm', 'wrist_and_arm'):
            config = replace(self.config, post_velocity_group=group, post_opening_window_seconds=100)
            result = extract_episode_features(self.path, config, feature_names=(name,))
            self.assertAlmostEqual(result[name], expected)
        # Explicit opening_source determines which finger recordings are measured.
        self.df['state.l_hand_index'] = 0
        self.df.to_csv(self.path, index=False)
        result = extract_episode_features(self.path, replace(self.config, source='state'),
            feature_names=(name,), opening_source='action')
        self.assertAlmostEqual(result[name], expected)

    def test_finger_speed_invalid_joint_window_and_report_description(self):
        from dataclasses import asdict
        from features.descriptions import describe_feature
        with self.assertRaisesRegex(ValueError, 'finger_joint_suffixes'):
            self.extract(('pre_opening_mean_finger_speed__hand_unknown',))
        for name in ('pre_opening_mean_finger_speed', 'pre_opening_mean_finger_speed__hand_index'):
            with self.assertRaisesRegex(ValueError, '관찰 구간'):
                extract_episode_features(self.path, replace(self.config, pre_opening_window_seconds=4), feature_names=(name,))
            description = describe_feature(name, asdict(self.config))
            self.assertIn('개방 시작 직전', description)
            self.assertIn('시간 가중 평균 절댓값 속력', description)

    def test_lazy_selection_and_missing_state(self):
        self.df = self.df.drop(columns=[c for c in self.df if isinstance(c, str) and c.startswith('state.')])
        self.df.to_csv(self.path, index=False)
        self.assertAlmostEqual(self.extract(('opening_duration_s',))['opening_duration_s'], .2)
        with self.assertRaisesRegex(ValueError, '컬럼'):
            self.extract(('tracking_error_mae',))

    def test_single_source_accepts_matching_feature_prefix(self):
        base = 'pre_opening_arm_speed'
        for source, other in (('state', 'action'), ('action', 'state')):
            with self.subTest(source=source):
                config = replace(self.config, source=source)
                name = f'{source}__{base}'
                actual = extract_episode_features(self.path, config, feature_names=(name,))
                self.assertAlmostEqual(actual[name], 2.0)
                with self.assertRaisesRegex(ValueError, '입력이 다릅니다'):
                    extract_episode_features(self.path, config, feature_names=(f'{other}__{base}',))

    def test_opening_diagnostics_saves_success_and_missing_start(self):
        from features.opening.diagnostics import save_opening_diagnostics

        incomplete_path = self.path.with_name('unopened.csv')
        for suffix in self.config.finger_joint_suffixes:
            self.df[f'state.l_{suffix}'] = 0
        self.df.to_csv(incomplete_path, index=False)
        manifest = pd.DataFrame({'path': [self.path, incomplete_path], 'label': [1, 0]})
        save_opening_diagnostics({'development': manifest}, replace(self.config, source='both'), self.path.parent)
        events = pd.read_csv(self.path.parent / 'opening_events.csv')
        self.assertEqual(events['status'].tolist(), ['completed', 'start_not_found'])
        self.assertEqual(events['opening_source'].tolist(), ['state', 'state'])
        duration = events.at[0, 'opening_duration_s']
        assert isinstance(duration, float)
        self.assertAlmostEqual(duration, .2)
        self.assertTrue(pd.isna(events.loc[1, 'opening_start_s']))
        samples = pd.read_csv(self.path.parent / 'opening_progress_samples.csv')
        self.assertEqual(set(samples['boundary']), {'start', 'complete'})
        self.assertEqual(set(samples['path']), {str(self.path)})
        self.assertTrue((samples['relative_to_boundary_s'].abs() <= .25).all())
        crossings = pd.read_csv(self.path.parent / 'opening_finger_crossings.csv')
        completed = crossings.loc[crossings['status'].eq('completed')]
        np.testing.assert_allclose(completed['onset_s'], 1.0)
        np.testing.assert_allclose(completed['first_complete_s'], 1.2)
        np.testing.assert_allclose(completed['held_complete_s'], 1.2)
        self.assertTrue(crossings.loc[crossings['status'].eq('start_not_found'), 'onset_s'].isna().all())
        wrist = pd.read_csv(self.path.parent / 'opening_wrist_angle_changes.csv')
        self.assertEqual(set(wrist['joint']), set(self.config.wrist_joint_suffixes))
        np.testing.assert_allclose(wrist['during_change'], .4)
        np.testing.assert_allclose(wrist['post_change'], .5)

    def test_post_opening_wrist_angle_change_is_signed_and_interpolated(self):
        self.df['state.l_wr_r'] = -2 * self.df['timestamp']
        self.df.to_csv(self.path, index=False)
        names = ('state__post_opening_wrist_angle_change_025s__wr_r',
                 'state__post_opening_wrist_angle_change_025s__wr_y')
        config = replace(self.config, source='both', post_opening_window_seconds=.5)
        result = extract_episode_features(self.path, config, feature_names=names)
        np.testing.assert_allclose(list(result.values()), [-.5, .5])
        configured = tuple(name.replace('_025s__', '__') for name in names)
        config = replace(config, post_opening_wrist_angle_change_window_seconds=.15)
        result = extract_episode_features(self.path, config, feature_names=(*configured, *names))
        np.testing.assert_allclose(list(result.values()), [-.3, .3, -.5, .5])
        with self.assertRaisesRegex(ValueError, 'post_opening_wrist_angle_change_window_seconds'):
            replace(config, post_opening_wrist_angle_change_window_seconds=0)

    def test_pre_opening_tracking_error_uses_arm_and_excludes_opening_start(self):
        t = self.df['timestamp']
        for suffix in self.config.arm_joint_suffixes:
            self.df[f'action.l_{suffix}'] = self.df[f'state.l_{suffix}'] + np.where(
                (t >= .5) & (t < 1), np.where(t == .5, -.7, .2), 1.5
            )
        self.df.to_csv(self.path, index=False)
        config = replace(self.config, post_velocity_group='arm', source='state')
        names = ('pre_opening_tracking_error_mae', 'pre_opening_tracking_error_max_abs', 'tracking_error_mae')
        result = extract_episode_features(self.path, config, feature_names=names)
        np.testing.assert_allclose(list(result.values()), [.3, .7, 1.5])

    def test_both_sources_use_state_opening_and_keep_tracking_error_once(self):
        t = self.df['timestamp']
        for suffix in self.config.finger_joint_suffixes:
            self.df[f'action.l_{suffix}'] = 0.0
        for suffix in self.config.arm_joint_suffixes:
            self.df[f'action.l_{suffix}'] = 4 * t
        self.df.to_csv(self.path, index=False)
        config = replace(self.config, source='both', post_velocity_group='arm')
        names = ('opening_duration_s', 'pre_opening_arm_speed', 'tracking_error_mae')
        actual = extract_episode_features(self.path, config, feature_names=names)
        self.assertEqual(tuple(actual), ('opening_duration_s', 'state__pre_opening_arm_speed',
                                         'action__pre_opening_arm_speed', 'tracking_error_mae'))
        np.testing.assert_allclose(list(actual.values()), [.2, 2, 4, 2.2])
        self.assertEqual(extract_episode_features(self.path, config, feature_names=tuple(actual)), actual)
        mixed = ('action__pre_opening_arm_speed', 'post_opening_arm_speed', 'tracking_error_mae')
        selected = extract_episode_features(self.path, config, feature_names=mixed)
        self.assertEqual(tuple(selected), ('action__pre_opening_arm_speed', 'state__post_opening_arm_speed',
                                           'action__post_opening_arm_speed', 'tracking_error_mae'))
        np.testing.assert_allclose(list(selected.values()), [4, 2, 4, 2.2])
        with self.assertRaisesRegex(ValueError, '중복'):
            extract_episode_features(self.path, config,
                                     feature_names=('pre_opening_arm_speed', 'state__pre_opening_arm_speed'))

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



class ReleaseFeaturesTest(OpeningFixture):
    def test_release_features_have_known_values_and_independent_groups(self):
        t = self.df.timestamp.to_numpy()
        for source in ('action', 'state'):
            for i, suffix in enumerate(self.config.wrist_joint_suffixes):
                self.df[f'{source}.l_{suffix}'] = (i + 1) * t
            for suffix in self.config.arm_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = 4 * t
        self.df.to_csv(self.path, index=False)
        config = replace(self.config, post_velocity_group='arm', post_opening_peak_window_seconds=.2)
        names = ('opening_wrist_speed', 'opening_arm_speed',
                 'post_opening_peak_wrist_speed', 'post_opening_peak_arm_speed',
                 'opening_start_wrist_position__wr_y', 'opening_complete_wrist_position__wr_p',
                 'opening_complete_finger_progress__hand_index')
        values = extract_episode_features(self.path, config, feature_names=names)
        self.assertEqual(tuple(values), names)
        for name, expected in zip(names, [2, 4, 3, 4, 1, 2.4, 1]):
            self.assertAlmostEqual(values[name], expected)

    def test_peak_window_is_required_and_validated(self):
        with self.assertRaisesRegex(ValueError, 'post_opening_peak_window_seconds'):
            self.extract(('post_opening_peak_wrist_speed',))
        for seconds in (0, -1, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                replace(self.config, post_opening_peak_window_seconds=seconds)
        with self.assertRaisesRegex(ValueError, '관찰 구간 전체'):
            extract_episode_features(self.path, replace(self.config, post_opening_peak_window_seconds=2),
                                     feature_names=('post_opening_peak_arm_speed',))

    def test_peak_short_window_excludes_later_spike(self):
        t = self.df.timestamp.to_numpy()
        for source in ('action', 'state'):
            for suffix in self.config.wrist_joint_suffixes:
                self.df[f'{source}.l_{suffix}'] = 2*t + np.maximum(t-1.5, 0)*20
        self.df.to_csv(self.path, index=False)
        values = extract_episode_features(self.path, replace(self.config, post_opening_peak_window_seconds=.2),
                                         feature_names=('post_opening_peak_wrist_speed', 'post_opening_max_joint_speed'))
        self.assertAlmostEqual(values['post_opening_peak_wrist_speed'], 2)
        self.assertAlmostEqual(values['post_opening_max_joint_speed'], 22)

    def test_progress_is_per_finger_and_not_clipped(self):
        for source in ('action', 'state'):
            self.df.loc[self.df.timestamp >= 1.2, f'{source}.l_hand_index'] = 1.2
            self.df.loc[self.df.timestamp >= 1.2, f'{source}.l_hand_middle'] = .95
        self.df.to_csv(self.path, index=False)
        values = self.extract(('opening_complete_finger_progress__hand_index',
                               'opening_complete_finger_progress__hand_middle'))
        self.assertAlmostEqual(values['opening_complete_finger_progress__hand_index'], 1.2)
        self.assertAlmostEqual(values['opening_complete_finger_progress__hand_middle'], .95)
        for name in ('opening_start_wrist_position__bad', 'opening_complete_finger_progress__bad'):
            with self.assertRaisesRegex(ValueError, '설정된'):
                self.extract((name,))


if __name__ == '__main__':
    unittest.main()

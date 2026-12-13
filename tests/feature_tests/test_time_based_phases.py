"""실제 시간 기반 보정·개방·단계 추정의 회귀 검증."""
from pathlib import Path
from dataclasses import replace
import tempfile
from dataclasses import asdict
import unittest
from typing import Any

import numpy as np
import pandas as pd

from features.config import FeatureConfig
from features.opening.events import detect_opening, resolve_opening_config
from features.motion.phases import smooth_seconds, estimate_time_phases
from features.extractor import extract_episode_features
from features.opening.diagnostics import save_opening_diagnostics


class TimeBasedPhaseTest(unittest.TestCase):
    def config(self, **overrides: Any) -> FeatureConfig:
        values: dict[str, Any] = dict(source='state', position_unit='rad', finger_joint_suffixes=('hand_index',),
                      closed_at_upper={'hand_index': True},
                      closed_positions={'hand_index': 1.}, open_positions={'hand_index': 0.})
        values.update(overrides)
        return FeatureConfig(**values)

    def test_time_average_preserves_linear_signal_at_both_rates(self):
        for hz in (9.3, 30):
            times = np.arange(0., 6., 1/hz)
            values = 2*times+1
            actual = smooth_seconds(values, times, .2)
            left, right = np.maximum(times[0], times-.1), np.minimum(times[-1], times+.1)
            np.testing.assert_allclose(actual, left+right+1, atol=1e-10)
            np.testing.assert_allclose(smooth_seconds(np.ones(len(times)), times, .2), 1)

    def test_phase_boundaries_agree_in_seconds_without_resampling(self):
        boundaries = []
        for hz in (9.3, 30):
            t = np.arange(0., 6., 1/hz)
            closure = np.interp(t,[0,1,2,4,5,6],[0,0,1,1,0,0])
            z = np.interp(t,[0,1.5,3,3.5,4,6],[0,0,.2,.2,.15,.15])
            palm = np.column_stack([np.zeros(len(t)), .02*t, z])
            labels = estimate_time_phases(palm,closure,t,4,5,smoothing_seconds=.2,
                                         grasp_hold_seconds=.2,transition_hold_seconds=.1)
            self.assertEqual(len(labels),len(t))
            self.assertGreaterEqual(np.count_nonzero(labels=='lift'),3)
            boundaries.append([t[np.flatnonzero(labels==name)[0]] for name in ('grasp','lift','carry_right','place','retreat')])
        np.testing.assert_allclose(boundaries[0],boundaries[1],atol=.22)

    def test_episode_reference_uses_observed_tail_and_explicit_direction(self):
        t = np.arange(0.,6.,.1)
        q = np.where(t<2,0.,np.where(t<4,1.,.2))[:,None]
        c = self.config(opening_reference_mode='episode_tail',opening_reference_tail_seconds=.5,
                        opening_reference_closed_quantile=.9)
        resolved = resolve_opening_config(c,q,t)
        self.assertEqual(resolved.closed_positions,{'hand_index':1.})
        self.assertEqual(resolved.open_positions,{'hand_index':.2})
        self.assertEqual(c.open_positions,{'hand_index':0.})
        with self.assertRaisesRegex(ValueError,'관측 범위'):
            resolve_opening_config(c,np.zeros_like(q),t)
        with self.assertRaisesRegex(ValueError,'timestamp'):
            resolve_opening_config(c,q)

    def test_episode_reference_uses_explicit_manual_fallback_for_unobserved_thumb(self):
        t = np.arange(0.,6.,.1)
        index = np.where(t < 2, 0., np.where(t < 4, 1., .2))
        thumb = np.full_like(t, -.002)
        q = np.column_stack([index, thumb])
        c = self.config(
            finger_joint_suffixes=('hand_index','hand_thumb_p'),
            closed_at_upper={'hand_index':True,'hand_thumb_p':False},
            closed_positions={'hand_index':1.,'hand_thumb_p':-.0043667},
            open_positions={'hand_index':0.,'hand_thumb_p':.0001667},
            opening_reference_mode='episode_tail', opening_reference_tail_seconds=.5,
            opening_reference_closed_quantile=.9,
            opening_reference_fallback_suffixes=('hand_thumb_p',),
        )
        resolved = resolve_opening_config(c,q,t)
        self.assertEqual(resolved.closed_positions['hand_thumb_p'],-.0043667)
        self.assertEqual(resolved.open_positions['hand_thumb_p'],.0001667)
        self.assertEqual(resolved.closed_positions['hand_index'],1.)

    def test_last_event_requires_another_observed_closure(self):
        t = np.arange(0.,8.,.1)
        q = np.where((t<1)|((t>=3)&(t<4)),1.,0.)[:,None]
        first = detect_opening(t,q,self.config())
        last = detect_opening(t,q,self.config(opening_event_selection='last'))
        assert first.start_time is not None
        assert last.start_time is not None and last.complete_time is not None
        self.assertAlmostEqual(first.start_time,1.)
        self.assertAlmostEqual(last.start_time,4.)
        self.assertAlmostEqual(last.complete_time,4.)

    def test_new_modes_require_explicit_settings(self):
        for values in ({'phase_segmentation_mode':'time_based'},
                       {'opening_reference_mode':'episode_tail'},
                       {'opening_event_selection':'unknown'}):
            with self.subTest(values=values),self.assertRaises(ValueError):
                self.config(**values)

    def test_reports_distinguish_time_based_feature_definitions(self):
        from features.descriptions import describe_feature
        c = self.config(phase_segmentation_mode='time_based',phase_smoothing_seconds=.2,
                        phase_grasp_hold_seconds=.2,phase_transition_hold_seconds=.1)
        self.assertIn('개방 완료',describe_feature('post_release_palm_angular_speed_max',asdict(c)))
        self.assertIn('들기·수평 이송',describe_feature('transport_palm_y_velocity_mean',asdict(c)))
        self.assertIn('carry_right',describe_feature('transport_palm_y_velocity_mean',asdict(self.config())))

    def test_both_uses_state_reference_and_records_resolved_endpoints(self):
        t = np.arange(0.,8.,.1)
        state = np.interp(t,[0,1,2,4,5,7],[0,0,1,1,.2,.2])
        data={'timestamp':t,'state.l_hand_index':state,'action.l_hand_index':2*state}
        for source in ('state','action'):
            for suffix in ('wr_y','wr_p','wr_r','sh_p','sh_r','sh_y','el_p'):
                data[f'{source}.l_{suffix}'] = t
        c=self.config(source='both',opening_reference_mode='episode_tail',
                      opening_reference_tail_seconds=.5,opening_reference_closed_quantile=.9)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'episode.csv';pd.DataFrame(data).to_csv(path,index=False)
            values=extract_episode_features(path,c,feature_names=('pre_opening_mean_finger_position__hand_index',))
            self.assertAlmostEqual(values['action__pre_opening_mean_finger_position__hand_index'],
                                   2*values['state__pre_opening_mean_finger_position__hand_index'])
            save_opening_diagnostics({'development':pd.DataFrame({'path':[str(path)],'label':[1]})},c,Path(directory))
            refs=pd.read_csv(Path(directory)/'opening_reference_positions.csv')
            self.assertEqual(refs.opening_source.tolist(),['state'])
            self.assertAlmostEqual(refs.closed_position.iloc[0],1.)
            self.assertAlmostEqual(refs.open_position.iloc[0],.2)

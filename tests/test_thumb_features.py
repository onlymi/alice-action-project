import sys
from pathlib import Path
import unittest
from dataclasses import replace
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from features.config import FeatureConfig
from features.episode import Episode
from features.motion.thumb import thumb_features,THUMB_FEATURES

OPENING_THUMB_FEATURES = THUMB_FEATURES - {'post_opening_thumb_max_reversal'}

class ThumbFeaturesTest(unittest.TestCase):
    def setUp(self):
        self.c=FeatureConfig(finger_joint_suffixes=('hand_index','hand_middle','hand_thumb_p'),
            closed_positions={'hand_index':0,'hand_middle':0,'hand_thumb_p':1},
            open_positions={'hand_index':1,'hand_middle':1,'hand_thumb_p':0})
        self.t=np.arange(18)/10
    def episode(self,index,middle,thumb):
        return Episode(Path('synthetic.csv'),self.t,np.column_stack([index,middle,1-np.array(thumb)]),self.c.finger_columns)
    def test_first_crossing_reversal_and_signed_completion_delay(self):
        index=np.where(self.t<1,0,np.where(self.t<1.3,.5,1))
        middle=np.where(self.t<1,0,np.where(self.t<1.4,.5,1))
        thumb=[0]*10+[.2,1,1,.6,.7,1,1,1]
        result=thumb_features(self.episode(index,middle,thumb),self.c,1.,1.5,OPENING_THUMB_FEATURES)
        self.assertAlmostEqual(result['thumb_initial_opening_duration_s'],.1)
        self.assertAlmostEqual(result['thumb_opening_max_reversal'],.4)
        self.assertAlmostEqual(result['thumb_completion_delay_s'],1.1-(1.3+1.4)/2)
    def test_late_thumb_and_same_sample_initial_crossing(self):
        index=np.where(self.t<1,0,np.where(self.t<1.1,.5,1))
        thumb=np.where(self.t<1.4,0,1)
        result=thumb_features(self.episode(index,index,thumb),self.c,1.,1.4,OPENING_THUMB_FEATURES)
        self.assertAlmostEqual(result['thumb_initial_opening_duration_s'],0)
        self.assertAlmostEqual(result['thumb_opening_max_reversal'],0)
        self.assertAlmostEqual(result['thumb_completion_delay_s'],.3)
    def test_reversal_is_max_drawdown_not_sum_and_not_clipped(self):
        r=[0]*10+[.2,1.2,.9,1.2,.9,1.2,1.2,1.2]
        episode=self.episode(np.array(r),np.array(r),r)
        actual=thumb_features(episode,self.c,1.,1.5,('thumb_opening_max_reversal',))
        self.assertAlmostEqual(actual['thumb_opening_max_reversal'],.3)
    def test_missing_thumb_or_comparator_rejected(self):
        c=replace(self.c,finger_joint_suffixes=('hand_index',))
        with self.assertRaisesRegex(ValueError,'hand_thumb_p'):
            thumb_features(None,c,1.,1.5,THUMB_FEATURES)
        c=replace(self.c,finger_joint_suffixes=('hand_thumb_p',))
        ep=Episode(Path('x'),self.t,np.zeros((len(self.t),1)),c.finger_columns)
        with self.assertRaisesRegex(ValueError,'다른'):
            thumb_features(ep,c,1.,1.5,('thumb_completion_delay_s',))

    def test_post_opening_reversal_uses_only_post_window_and_interpolates_end(self):
        name = 'post_opening_thumb_max_reversal'
        progress = [0] * 10 + [.2, 1.2, .8, .9, 1.1, .7, .6, .5]
        episode = self.episode(progress, progress, progress)
        config = replace(self.c, post_opening_window_seconds=.15)
        values = thumb_features(episode, config, 1., 1.3, ('thumb_opening_max_reversal', name))
        self.assertAlmostEqual(values['thumb_opening_max_reversal'], .4)
        self.assertAlmostEqual(values[name], .2)
        self.assertEqual(thumb_features(episode, config, 1., 1.2, (name,))[name], 0.)
        with self.assertRaisesRegex(ValueError, '관찰 구간'):
            thumb_features(episode, self.c, 1., 1.3, (name,))

if __name__=='__main__':unittest.main()

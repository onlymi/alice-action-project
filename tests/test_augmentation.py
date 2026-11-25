import sys
from pathlib import Path
import unittest
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from augmentation.config import AugmentationConfig
from augmentation.transforms import augment_frame,smooth_noise
from features.config import FeatureConfig

class AugmentationTest(unittest.TestCase):
    def test_smooth_noise_is_bounded_and_reproducible(self):
        c=AugmentationConfig();t=np.linspace(0,2,2001)
        a=smooth_noise(t,7,c,np.random.default_rng(42))
        np.testing.assert_array_equal(a,smooth_noise(t,7,c,np.random.default_rng(42)))
        self.assertLessEqual(np.abs(a).max(),c.amplitude_rad)
        self.assertLessEqual(np.max(np.abs(np.diff(a,axis=0))/.001),np.pi*c.amplitude_rad/c.knot_spacing_seconds+1e-6)
        self.assertFalse(np.allclose(a,smooth_noise(t,7,c,np.random.default_rng(43))))

    def test_fingers_timestamps_and_tracking_error_are_preserved(self):
        c=FeatureConfig(position_unit='rad');t=np.arange(21)/10
        frame=pd.DataFrame({'timestamp':t})
        for source in ('action','state'):
            for suffix in c.finger_joint_suffixes+c.wrist_joint_suffixes+c.arm_joint_suffixes:
                frame[f'{source}.l_{suffix}']=t+(1 if source=='action' else 0)
        before=frame.copy(deep=True)
        aug=augment_frame(frame,c,AugmentationConfig(),np.random.default_rng(42))
        pd.testing.assert_frame_equal(before,frame)
        np.testing.assert_array_equal(frame.timestamp,aug.timestamp)
        for suffix in c.finger_joint_suffixes:
            for source in ('action','state'):
                col=f'{source}.l_{suffix}';np.testing.assert_array_equal(frame[col],aug[col])
        for suffix in c.wrist_joint_suffixes+c.arm_joint_suffixes:
            a,b=f'action.l_{suffix}',f'state.l_{suffix}'
            np.testing.assert_allclose(aug[a]-aug[b],frame[a]-frame[b],atol=1e-15)
            self.assertGreater(np.max(np.abs(aug[b]-frame[b])),0)

    def test_bad_parameters_rejected(self):
        for params in ({'amplitude_rad':0},{'knot_spacing_seconds':float('nan')},
                       {'copies_per_original':0},{'seed':-1},{'enabled':'true'}):
            with self.subTest(params=params),self.assertRaises(ValueError):AugmentationConfig(**params)

if __name__=='__main__':unittest.main()

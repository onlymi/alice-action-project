import sys
from pathlib import Path
import unittest
import io
import json
import tempfile
from contextlib import redirect_stdout
from unittest.mock import patch
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from augmentation.config import AugmentationConfig
from augmentation.transforms import augment_frame,smooth_noise
from features.config import FeatureConfig

class AugmentationTest(unittest.TestCase):
    def test_training_saves_exact_series_used_for_feature_extraction(self):
        from augmentation.training import augment_train
        config = FeatureConfig(position_unit='rad')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            frame = pd.DataFrame({'timestamp': np.arange(21)/10})
            for source in ('action', 'state'):
                for suffix in config.finger_joint_suffixes + config.wrist_joint_suffixes + config.arm_joint_suffixes:
                    frame[f'{source}.l_{suffix}'] = frame.timestamp
            paths = []
            for label in (0, 1):
                folder = root / str(label); folder.mkdir()
                path = folder / 'episode_000001.csv'
                frame.to_csv(path, index=False); paths.append(str(path))
            manifest = pd.DataFrame({'path': paths, 'label': [0, 1]})
            output = root / 'fold_1'; output.mkdir()
            read_paths = []
            def extract(path, cfg, feature_names):
                self.assertTrue(path.is_file())
                read_paths.append(path)
                return {'speed': float(pd.read_csv(path)['state.l_wr_y'].iloc[0])}
            with patch('augmentation.training.extract_episode_features', side_effect=extract):
                X, y = augment_train(manifest, np.zeros((2, 1)), np.array([0, 1]), config,
                                     ('speed',), AugmentationConfig(copies_per_original=2), 1, output)
            audit = pd.read_csv(output / 'augmented_train_features.csv')
            self.assertEqual(len(audit), 4)
            self.assertEqual(len(set(read_paths)), 4)
            self.assertEqual(X.shape, (6, 1))
            np.testing.assert_array_equal(y, [0, 1, 0, 0, 1, 1])
            for row in audit.itertuples():
                saved = output / row.augmented_path
                self.assertIn(saved, read_paths)
                self.assertAlmostEqual(pd.read_csv(saved)['state.l_wr_y'].iloc[0], row.speed)
            for path in paths:
                pd.testing.assert_frame_equal(pd.read_csv(path), frame)
            temporary_output = root / 'no_saved_series'; temporary_output.mkdir()
            read_paths.clear()
            with patch('augmentation.training.extract_episode_features', side_effect=extract):
                X_temporary, y_temporary = augment_train(
                    manifest, np.zeros((2, 1)), np.array([0, 1]), config, ('speed',),
                    AugmentationConfig(copies_per_original=2, save_timeseries=False),
                    1, temporary_output)
            np.testing.assert_array_equal(X_temporary, X)
            np.testing.assert_array_equal(y_temporary, y)
            self.assertFalse((temporary_output / 'augmented_timeseries').exists())
            self.assertTrue(all(not path.exists() for path in read_paths))
            temporary_audit = pd.read_csv(temporary_output / 'augmented_train_features.csv')
            self.assertTrue(temporary_audit.augmented_path.isna().all())

    def test_settings_output_includes_augmentation_values_and_scope(self):
        from training import runner
        for enabled in (False, True):
            config = AugmentationConfig(enabled=enabled, amplitude_rad=.003,
                                        knot_spacing_seconds=.7, copies_per_original=2, seed=123)
            output = io.StringIO()
            with patch('augmentation.config.read_augmentation', return_value=config), redirect_stdout(output):
                runner.print_experiment_settings()
            text = output.getvalue()
            recorded = json.JSONDecoder().raw_decode(text.split('증강 설정:\n')[1])[0]
            self.assertEqual(recorded['enabled'], enabled)
            self.assertEqual(recorded['amplitude_rad'], .003)
            self.assertEqual(recorded['knot_spacing_seconds'], .7)
            self.assertEqual(recorded['copies_per_original'], 2)
            self.assertEqual(recorded['seed'], 123)
            self.assertIn('각 Fold Train만' if enabled else '원본만 학습', text)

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
                       {'copies_per_original':0},{'seed':-1},{'enabled':'true'},
                       {'save_timeseries': 'false'}, {'include_fingers': 'true'}):
            with self.subTest(params=params),self.assertRaises(ValueError):AugmentationConfig(**params)

    def test_finger_option_changes_only_configured_hand_and_preserves_channel_difference(self):
        c=FeatureConfig(position_unit='rad', hand='right')
        frame=pd.DataFrame({'timestamp':np.arange(21)/10})
        suffixes=c.finger_joint_suffixes+c.wrist_joint_suffixes+c.arm_joint_suffixes
        for source in ('action','state'):
            for side in ('l','r'):
                for suffix in suffixes:
                    frame[f'{source}.{side}_{suffix}']=frame.timestamp+(1 if source=='action' else 0)
        aug=augment_frame(frame,c,AugmentationConfig(include_fingers=True),np.random.default_rng(42))
        for suffix in suffixes:
            a,b=f'action.r_{suffix}',f'state.r_{suffix}'
            self.assertFalse(np.array_equal(frame[b],aug[b]))
            np.testing.assert_allclose(aug[a]-aug[b],frame[a]-frame[b],atol=1e-15)
            for source in ('action','state'):
                column=f'{source}.l_{suffix}'
                np.testing.assert_array_equal(frame[column],aug[column])
        np.testing.assert_array_equal(frame.timestamp,aug.timestamp)

if __name__=='__main__':unittest.main()

from pathlib import Path
import unittest
from typing import Any, Literal
import io
import json
import tempfile
from contextlib import redirect_stdout
from unittest.mock import patch
import numpy as np
import pandas as pd
from augmentation.config import AugmentationConfig
from augmentation.transforms import augment_frame,smooth_noise,jitter_noise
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
            for relative_path, expected in audit[["augmented_path", "speed"]].itertuples(index=False, name=None):
                assert isinstance(relative_path, str)
                assert isinstance(expected, float)
                saved = output / relative_path
                self.assertIn(saved, read_paths)
                self.assertAlmostEqual(pd.read_csv(saved)['state.l_wr_y'].iloc[0], expected)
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

    def test_augmented_copy_keeps_the_hand_selected_from_original_state(self):
        from augmentation.training import augment_train
        from working_hand import FINGERS

        config = FeatureConfig(hand="auto", source="state", position_unit="rad")
        original = pd.DataFrame({
            **{f"state.l_{finger}": [0.0, 1.0] for finger in FINGERS},
            **{f"state.r_{finger}": [0.0, 2.0] for finger in FINGERS},
        })

        def transform(frame, selected, augmentation, rng):
            self.assertEqual(selected.hand, "right")
            self.assertEqual(selected.source, "state")
            # 증강 후 다시 판정한다면 왼손이 선택될 입력을 만듭니다.
            changed = frame.copy()
            for finger in FINGERS:
                changed[f"state.l_{finger}"] *= 3
            return changed

        def extract(path, selected, feature_names):
            self.assertEqual(selected.hand, "right")
            self.assertEqual(tuple(feature_names), ("speed",))
            return {"speed": 1.0}

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "episode.csv"
            original.to_csv(path, index=False)
            manifest = pd.DataFrame({"path": [str(path)], "label": [0]})
            with (
                patch("augmentation.training.augment_frame", side_effect=transform),
                patch("augmentation.training.extract_episode_features", side_effect=extract),
            ):
                X, _ = augment_train(manifest, np.zeros((1, 1)), np.array([0]), config,
                                     ("speed",), AugmentationConfig(copies_per_original=1), 1, root)
            np.testing.assert_array_equal(X[:, 0], [0.0, 1.0])
            pd.testing.assert_frame_equal(pd.read_csv(path), original)

    def test_settings_output_includes_augmentation_values_and_scope(self):
        from training import runner
        settings: tuple[tuple[bool, Literal["smooth", "jittering"]], ...] = (
            (False, "smooth"), (True, "smooth"), (True, "jittering"),
        )
        for enabled, method in settings:
            config = AugmentationConfig(enabled=enabled, method=method, amplitude_rad=.003,
                                        knot_spacing_seconds=.7, copies_per_original=2, seed=123)
            output = io.StringIO()
            with patch('augmentation.config.read_augmentation', return_value=config), redirect_stdout(output):
                runner.print_experiment_settings()
            text = output.getvalue()
            recorded = json.JSONDecoder().raw_decode(text.split('증강 설정:\n')[1])[0]
            self.assertEqual(recorded['enabled'], enabled)
            self.assertEqual(recorded['method'], method)
            if enabled and method == 'jittering':
                self.assertIn('프레임별 독립 균등 잡음', text)
                self.assertIn('knot_spacing_seconds 미사용', text)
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

    def test_jitter_is_bounded_independent_and_ignores_spacing(self):
        from dataclasses import replace
        config = AugmentationConfig(method='jittering', amplitude_rad=.001)
        times = np.arange(10000) / 30
        noise = jitter_noise(times, 3, config, np.random.default_rng(42))
        np.testing.assert_array_equal(noise, jitter_noise(times, 3, config, np.random.default_rng(42)))
        np.testing.assert_array_equal(noise, jitter_noise(times, 3, replace(config, knot_spacing_seconds=10), np.random.default_rng(42)))
        self.assertLessEqual(np.abs(noise).max(), .001)
        self.assertLess(abs(float(noise.mean())), .00002)
        self.assertLess(abs(np.corrcoef(noise[:-1, 0], noise[1:, 0])[0, 1]), .05)
        self.assertLess(abs(np.corrcoef(noise[:, 0], noise[:, 1])[0, 1]), .05)
        self.assertFalse(np.array_equal(noise, jitter_noise(times, 3, config, np.random.default_rng(43))))
        for invalid in ([0], [0, 0], [0, float('nan')]):
            with self.assertRaises(ValueError):
                jitter_noise(invalid, 3, config, np.random.default_rng(42))

    def test_jitter_dispatch_preserves_original_and_tracking_difference(self):
        feature = FeatureConfig(position_unit='rad')
        times = np.arange(101) / 30
        frame = pd.DataFrame({'timestamp': times})
        suffixes = feature.wrist_joint_suffixes + feature.arm_joint_suffixes + feature.finger_joint_suffixes
        for source in ('action', 'state'):
            for side in ('l', 'r'):
                for joint in suffixes:
                    frame[f'{source}.{side}_{joint}'] = times + (1 if source == 'action' else 0)
        original = frame.copy(deep=True)
        config = AugmentationConfig(method='jittering', amplitude_rad=.001, include_fingers=True)
        with patch('augmentation.transforms.smooth_noise', side_effect=AssertionError('wrong method')):
            result = augment_frame(frame, feature, config, np.random.default_rng(42))
        pd.testing.assert_frame_equal(frame, original)
        np.testing.assert_array_equal(result.timestamp, times)
        for joint in suffixes:
            delta = result[f'state.l_{joint}']-frame[f'state.l_{joint}']
            self.assertGreater(np.abs(delta).max(), 0)
            self.assertLessEqual(np.abs(delta).max(), .001+1e-12)
            np.testing.assert_allclose(result[f'action.l_{joint}']-result[f'state.l_{joint}'], 1, atol=1e-14)
            np.testing.assert_array_equal(result[f'state.r_{joint}'], frame[f'state.r_{joint}'])

    def test_bad_parameters_rejected(self):
        invalid: tuple[dict[str, Any], ...] = ({'amplitude_rad':0},{'knot_spacing_seconds':float('nan')},
                       {'copies_per_original':0},{'seed':-1},{'enabled':'true'},
                       {'save_timeseries': 'false'}, {'include_fingers': 'true'}, {'method': 'unknown'}, {'method': None})
        for params in invalid:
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

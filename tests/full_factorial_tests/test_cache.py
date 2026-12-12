import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from augmentation.config import AugmentationConfig
from augmentation.randomness import copy_rng, episode_key
from augmentation.transforms import augment_frame
from features.config import FeatureConfig
from training.full_factorial.cache import cached_augment_train


class CacheTest(unittest.TestCase):
    def test_time_warp_reuses_prefix_with_original_insertion_plans(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            feature_config = FeatureConfig(position_unit="rad")
            frame = pd.DataFrame({"timestamp": np.arange(20) / 10})
            for source in ("action", "state"):
                for suffix in (feature_config.wrist_joint_suffixes + feature_config.arm_joint_suffixes
                               + feature_config.finger_joint_suffixes):
                    frame[f"{source}.l_{suffix}"] = np.sin(frame.timestamp)
            source = root / "episode.csv"
            frame.to_csv(source, index=False)
            output = root / "output"
            output.mkdir()
            identity = episode_key(source)
            config = AugmentationConfig(enabled=True, method="local_time_warp", copies_per_original=1)
            kwargs = dict(
                manifest=pd.DataFrame({"path": [str(source)], "label": [1]}),
                X=np.array([[frame.timestamp.sum()]]), y=np.array([1]),
                feature_config=feature_config, feature_names=("synthetic",), output_dir=output,
                cache_root=root / "cache", code_fingerprint="v1", allowed_ids={identity}, held_out_ids=set(),
            )
            def extract(path, feature_config, feature_names):
                return {"synthetic": float(pd.read_csv(path).timestamp.sum())}

            with (
                patch("training.full_factorial.cache.resolve_episode_hand", return_value=feature_config),
                patch("training.full_factorial.cache.extract_episode_features", side_effect=extract),
            ):
                cached_augment_train(config=config, **kwargs)
                cached, _ = cached_augment_train(config=replace(config, copies_per_original=3), **kwargs)
            plans = set()
            expected = []
            for copy in range(1, 4):
                rng, _ = copy_rng(config.seed, identity, copy)
                augmented = augment_frame(frame, feature_config, config, rng, plans)
                expected.append(float(augmented.timestamp.sum()))
            np.testing.assert_allclose(cached[1:, 0], expected)
            metadata = next((root / "cache").rglob("metadata.json"))
            metadata.write_text(metadata.read_text() + " ")
            with (
                patch("training.full_factorial.cache.resolve_episode_hand", return_value=feature_config),
                self.assertRaisesRegex(ValueError, "메타데이터가 변경"),
            ):
                cached_augment_train(config=replace(config, copies_per_original=3), **kwargs)

    def test_reuse_scope_and_integrity(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "episode.csv"
            pd.DataFrame({"value": [0.0, 1.0]}).to_csv(source, index=False)
            manifest = pd.DataFrame({"path": [str(source)], "label": [1]})
            output = root / "output"
            output.mkdir()
            config = AugmentationConfig(enabled=True, method="jittering", copies_per_original=1)
            identity = episode_key(source)

            def transform(frame, feature_config, augmentation, rng):
                result = frame.copy()
                result["value"] += rng.uniform(1, 2)
                return result

            def extract(path, feature_config, feature_names):
                return {"synthetic": float(pd.read_csv(path)["value"].iloc[0])}

            kwargs = dict(
                manifest=manifest, X=np.array([[0.0]]), y=np.array([1]),
                feature_config=FeatureConfig(), feature_names=("synthetic",),
                output_dir=output, cache_root=root / "cache", code_fingerprint="v1",
                allowed_ids={identity}, held_out_ids=set(),
            )
            with (
                patch("training.full_factorial.cache.augment_frame", side_effect=transform) as make,
                patch("training.full_factorial.cache.extract_episode_features", side_effect=extract) as extract_mock,
            ):
                first, _ = cached_augment_train(config=config, **kwargs)
                second, _ = cached_augment_train(config=replace(config, copies_per_original=3), **kwargs)
                self.assertEqual(make.call_count, 3)
                self.assertEqual(extract_mock.call_count, 3)
                np.testing.assert_array_equal(first, second[:2])
                with self.assertRaisesRegex(ValueError, "학습 범위"):
                    cached_augment_train(config=config, **{**kwargs, "held_out_ids": {identity}})
                self.assertEqual(make.call_count, 3)
                feature_file = next((root / "cache").rglob("features_*.json"))
                saved = json.loads(feature_file.read_text())
                saved["values"]["synthetic"] += 1
                feature_file.write_text(json.dumps(saved))
                with self.assertRaisesRegex(ValueError, "캐시가 변경"):
                    cached_augment_train(config=replace(config, copies_per_original=3), **kwargs)


if __name__ == "__main__":
    unittest.main()

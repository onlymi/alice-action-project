from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Literal

import numpy as np

from .config import FeatureConfig
from .episode import load_episode
from .events import detect_opening
from .extended import absolute_acceleration, extended_features
from .release import is_release_feature, release_features
from .spatial import is_spatial_feature, spatial_features
from .thumb import THUMB_FEATURES, thumb_features
from .kinematics import (
    aggregate_joint_velocity,
    mean_absolute_velocity,
    mean_position,
)


def extract_episode_features(
    path: Path,
    config: FeatureConfig,
    *,
    feature_names: tuple[str, ...] | None = None,
    opening_source: Literal["action", "state"] | None = None,
    velocity_source: Literal["action", "state"] | None = None,
) -> dict[str, float]:
    """
    에피소드 하나에서 선택한 특징을 추출합니다.
    feature_names를 생략하면 기존 두 특징을 반환합니다.

    반환:
        {
            "opening_duration_s": 개방 완료 시각 - 개방 시작 시각,
            "post_opening_joint_speed": 완료 후 평균 관절 속도,
        }

    기존 호출:
        extract_episode_features(path, config)

    특징별 입력 종류를 다르게 사용하는 호출:
        extract_episode_features(
            path,
            config,
            opening_source="action",
            velocity_source="state",
        )

    source를 생략하면 config.source를 사용합니다.

    전제:
        - 기존 FeatureConfig와 load_episode를 사용합니다.
        - 왼손 실험이면 config.hand="left"로 설정합니다.
        - 닫힘·열림 기준값은 선택한 opening_source 기준입니다.
        - action과 state는 동일한 timestamp에 정렬되어 있어야 합니다.
        - 누락된 특징을 통계 특징이나 0으로 대체하지 않습니다.
    """
    names = (
        ("opening_duration_s", "post_opening_joint_speed")
        if feature_names is None else tuple(feature_names)
    )
    config.validate_feature_selection(names)
    path = Path(path)

    opening_config = replace(
        config,
        source=(
            config.source
            if opening_source is None
            else opening_source
        ),
    )
    velocity_config = replace(
        config,
        source=(
            config.source
            if velocity_source is None
            else velocity_source
        ),
    )

    try:
        opening_episode = load_episode(
            path,
            opening_config,
        )

        if opening_config.source == velocity_config.source:
            velocity_episode = opening_episode
        else:
            velocity_episode = load_episode(
                path,
                velocity_config,
            )

        finger_positions = opening_episode.get_positions(
            opening_config.finger_columns
        )

        event = detect_opening(
            opening_episode.timestamps,
            finger_positions,
            opening_config,
        )

        if event.status != "completed":
            raise ValueError(
                "개방을 확정할 수 없습니다. "
                f"검출 상태: {event.status}"
            )

        start_time = event.start_time
        complete_time = event.complete_time

        if start_time is None or complete_time is None:
            raise ValueError("개방 시작·완료 시점이 누락되었습니다.")

        opening_duration = complete_time - start_time

        features = {}
        if "opening_duration_s" in names:
            features["opening_duration_s"] = float(opening_duration)
        if "post_opening_joint_speed" in names:
            joint_speeds = mean_absolute_velocity(
                velocity_episode.timestamps,
                velocity_episode.get_positions(velocity_config.velocity_columns),
                complete_time,
                complete_time + config.post_opening_window_seconds,
            )
            features["post_opening_joint_speed"] = aggregate_joint_velocity(joint_speeds)
        separate_speeds = {
            "post_opening_wrist_speed": ("wrist", "post"),
            "post_opening_arm_speed": ("arm", "post"),
            "pre_opening_wrist_speed": ("wrist", "pre"),
            "pre_opening_arm_speed": ("arm", "pre"),
        }
        for name, (group, timing) in separate_speeds.items():
            if name not in names:
                continue
            group_config = replace(velocity_config, post_velocity_group=group)
            group_episode = load_episode(path, group_config)
            window_start, window_end = (
                (start_time - config.pre_opening_window_seconds, start_time)
                if timing == "pre" else
                (complete_time, complete_time + config.post_opening_window_seconds)
            )
            joint_speeds = mean_absolute_velocity(
                group_episode.timestamps,
                group_episode.get_positions(group_config.velocity_columns),
                window_start,
                window_end,
            )
            features[name] = aggregate_joint_velocity(joint_speeds)
        finger_position_prefix = "pre_opening_mean_finger_position__"
        finger_position_names = tuple(name for name in names if name.startswith(finger_position_prefix))
        if finger_position_names:
            suffixes = opening_config.finger_joint_suffixes
            for name in finger_position_names:
                if name.removeprefix(finger_position_prefix) not in suffixes:
                    raise ValueError(f"{name}: 설정된 finger_joint_suffixes에 없는 손가락 관절입니다.")
            averages = mean_position(
                opening_episode.timestamps, finger_positions,
                start_time - config.pre_opening_window_seconds, start_time,
            )
            for name in finger_position_names:
                features[name] = float(averages[suffixes.index(name.removeprefix(finger_position_prefix))])
        finger_speed_name = "pre_opening_mean_finger_speed"
        finger_speed_prefix = finger_speed_name + "__"
        finger_speed_names = tuple(name for name in names if name.startswith(finger_speed_prefix))
        if finger_speed_names or finger_speed_name in names:
            suffixes = opening_config.finger_joint_suffixes
            for name in finger_speed_names:
                if name.removeprefix(finger_speed_prefix) not in suffixes:
                    raise ValueError(f"{name}: 설정된 finger_joint_suffixes에 없는 손가락 관절입니다.")
            finger_speeds = mean_absolute_velocity(
                opening_episode.timestamps, finger_positions,
                start_time - config.pre_opening_window_seconds, start_time,
            )
            for name in finger_speed_names:
                features[name] = float(finger_speeds[suffixes.index(name.removeprefix(finger_speed_prefix))])
            if finger_speed_name in names:
                features[finger_speed_name] = aggregate_joint_velocity(finger_speeds)
        release_names = tuple(name for name in names if is_release_feature(name))
        if release_names:
            features.update(release_features(
                path, config, opening_config, velocity_config,
                opening_episode, start_time, complete_time, release_names,
            ))
        spatial_names = tuple(name for name in names if is_spatial_feature(name))
        if spatial_names:
            features.update(spatial_features(
                path, config, opening_config, velocity_config,
                start_time, complete_time, spatial_names,
            ))
        thumb_names = tuple(name for name in names if name in THUMB_FEATURES)
        if thumb_names:
            features.update(thumb_features(
                opening_episode, opening_config, start_time, complete_time, thumb_names,
            ))
        acceleration_names = {
            name for name in names
            if name.startswith(("pre_opening_mean_abs_acceleration", "pre_opening_max_abs_acceleration"))
        }
        for part in ("arm", "wrist", "finger"):
            suffixes = opening_config.finger_joint_suffixes
            targets = {f"__{part}": slice(None)}
            if part == "finger":
                targets.update({f"__{suffix}": index for index, suffix in enumerate(suffixes)})
            selected = [(name, targets[suffix], kind)
                        for suffix in targets for kind in ("mean", "max")
                        if (name := f"pre_opening_{kind}_abs_acceleration{suffix}") in acceleration_names]
            if not selected:
                continue
            if part == "finger":
                episode, positions = opening_episode, finger_positions
            else:
                group_config = replace(velocity_config, post_velocity_group=part)
                episode = load_episode(path, group_config)
                positions = episode.get_positions(group_config.velocity_columns)
            window_start = start_time - config.pre_opening_window_seconds
            if window_start < episode.timestamps[0] - 1e-9:
                raise ValueError("개방 전 가속도의 관찰 구간 전체가 에피소드 안에 있어야 합니다.")
            acceleration, dt = absolute_acceleration(episode.timestamps, positions, window_start, start_time)
            for name, index, kind in selected:
                values = acceleration[:, index]
                features[name] = float(np.average(values, axis=0, weights=dt).mean()
                                       if kind == "mean" else values.max())
        unknown_acceleration = acceleration_names - features.keys()
        if unknown_acceleration:
            raise ValueError(f"지원하지 않는 개방 전 가속도 특징: {sorted(unknown_acceleration)}")
        extra_names = tuple(name for name in names if name not in {
            "opening_duration_s", "post_opening_joint_speed", *separate_speeds,
            finger_speed_name, *finger_speed_names,
        } and name not in acceleration_names and name not in finger_position_names and name not in release_names and name not in spatial_names and name not in thumb_names)
        if extra_names:
            features.update(extended_features(
                path, config, opening_config, velocity_config,
                opening_episode, start_time, complete_time, extra_names,
            ))
        features = {name: features[name] for name in names}

        if not np.isfinite(list(features.values())).all():
            raise ValueError("특징값에 NaN 또는 무한대가 있습니다.")

        return features

    except ValueError as exc:
        raise ValueError(f"{path.name}: {exc}") from exc

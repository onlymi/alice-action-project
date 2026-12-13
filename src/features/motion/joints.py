"""개방 구간을 기준으로 관절 속력·가속도와 손가락 위치를 계산합니다."""

from dataclasses import replace
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from ..config import FeatureConfig
from ..episode import Episode, load_episode
from ..kinematics import (
    absolute_acceleration,
    aggregate_joint_velocity,
    mean_absolute_velocity,
    mean_position,
)


def opening_joint_features(
    path: Path, config: FeatureConfig, opening_config: FeatureConfig,
    velocity_config: FeatureConfig, opening_episode: Episode, velocity_episode: Episode,
    finger_positions: NDArray, start_time: float, complete_time: float, names: tuple[str, ...],
) -> dict[str, float]:
    features: dict[str, float] = {}
    if "opening_duration_s" in names:
        features["opening_duration_s"] = float(complete_time - start_time)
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
    suffixes = opening_config.finger_joint_suffixes
    pre_window = (start_time - config.pre_opening_window_seconds, start_time)
    finger_speed_name = "pre_opening_mean_finger_speed"
    for prefix, calculate in (
        ("pre_opening_mean_finger_position__", mean_position),
        (finger_speed_name + "__", mean_absolute_velocity),
    ):
        selected = {}
        for name in names:
            if name.startswith(prefix):
                suffix = name.removeprefix(prefix)
                if suffix not in suffixes:
                    raise ValueError(f"{name}: 설정된 finger_joint_suffixes에 없는 손가락 관절입니다.")
                selected[name] = suffixes.index(suffix)
        aggregate_speed = calculate is mean_absolute_velocity and finger_speed_name in names
        if selected or aggregate_speed:
            values = calculate(opening_episode.timestamps, finger_positions, *pre_window)
            features.update({name: float(values[index]) for name, index in selected.items()})
            if aggregate_speed:
                features[finger_speed_name] = aggregate_joint_velocity(values)
    return features


def pre_opening_acceleration_features(
    path: Path, config: FeatureConfig, opening_config: FeatureConfig,
    velocity_config: FeatureConfig, opening_episode: Episode, finger_positions: NDArray,
    start_time: float, names: tuple[str, ...],
) -> dict[str, float]:
    features = {}
    acceleration_names = {
        name for name in names
        if name.startswith(("pre_opening_mean_abs_acceleration", "pre_opening_max_abs_acceleration"))
    }
    for part in ("arm", "wrist", "finger"):
        suffixes = opening_config.finger_joint_suffixes
        targets: dict[str, slice | int] = {f"__{part}": slice(None)}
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
    return features

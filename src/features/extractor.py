from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Literal

import numpy as np

from .config import FeatureConfig
from experiment.paths import resolve_episode_path
from .episode import load_episode, resolve_episode_hand
from .events import OpeningEvent, detect_opening, resolve_opening_config
from .extended import absolute_acceleration, extended_features
from .inputs import SOURCES, active_motion_feature_names, single_source_motion_feature_names, split_motion_feature_name
from .release import is_release_feature, release_features
from .spatial import is_spatial_feature, spatial_features
from .thumb import THUMB_FEATURES, thumb_features
from .palm import PALM_FEATURES, palm_features
from .phase_features import PHASE_FEATURES, phase_features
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
    """선택한 특징을 추출합니다. both는 state에서 검출한 개방 구간을 공유합니다."""
    names = (
        ("opening_duration_s", "post_opening_joint_speed")
        if feature_names is None else tuple(feature_names)
    )
    config.validate_feature_selection(names)
    config = resolve_episode_hand(path, config)
    if config.source != "both":
        base_names = single_source_motion_feature_names(names, config.source)
        if base_names != names and any(
            source is not None and source != config.source for source in (opening_source, velocity_source)
        ):
            raise ValueError("입력 접두사가 있는 특징은 다른 opening_source 또는 velocity_source와 함께 지정할 수 없습니다.")
        values = _extract_single_source(
            path, config, base_names, opening_source=opening_source, velocity_source=velocity_source,
        )
        return {name: values[base] for name, base in zip(names, base_names)}
    if opening_source is not None or velocity_source is not None:
        raise ValueError('source="both"에서는 opening_source와 velocity_source를 따로 지정할 수 없습니다.')

    # 호출자는 설정의 특징 이름 또는 저장된 학습 입력 컬럼을 전달할 수 있습니다.
    outputs = active_motion_feature_names(names, config.source)
    if len(outputs) != len(set(outputs)):
        raise ValueError("both 모드에서 같은 입력 특징이 중복 선택되었습니다.")
    by_source: dict[str, list[tuple[str, str]]] = {source: [] for source in SOURCES}
    for output in outputs:
        source, name = split_motion_feature_name(output)
        by_source[source or "state"].append((output, name))

    path = resolve_episode_path(path)
    state_config = replace(config, source="state")
    episode = load_episode(path, state_config)
    state_config = resolve_opening_config(state_config, episode.get_positions(state_config.finger_columns), episode.timestamps)
    event = detect_opening(
        episode.timestamps, episode.get_positions(state_config.finger_columns), state_config,
    )
    values = {}
    for source, selection in by_source.items():
        if selection:
            measured = _extract_single_source(
                path, replace(state_config, source=source), tuple(name for _, name in selection),
                opening_event=event,
            )
            values.update({output: measured[name] for output, name in selection})
    return {name: values[name] for name in outputs}


def _extract_single_source(
    path: Path,
    config: FeatureConfig,
    names: tuple[str, ...],
    *,
    opening_source: Literal["action", "state"] | None = None,
    velocity_source: Literal["action", "state"] | None = None,
    opening_event: OpeningEvent | None = None,
) -> dict[str, float]:
    config.validate_feature_selection(names)
    path = resolve_episode_path(path)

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

        opening_config = resolve_opening_config(opening_config, finger_positions, opening_episode.timestamps)

        event = opening_event or detect_opening(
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
        palm_names = tuple(name for name in names if name in PALM_FEATURES)
        if palm_names:
            features.update(palm_features(
                path, velocity_config, opening_config, opening_episode,
                start_time, complete_time, palm_names,
            ))
        phase_names = tuple(name for name in names if name in PHASE_FEATURES)
        if phase_names:
            features.update(phase_features(path, velocity_config, phase_names))
        extra_names = tuple(name for name in names if name not in {
            "opening_duration_s", "post_opening_joint_speed", *separate_speeds,
            finger_speed_name, *finger_speed_names,
        } and name not in acceleration_names and name not in finger_position_names and name not in release_names and name not in spatial_names and name not in thumb_names and name not in phase_names and name not in palm_names)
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

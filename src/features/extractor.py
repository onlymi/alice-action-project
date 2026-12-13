from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Literal

import numpy as np

from experiment.paths import resolve_episode_path

from .config import FeatureConfig
from .episode import load_episode, resolve_episode_hand
from .inputs import (
    SOURCES,
    active_motion_feature_names,
    single_source_motion_feature_names,
    split_motion_feature_name,
)
from .motion.extended import extended_features
from .motion.joints import opening_joint_features, pre_opening_acceleration_features
from .motion.palm import PALM_FEATURES, palm_features
from .motion.phase_features import PHASE_FEATURES, phase_features
from .motion.release import is_release_feature, release_features
from .motion.spatial import is_spatial_feature, spatial_features
from .motion.thumb import THUMB_FEATURES, thumb_features
from .opening.events import OpeningEvent, detect_opening, resolve_opening_config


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

        features = opening_joint_features(
            path, config, opening_config, velocity_config, opening_episode,
            velocity_episode, finger_positions, start_time, complete_time, names,
        )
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
        features.update(pre_opening_acceleration_features(
            path, config, opening_config, velocity_config, opening_episode,
            finger_positions, start_time, names,
        ))
        palm_names = tuple(name for name in names if name in PALM_FEATURES)
        if palm_names:
            features.update(palm_features(
                path, velocity_config, opening_config, opening_episode,
                start_time, complete_time, palm_names,
            ))
        phase_names = tuple(name for name in names if name in PHASE_FEATURES)
        if phase_names:
            features.update(phase_features(path, velocity_config, phase_names, start_time))
        extra_names = tuple(name for name in names if name not in features)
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

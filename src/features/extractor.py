from __future__ import annotations

from dataclasses import replace
from pathlib import Path
from typing import Literal

import numpy as np

from .config import FeatureConfig
from .episode import load_episode
from .events import detect_opening
from .kinematics import (
    aggregate_joint_velocity,
    mean_absolute_velocity,
)


def extract_episode_features(
    path: Path,
    config: FeatureConfig,
    *,
    opening_source: Literal["action", "state"] | None = None,
    velocity_source: Literal["action", "state"] | None = None,
) -> dict[str, float]:
    """
    에피소드 하나에서 두 특징을 추출합니다.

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

        velocity_positions = velocity_episode.get_positions(
            velocity_config.velocity_columns
        )

        joint_speeds = mean_absolute_velocity(
            timestamps=velocity_episode.timestamps,
            positions=velocity_positions,
            start_time=complete_time,
            end_time=(
                complete_time
                + config.post_opening_window_seconds
            ),
        )

        post_opening_speed = aggregate_joint_velocity(
            joint_speeds
        )

        features = {
            "opening_duration_s": float(opening_duration),
            "post_opening_joint_speed": post_opening_speed,
        }

        if not np.isfinite(list(features.values())).all():
            raise ValueError("특징값에 NaN 또는 무한대가 있습니다.")

        return features

    except ValueError as exc:
        raise ValueError(f"{path.name}: {exc}") from exc
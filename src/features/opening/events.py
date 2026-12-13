from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from ..config import FeatureConfig
from ..kinematics import validate_time_positions


@dataclass(frozen=True)
class OpeningEvent:
    start_time: float | None
    complete_time: float | None
    status: Literal[
        "completed",
        "start_not_found",
        "incomplete",
    ]


def resolve_opening_config(config, finger_positions, timestamps=None):
    """한 에피소드의 닫힘 분위수와 종료 자세 중앙값을 사용합니다."""
    if config.opening_reference_mode == "fixed":
        return config
    values = np.asarray(finger_positions, dtype=float)
    if values.ndim != 2 or values.shape[1] != len(config.finger_joint_suffixes) or not np.isfinite(values).all():
        raise ValueError("에피소드 보정의 손가락 배열이 잘못되었습니다.")
    if timestamps is None:
        raise ValueError("episode_tail 보정에는 실제 timestamp가 필요합니다.")
    times, values = validate_time_positions(timestamps, values)
    tail, quantile = config.opening_reference_tail_seconds, config.opening_reference_closed_quantile
    if tail is None or quantile is None or times[-1]-times[0] < tail:
        raise ValueError("종료 자세 보정 구간 전체가 에피소드 안에 있어야 합니다.")
    # 종료 전 고정 구간에서 실제 관측된 값만 사용합니다.
    end_positions = np.median(values[times >= times[-1]-tail], axis=0)
    manual_closed, manual_opened = dict(config.closed_positions), dict(config.open_positions)
    closed, opened = dict(manual_closed), dict(manual_opened)
    for i, suffix in enumerate(config.finger_joint_suffixes):
        upper = config.closed_at_upper[suffix]
        closed[suffix] = float(np.quantile(values[:, i], quantile if upper else 1-quantile))
        opened[suffix] = float(end_positions[i])
        span = closed[suffix]-opened[suffix] if upper else opened[suffix]-closed[suffix]
        if span <= 1e-6:
            if suffix in config.opening_reference_fallback_suffixes:
                closed[suffix], opened[suffix] = manual_closed[suffix], manual_opened[suffix]
                continue
            raise ValueError(f"{suffix}: 종료 자세와 닫힘 기준을 구별할 관측 범위가 부족합니다.")
    return replace(config, opening_reference_mode="fixed", closed_positions=closed, open_positions=opened)


def calculate_opening_progress(
    finger_positions: NDArray,
    config: FeatureConfig,
    timestamps=None,
) -> NDArray:
    """
    손가락별 개방 진행도를 반환합니다.

    입력:
        finger_positions: (프레임 수, 손가락 관절 수)
        열 순서는 config.finger_joint_suffixes와 같아야 합니다.

    반환:
        동일한 모양의 개방 진행도 배열
        0: 닫힘 기준 위치
        1: 열림 기준 위치

    관절값이 열릴 때 감소하는 경우도 계산 가능합니다.
    기준 범위를 벗어난 값은 그대로 유지합니다.
    """
    config = resolve_opening_config(config, finger_positions, timestamps)
    config.validate_opening_calibration()

    positions = np.asarray(finger_positions, dtype=float)
    suffixes = config.finger_joint_suffixes

    if (
        positions.ndim != 2
        or positions.shape[0] == 0
        or positions.shape[1] != len(suffixes)
    ):
        raise ValueError(
            "손가락 위치는 "
            "(프레임 수, 설정된 손가락 관절 수) 배열이어야 합니다."
        )

    if not np.isfinite(positions).all():
        raise ValueError(
            "손가락 위치에 NaN 또는 무한대가 있습니다."
        )

    closed_positions, open_positions = config.opening_reference_positions()
    closed = np.array(
        [closed_positions[s] for s in suffixes],
        dtype=float,
    )
    opened = np.array(
        [open_positions[s] for s in suffixes],
        dtype=float,
    )

    with np.errstate(
        over="raise",
        divide="raise",
        invalid="raise",
    ):
        progress = (positions - closed) / (opened - closed)

    if not np.isfinite(progress).all():
        raise ValueError("개방 진행도가 유한하지 않습니다.")

    return progress


def detect_opening(
    timestamps: NDArray,
    finger_positions: NDArray,
    config: FeatureConfig,
) -> OpeningEvent:
    """
    닫힘 관측 뒤 설정에 따라 첫 번째 또는 마지막 완료 개방을 찾습니다.

    시작:
        모든 손가락이 시작 기준 이하인 상태를 관측한 뒤,
        하나 이상의 손가락이 시작 기준을 초과한 시점.

    완료:
        모든 손가락이 완료 기준 이상인 상태를
        opening_hold_seconds 동안 유지한 구간의 시작 시점.

    개방 도중 모든 손가락이 다시 닫히면 해당 후보를 버리고
    다음 개방 동작을 찾습니다.

    시점은 보간하지 않고 실제 샘플 시각을 사용합니다.
    이미 열린 상태로 시작하여 닫힘 상태가 관측되지 않으면
    개방 시작을 판별하지 않습니다.
    """
    times, positions = validate_time_positions(
        timestamps,
        finger_positions,
    )
    config = resolve_opening_config(config, positions, times)
    progress = calculate_opening_progress(
        positions,
        config,
    )

    closed_observed = False

    start_time: float | None = None
    complete_candidate: float | None = None
    last_start_time: float | None = None
    last_event: OpeningEvent | None = None

    for timestamp, finger_progress in zip(times, progress):
        now = float(timestamp)

        all_closed = bool(
            np.all(
                finger_progress <= config.opening_start_ratio
            )
        )

        if all_closed:
            closed_observed = True
            start_time = None
            complete_candidate = None
            continue

        if start_time is None:
            if not closed_observed:
                continue

            start_time = now
            last_start_time = now

        all_opened = bool(
            np.all(
                finger_progress >= config.opening_complete_ratio
            )
        )

        if not all_opened:
            complete_candidate = None
            continue

        if complete_candidate is None:
            complete_candidate = now

        held_seconds = now - complete_candidate

        if held_seconds + 1e-9 >= config.opening_hold_seconds:
            result = OpeningEvent(start_time=start_time, complete_time=complete_candidate, status="completed")
            if config.opening_event_selection == "first":
                return result
            last_event = result
            # 새 닫힘을 다시 관측한 뒤에만 다음 개방을 셉니다.
            closed_observed = False
            start_time = None
            complete_candidate = None

    if last_event is not None:
        return last_event

    if last_start_time is None:
        return OpeningEvent(
            start_time=None,
            complete_time=None,
            status="start_not_found",
        )

    return OpeningEvent(
        start_time=last_start_time,
        complete_time=None,
        status="incomplete",
    )


def first_held_completion(times, progress, threshold, hold):
    candidate = None
    for time,value in zip(times,progress):
        if value < threshold:
            candidate = None
        elif candidate is None:
            candidate = float(time)
        if candidate is not None and time-candidate+1e-9 >= hold:
            return candidate
    raise ValueError('손가락의 개방 완료 유지 조건을 확인할 수 없습니다.')

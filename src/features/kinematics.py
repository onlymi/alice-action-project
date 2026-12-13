from __future__ import annotations

import numpy as np
from numpy.typing import NDArray


def validate_time_positions(
    timestamps: NDArray,
    positions: NDArray,
) -> tuple[NDArray, NDArray]:
    """시간과 관절 위치 배열을 검증하고 float 배열로 반환합니다."""
    times = np.asarray(timestamps, dtype=float)
    values = np.asarray(positions, dtype=float)

    if times.ndim != 1 or times.size < 2:
        raise ValueError(
            "timestamp는 길이 2 이상의 1차원 배열이어야 합니다."
        )

    if (
        values.ndim != 2
        or values.shape[0] != times.size
        or values.shape[1] == 0
    ):
        raise ValueError(
            "관절 위치는 "
            "(프레임 수, 관절 수) 배열이어야 합니다."
        )

    if not np.isfinite(times).all():
        raise ValueError(
            "timestamp에 NaN 또는 무한대가 있습니다."
        )

    if not np.isfinite(values).all():
        raise ValueError(
            "관절 위치에 NaN 또는 무한대가 있습니다."
        )

    if not np.all(np.diff(times) > 0):
        raise ValueError(
            "timestamp는 중복 없이 증가해야 합니다."
        )

    return times, values


def calculate_joint_velocity(
    timestamps: NDArray,
    positions: NDArray,
) -> NDArray:
    """
    프레임 사이의 평균 관절 속도를 계산합니다.

    velocity[i, j]
        = (positions[i+1, j] - positions[i, j])
          / (timestamps[i+1] - timestamps[i])

    반환 모양:
        (프레임 수 - 1, 관절 수)

    i행은 [timestamps[i], timestamps[i+1]] 구간에 대응합니다.
    시간 단위는 초여야 합니다.
    관절값이 rad이면 속도 단위는 rad/s입니다.

    action 입력이면 명령 궤적의 변화율이고,
    state 입력이면 기록된 관절 상태의 변화율입니다.
    """
    times, values = validate_time_positions(
        timestamps,
        positions,
    )

    delta_time = np.diff(times)
    delta_position = np.diff(values, axis=0)

    with np.errstate(
        over="raise",
        divide="raise",
        invalid="raise",
    ):
        velocity = delta_position / delta_time[:, None]

    if not np.isfinite(velocity).all():
        raise ValueError("계산된 관절 속도가 유한하지 않습니다.")

    return velocity


def mean_absolute_velocity(
    timestamps: NDArray,
    positions: NDArray,
    start_time: float,
    end_time: float,
) -> NDArray:
    """
    지정한 구간에서 관절별 평균 절댓값 속도를 계산합니다.

    반환 모양:
        (관절 수,)

    각 프레임 사이에서 위치가 선형으로 변한다고 가정하고,
    관찰 구간과 겹치는 시간만큼 가중평균합니다.

    관찰 구간 전체가 에피소드 안에 있어야 합니다.
    """
    times, values = validate_time_positions(
        timestamps,
        positions,
    )

    if not np.isfinite([start_time, end_time]).all():
        raise ValueError("구간 경계는 유한한 숫자여야 합니다.")

    if end_time <= start_time:
        raise ValueError(
            "종료 시간은 시작 시간보다 커야 합니다."
        )

    tolerance = 1e-9

    if (
        start_time < times[0] - tolerance
        or end_time > times[-1] + tolerance
    ):
        raise ValueError(
            "요청한 관찰 구간 전체가 "
            "에피소드 안에 있어야 합니다."
        )

    start_time = max(float(times[0]), start_time)
    end_time = min(float(times[-1]), end_time)

    # 각 프레임 구간과 요청 구간이 겹치는 시간입니다.
    overlap_seconds = np.maximum(
        0.0,
        np.minimum(times[1:], end_time)
        - np.maximum(times[:-1], start_time),
    )

    total_seconds = float(overlap_seconds.sum())

    if total_seconds <= 0:
        raise ValueError(
            "관찰 구간에 속도를 계산할 시간 간격이 없습니다."
        )

    velocity = calculate_joint_velocity(times, values)

    weighted_sum = np.sum(
        np.abs(velocity) * overlap_seconds[:, None],
        axis=0,
    )

    return weighted_sum / total_seconds


def aggregate_joint_velocity(
    joint_speeds: NDArray,
) -> float:
    """
    관절별 평균 절댓값 속도를 평균하여 숫자 하나로 반환합니다.

    함께 평균하는 관절들은 같은 단위여야 합니다.
    손끝의 공간 이동 속도를 계산하는 함수는 아닙니다.
    """
    values = np.asarray(joint_speeds, dtype=float)

    if values.ndim != 1 or values.size == 0:
        raise ValueError(
            "관절별 속도는 비어 있지 않은 "
            "1차원 배열이어야 합니다."
        )

    if not np.isfinite(values).all():
        raise ValueError(
            "관절별 속도에 NaN 또는 무한대가 있습니다."
        )

    if np.any(values < 0):
        raise ValueError(
            "평균 절댓값 속도는 0 이상이어야 합니다."
        )

    return float(values.mean())


def mean_position(timestamps: NDArray, positions: NDArray,
                  start_time: float, end_time: float) -> NDArray:
    """관절별 시간 가중 평균 위치. 경계는 선형 보간하고 구간 전체를 요구합니다."""
    times, values = validate_time_positions(timestamps, positions)
    if not np.isfinite([start_time, end_time]).all() or end_time <= start_time:
        raise ValueError("관찰 구간은 유한하고 길이가 양수여야 합니다.")
    if start_time < times[0] - 1e-9 or end_time > times[-1] + 1e-9:
        raise ValueError("요청한 관찰 구간 전체가 에피소드 안에 있어야 합니다.")
    start_time = max(float(times[0]), start_time)
    end_time = min(float(times[-1]), end_time)
    selected_times = np.r_[start_time, times[(times > start_time) & (times < end_time)], end_time]
    selected_values = np.column_stack([
        np.interp(selected_times, times, column) for column in values.T
    ])
    return np.trapezoid(selected_values, selected_times, axis=0) / (end_time - start_time)


def sample_window(timestamps: NDArray, positions: NDArray,
                  start_time: float, end_time: float) -> tuple[NDArray, NDArray]:
    """구간 내부 샘플과 선형 보간한 양끝을 반환합니다. 전체 구간을 요구합니다."""
    times, values = validate_time_positions(timestamps, positions)
    if not np.isfinite([start_time, end_time]).all() or end_time <= start_time:
        raise ValueError("관찰 구간은 유한하고 길이가 양수여야 합니다.")
    if start_time < times[0] - 1e-9 or end_time > times[-1] + 1e-9:
        raise ValueError("요청한 관찰 구간 전체가 에피소드 안에 있어야 합니다.")
    start_time = max(float(times[0]), start_time)
    end_time = min(float(times[-1]), end_time)
    selected = np.r_[start_time, times[(times > start_time) & (times < end_time)], end_time]
    return selected, np.column_stack([np.interp(selected, times, column) for column in values.T])


def window_segments(times, positions, start, end):
    """관찰 구간과 겹치는 구간의 속도와 겹침 시간을 반환합니다."""
    times, positions = validate_time_positions(times, positions)
    if not np.isfinite([start, end]).all() or end <= start:
        raise ValueError("관찰 구간은 유한하고 길이가 양수여야 합니다.")
    if start < times[0] - 1e-9 or end > times[-1] + 1e-9:
        raise ValueError("요청한 관찰 구간 전체가 에피소드 안에 있어야 합니다.")
    weights = np.maximum(0, np.minimum(times[1:], end) - np.maximum(times[:-1], start))
    active = weights > 0
    if not active.any():
        raise ValueError("관찰 구간에 시간 간격이 없습니다.")
    return calculate_joint_velocity(times, positions)[active], weights[active]


def absolute_acceleration(times, positions, start, end):
    """관찰 구간에 완전히 포함된 기록 간격의 중점 속도를 차분합니다."""
    inside = (times[:-1] >= start - 1e-9) & (times[1:] <= end + 1e-9)
    midpoint = ((times[:-1] + times[1:]) / 2)[inside]
    if len(midpoint) < 2:
        raise ValueError("가속도 계산에는 관찰 구간 안에 온전한 시간 간격이 2개 이상 필요합니다.")
    velocity = calculate_joint_velocity(times, positions)[inside]
    dt = np.diff(midpoint)
    return np.abs(np.diff(velocity, axis=0) / dt[:, None]), dt

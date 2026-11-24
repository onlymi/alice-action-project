"""개방 전후 특징. 위치는 샘플 사이에서 선형으로 변한다고 가정합니다."""
from dataclasses import replace

import numpy as np
import pandas as pd

from .config import EXTENDED_FEATURE_NAMES
from .episode import load_episode
from .events import calculate_opening_progress
from .kinematics import calculate_joint_velocity, validate_time_positions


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


def extended_features(path, config, opening_config, velocity_config,
                      opening_episode, start, complete, names):
    unknown = set(names) - set(EXTENDED_FEATURE_NAMES) - {
        f"stage_duration_s__{name}" for name in config.stage_names
    }
    if unknown:
        raise ValueError(f"지원하지 않는 특징: {sorted(unknown)}")
    result = {}
    # 추가 운동 특징은 선택한 손의 손목과 팔 전체를 사용합니다.
    motion_config = replace(velocity_config, post_velocity_group="wrist_and_arm")
    motion_names = set(names) - {
        "finger_completion_spread_s", "opening_progress_reversal",
        "tracking_error_mae", "tracking_error_max_abs",
    } - {name for name in names if name.startswith("stage_duration_s__")}
    if motion_names:
        episode = load_episode(path, motion_config)
        times = episode.timestamps
        positions = episode.get_positions(motion_config.velocity_columns)
        pre = start - config.pre_opening_window_seconds
        post = complete + config.post_opening_window_seconds
        if "pre_opening_joint_speed" in names:
            v, w = window_segments(times, positions, pre, start)
            result["pre_opening_joint_speed"] = np.average(np.abs(v), axis=0, weights=w).mean()
        post_names = {"post_opening_max_joint_speed", "post_opening_joint_travel",
                      "post_opening_mean_abs_acceleration", "post_opening_max_abs_acceleration"}
        if post_names & set(names):
            v, w = window_segments(times, positions, complete, post)
            result["post_opening_max_joint_speed"] = np.abs(v).max()
            # 관절별 총 이동량을 관절 간 평균합니다.
            result["post_opening_joint_travel"] = (np.abs(v) * w[:, None]).sum(axis=0).mean()
        if "opening_joint_velocity_std" in names:
            v, w = window_segments(times, positions, pre, post)
            mean = np.average(v, axis=0, weights=w)
            result["opening_joint_velocity_std"] = np.sqrt(
                np.average((v - mean) ** 2, axis=0, weights=w)).mean()
        if "pre_opening_still_duration_s" in names:
            if config.still_speed_threshold is None:
                raise ValueError("정지 시간 계산에는 still_speed_threshold가 필요합니다.")
            v, w = window_segments(times, positions, float(times[0]), start)
            duration = 0.0
            for row, seconds in zip(v[::-1], w[::-1]):
                if np.any(np.abs(row) > config.still_speed_threshold):
                    break
                duration += seconds
            result["pre_opening_still_duration_s"] = duration
        acceleration_names = {"post_opening_mean_abs_acceleration", "post_opening_max_abs_acceleration"}
        if acceleration_names & set(names):
            # 구간 속도를 중점에 배치한 뒤, 인접 중점 사이 가속도를 계산합니다.
            # 완료 후 창 안의 구간 속도만 사용해 개방 중 움직임의 혼입을 피합니다.
            inside = (times[:-1] >= complete - 1e-9) & (times[1:] <= post + 1e-9)
            v = calculate_joint_velocity(times, positions)[inside]
            mids = ((times[:-1] + times[1:]) / 2)[inside]
            if len(mids) < 2:
                raise ValueError("가속도 계산에는 완료 후 창 안에 온전한 시간 간격이 2개 이상 필요합니다.")
            dt = np.diff(mids)
            acceleration = np.abs(np.diff(v, axis=0) / dt[:, None])
            result["post_opening_mean_abs_acceleration"] = np.average(acceleration, axis=0, weights=dt).mean()
            result["post_opening_max_abs_acceleration"] = acceleration.max()

    if {"finger_completion_spread_s", "opening_progress_reversal"} & set(names):
        times = opening_episode.timestamps
        progress = calculate_opening_progress(
            opening_episode.get_positions(opening_config.finger_columns), opening_config)
        if "opening_progress_reversal" in names:
            segment = progress[(times >= start) & (times <= complete)]
            result["opening_progress_reversal"] = np.maximum(-np.diff(segment, axis=0), 0).sum(axis=0).mean()
        if "finger_completion_spread_s" in names:
            completions = []
            for finger in progress.T:
                candidate = None
                for t, value in zip(times, finger):
                    if t < start:
                        continue
                    if value < config.opening_complete_ratio:
                        candidate = None
                    elif candidate is None:
                        candidate = float(t)
                    if candidate is not None and t - candidate + 1e-9 >= config.opening_hold_seconds:
                        completions.append(candidate)
                        break
                else:
                    raise ValueError("완료 유지 조건을 만족하지 못한 손가락이 있습니다.")
            result["finger_completion_spread_s"] = max(completions) - min(completions)

    if {"tracking_error_mae", "tracking_error_max_abs"} & set(names):
        action_config = replace(motion_config, source="action")
        state_config = replace(motion_config, source="state")
        action = load_episode(path, action_config)
        state = load_episode(path, state_config)
        mask = (action.timestamps >= start) & (action.timestamps <= complete)
        error = np.abs(action.get_positions(action_config.velocity_columns)[mask]
                       - state.get_positions(state_config.velocity_columns)[mask])
        result["tracking_error_mae"] = error.mean()
        result["tracking_error_max_abs"] = error.max()

    stage_names = [name for name in names if name.startswith("stage_duration_s__")]
    if stage_names:
        df = pd.read_csv(path)
        if config.stage_column not in df:
            raise ValueError(f"단계 주석 컬럼이 없습니다: {config.stage_column}")
        labels = df[config.stage_column]
        if labels.isna().any():
            raise ValueError("단계 주석에 누락된 값이 있습니다.")
        dt = np.diff(opening_episode.timestamps)
        for name in stage_names:
            stage = name.removeprefix("stage_duration_s__")
            if not (labels.astype(str) == stage).any():
                raise ValueError(f"단계 주석에서 {stage} 단계를 찾지 못했습니다.")
            result[name] = dt[labels.astype(str).to_numpy()[:-1] == stage].sum()
    return {name: float(result[name]) for name in names}

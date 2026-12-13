"""자동 추정 단계별 추종 오차·손가락 모양·손바닥 움직임."""
from dataclasses import replace
import numpy as np
import pandas as pd
from scipy.spatial.transform import Rotation
from robot.joints import ARM_SUFFIXES, WRIST_SUFFIXES, load_joint_info
from robot.kinematics import forward_transforms
from ..episode import load_episode, read_joint_frame
from .phases import estimate_phases, estimate_time_phases
from ..opening.events import detect_opening, calculate_opening_progress, resolve_opening_config

PHASE_FEATURES = {
    "approach_tracking_error_std", "grasp_lift_thumb_finger_gap_mean",
    "lift_hand_closure_slope", "post_release_palm_angular_speed_max",
    "transport_palm_y_velocity_mean", "grasp_max_hand_closure",
}
HAND_SUFFIXES = ("hand_index", "hand_middle", "hand_pinky", "hand_ring", "hand_thumb_y", "hand_thumb_p")


def post_release_angular_speed(times, rotations, start, end):
    """인접 회전의 최단 회전각/시간. 관찰 구간과 겹치는 간격만 사용합니다."""
    if end <= start or start < times[0] - 1e-9 or end > times[-1] + 1e-9:
        raise ValueError("놓은 직후 관찰 구간 전체가 에피소드 안에 있어야 합니다.")
    overlap = np.minimum(times[1:], end) - np.maximum(times[:-1], start)
    relative = rotations[1:] @ rotations[:-1].transpose(0, 2, 1)
    speed = Rotation.from_matrix(relative).magnitude() / np.diff(times)
    active = overlap > 1e-12
    if not active.any():
        raise ValueError("놓은 직후 각속력 관찰 구간에 시간 간격이 없습니다.")
    return float(speed[active].max())


def phase_features(path, config, names, opening_start=None):
    if config.position_unit != "rad":
        raise ValueError("단계별 FK 특징은 position_unit=rad가 필요합니다.")
    measured = replace(config, opening_reference_mode="fixed", finger_joint_suffixes=HAND_SUFFIXES,
                       arm_joint_suffixes=ARM_SUFFIXES, wrist_joint_suffixes=WRIST_SUFFIXES,
                       post_velocity_group="wrist_and_arm")
    episode = load_episode(path, measured)
    times = episode.timestamps
    joints = ARM_SUFFIXES + WRIST_SUFFIXES
    q = episode.get_positions(tuple(measured.column_name(j) for j in joints))
    hand = episode.get_positions(measured.finger_columns)
    closure = np.abs(hand).mean(axis=1)
    transforms = forward_transforms(
        {f"{config.side}_{joint}": q[:, i] for i, joint in enumerate(joints)},
        load_joint_info()[f"{config.side}_hand"].child_link,
    )
    palm, rotations = transforms[:, :3, 3], transforms[:, :3, :3]
    event = None
    if config.phase_segmentation_mode == "time_based":
        finger_positions = episode.get_positions(config.finger_columns)
        opening_config = resolve_opening_config(config, finger_positions, times)
        event = detect_opening(times, finger_positions, opening_config)
        if event.start_time is None or event.complete_time is None:
            raise ValueError("초 기반 단계 검출에 완료된 개방 구간이 필요합니다.")
        normalized_closure = 1-calculate_opening_progress(finger_positions, opening_config).mean(axis=1)
        phases = estimate_time_phases(
            palm, normalized_closure, times, event.start_time, event.complete_time,
            smoothing_seconds=config.phase_smoothing_seconds,
            grasp_hold_seconds=config.phase_grasp_hold_seconds,
            transition_hold_seconds=config.phase_transition_hold_seconds,
        )
    else:
        phases = estimate_phases(palm, closure, times)
    result = {}
    for name in names:
        if name == "grasp_max_hand_closure":
            grasp = np.flatnonzero(phases == "grasp")
            if not grasp.size:
                raise ValueError("파지 중 최대 닫힘: 파지 시작을 검출하지 못했습니다.")
            end = times[-1] if opening_start is None else opening_start
            mask = (np.arange(len(times)) >= grasp[0]) & (times < end)
            if not mask.any():
                raise ValueError("파지 중 최대 닫힘: 파지 시작부터 개방 시작까지 관측 구간이 없습니다.")
            result[name] = float(closure[mask].max())
            continue
        if name == "post_release_palm_angular_speed_max":
            low, high = closure.min(), closure.max()
            closed_seen = np.maximum.accumulate(closure >= low + .55 * (high - low))
            releases = np.flatnonzero(closed_seen & (closure <= low + .25 * (high - low)))
            if event is None and (high - low < 1e-6 or not releases.size):
                raise ValueError("놓은 직후 각속력의 release 기준 통과를 찾지 못했습니다.")
            release = event.complete_time if event is not None else times[releases[0]]
            end = release + config.post_release_window_seconds
            if end > times[-1] + 1e-9:
                raise ValueError("놓은 직후 관찰 구간 전체가 에피소드 안에 있어야 합니다.")
            result[name] = post_release_angular_speed(times, rotations, release, end)
            continue
        phase = {"approach_tracking_error_std": "approach",
                 "grasp_lift_thumb_finger_gap_mean": "grasp",
                 "lift_hand_closure_slope": "lift",
                 "transport_palm_y_velocity_mean": "carry_right"}[name]
        mask = phases == phase
        if name == "transport_palm_y_velocity_mean" and event is not None:
            # 초 기반 방식은 잡기 유지 이후부터 개방 시작 전까지의 이송 전체를 관찰합니다.
            after_grasp = np.flatnonzero(phases == "lift")
            mask = (times >= times[after_grasp[0]]) & (times < event.start_time)
        if name == "grasp_lift_thumb_finger_gap_mean":
            mask |= phases == "lift"
        if not mask.any():
            raise ValueError(f"{name}: 자동 검출된 {phase} 단계가 없습니다.")
        if name == "approach_tracking_error_std":
            df = read_joint_frame(path, config)
            action = df[[f"action.{config.side}_{j}" for j in joints]].to_numpy(dtype=float)
            state = df[[f"state.{config.side}_{j}" for j in joints]].to_numpy(dtype=float)
            if not np.isfinite(action).all() or not np.isfinite(state).all():
                raise ValueError("추종 오차 입력에 비유한 값이 있습니다.")
            result[name] = float(np.linalg.norm(action - state, axis=1)[mask].std(ddof=0))
        elif name == "grasp_lift_thumb_finger_gap_mean":
            gap = np.abs(hand[:, 4:]).mean(axis=1) - np.abs(hand[:, :4]).mean(axis=1)
            result[name] = float(gap[mask].mean())
        elif name == "lift_hand_closure_slope":
            if mask.sum() < 3:
                raise ValueError("손 닫힘 기울기는 들기 단계 샘플이 3개 이상 필요합니다.")
            result[name] = float(np.polyfit(times[mask] - times[mask][0], closure[mask], 1)[0])
        else:
            result[name] = float(np.gradient(palm, times, axis=0)[mask, 1].mean())
    return result

"""공통 개방 구간의 손바닥 자세·이동과 손가락 중간 개방 시차."""
from dataclasses import replace

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from robot.joints import ARM_SUFFIXES, WRIST_SUFFIXES, load_joint_info
from robot.kinematics import forward_transforms
from .episode import load_episode
from .events import calculate_opening_progress
from .extended import window_segments
from .kinematics import sample_window

PALM_FEATURES = {
    'opening_palm_path_efficiency', 'opening_finger_progress_dispersion_mean',
    'post_opening_palm_tilt_range_rad',
    'opening_start_palm_tilt_rad', 'opening_palm_tilt_change_rad',
    'opening_palm_vertical_velocity_mean',
    'post_opening_palm_horizontal_displacement_m',
    'opening_finger_midpoint_spread_s',
    'palm_motion_onset_detected',
    'palm_motion_onset_relative_to_opening_complete_s',
}


def path_efficiency(times, palm, start, complete, min_travel):
    if min_travel is None:
        raise ValueError('손바닥 경로 효율에는 palm_path_min_travel_m을 지정하세요.')
    _, positions = sample_window(times, palm, start, complete)
    travel = float(np.linalg.norm(np.diff(positions, axis=0), axis=1).sum())
    if travel <= min_travel:
        # 거의 정지한 구간은 방향 효율을 해석하지 않는다는 0 반환 규칙입니다.
        return 0.0
    displacement = float(np.linalg.norm(positions[-1] - positions[0]))
    return float(np.clip(displacement / travel, 0, 1))


def progress_dispersion_mean(times, progress, start, complete):
    selected, values = sample_window(times, progress, start, complete)
    dispersion = values.std(axis=1, ddof=0)
    return float(np.trapezoid(dispersion, selected) / (selected[-1] - selected[0]))


def midpoint_spread(times, progress, start, complete):
    # 시작 직전 샘플까지 포함해 시작 샘플에서 50%를 넘는 점프도 보간합니다.
    first = max(0, int(np.searchsorted(times, start)) - 1)
    last = int(np.searchsorted(times, complete, side='right'))
    t, values = times[first:last], progress[first:last]
    crossings = []
    for finger in values.T:
        edges = np.flatnonzero((finger[:-1] < .5) & (finger[1:] >= .5))
        if not edges.size:
            raise ValueError('손가락 50% 개방의 상승 통과를 찾지 못했습니다.')
        i = int(edges[0])
        crossings.append(t[i] + (.5 - finger[i]) / (finger[i + 1] - finger[i]) * (t[i + 1] - t[i]))
    return float(max(crossings) - min(crossings))


def motion_onset(times, palm, start, complete, config):
    threshold = config.palm_motion_speed_threshold_m_s
    hold = config.palm_motion_hold_seconds
    if threshold is None or hold is None:
        raise ValueError('손바닥 이동 시작에는 palm_motion_speed_threshold_m_s와 palm_motion_hold_seconds를 지정하세요.')
    left = start - config.pre_opening_window_seconds
    right = complete + config.post_opening_window_seconds
    velocities, durations = window_segments(times, palm, left, right)
    speeds = np.linalg.norm(velocities, axis=1)
    edges = np.r_[left, left + np.cumsum(durations)]
    candidate = None
    # 왼쪽 경계부터 이미 움직였다면 시작 시각을 알 수 없으므로 정지를 관측한 뒤 검출합니다.
    still_seen = False
    for i, speed in enumerate(speeds):
        if speed <= threshold:
            still_seen = True
            candidate = None
        elif still_seen:
            if candidate is None:
                candidate = float(edges[i])
            if edges[i + 1] - candidate + 1e-9 >= hold:
                return candidate - complete
    return None


def palm_features(path, config, opening_config, opening_episode, start, complete, names):
    result = {}
    finger_names = {'opening_finger_midpoint_spread_s', 'opening_finger_progress_dispersion_mean'}
    if finger_names & set(names):
        progress = calculate_opening_progress(
            opening_episode.get_positions(opening_config.finger_columns), opening_config)
        if 'opening_finger_midpoint_spread_s' in names:
            result['opening_finger_midpoint_spread_s'] = midpoint_spread(
                opening_episode.timestamps, progress, start, complete)
        if 'opening_finger_progress_dispersion_mean' in names:
            result['opening_finger_progress_dispersion_mean'] = progress_dispersion_mean(
                opening_episode.timestamps, progress, start, complete)
    if not set(names) - result.keys():
        return result
    if config.position_unit != 'rad':
        raise ValueError('손바닥 FK 특징은 position_unit=rad가 필요합니다.')
    measured = replace(config, arm_joint_suffixes=ARM_SUFFIXES,
                       wrist_joint_suffixes=WRIST_SUFFIXES, post_velocity_group='wrist_and_arm')
    episode = load_episode(path, measured)
    times = episode.timestamps
    transforms = forward_transforms(
        {f'{config.side}_{j}': episode.get_positions((measured.column_name(j),))[:, 0]
         for j in ARM_SUFFIXES + WRIST_SUFFIXES},
        load_joint_info()[f'{config.side}_hand'].child_link)
    palm = transforms[:, :3, 3]
    position = lambda time: np.array([np.interp(time, times, col) for col in palm.T])
    tilt_names = {'opening_start_palm_tilt_rad', 'opening_palm_tilt_change_rad',
                  'post_opening_palm_tilt_range_rad'}
    if tilt_names & set(names):
        axis = config.palm_tilt_axis
        if axis is None:
            raise ValueError('손바닥 기울기에는 palm_tilt_axis를 x, y, z 중 선택하세요.')
        # 검출 경계는 실제 기록 시각입니다. 회전행렬 성분을 선형 보간하지 않습니다.
        indices = np.searchsorted(times, [start, complete])
        tilt = np.arccos(np.clip(transforms[indices, 2, 'xyz'.index(axis)], -1, 1))
        if 'opening_start_palm_tilt_rad' in names:
            result['opening_start_palm_tilt_rad'] = float(tilt[0])
        if 'opening_palm_tilt_change_rad' in names:
            result['opening_palm_tilt_change_rad'] = float(tilt[1] - tilt[0])
        if 'post_opening_palm_tilt_range_rad' in names:
            selected, _ = sample_window(times, palm, complete,
                                        complete + config.post_opening_window_seconds)
            rotations = Slerp(times, Rotation.from_matrix(transforms[:, :3, :3]))(selected)
            angles = np.arccos(np.clip(rotations.as_matrix()[:, 2, 'xyz'.index(axis)], -1, 1))
            result['post_opening_palm_tilt_range_rad'] = float(np.ptp(angles))
    if 'opening_palm_path_efficiency' in names:
        result['opening_palm_path_efficiency'] = path_efficiency(
            times, palm, start, complete, config.palm_path_min_travel_m)
    if 'opening_palm_vertical_velocity_mean' in names:
        if complete <= start:
            raise ValueError('손바닥 수직 평균 속도는 개방 시간이 양수여야 합니다.')
        result['opening_palm_vertical_velocity_mean'] = float((position(complete)[2] - position(start)[2]) / (complete - start))
    if 'post_opening_palm_horizontal_displacement_m' in names:
        end = complete + config.post_opening_window_seconds
        if end > times[-1] + 1e-9:
            raise ValueError('손바닥 수평 순변위의 관찰 구간 전체가 에피소드 안에 있어야 합니다.')
        result['post_opening_palm_horizontal_displacement_m'] = float(np.linalg.norm((position(end) - position(complete))[:2]))
    onset_names = {'palm_motion_onset_detected', 'palm_motion_onset_relative_to_opening_complete_s'}
    if onset_names & set(names):
        delay = motion_onset(times, palm, start, complete, config)
        result['palm_motion_onset_detected'] = float(delay is not None)
        result['palm_motion_onset_relative_to_opening_complete_s'] = 0.0 if delay is None else delay
    return result

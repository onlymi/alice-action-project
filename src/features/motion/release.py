"""개방 순간의 부위별 움직임·손목 자세·손가락 완료 상태."""
from dataclasses import replace

import numpy as np

from ..episode import load_episode
from ..opening.events import calculate_opening_progress
from ..kinematics import window_segments

POST_WRIST_CHANGE_PREFIX = 'post_opening_wrist_angle_change__'
LEGACY_POST_WRIST_CHANGE_PREFIX = 'post_opening_wrist_angle_change_025s__'
POST_WRIST_CHANGE_PREFIXES = (POST_WRIST_CHANGE_PREFIX, LEGACY_POST_WRIST_CHANGE_PREFIX)


def release_features(path, config, opening_config, velocity_config,
                     opening_episode, start, complete, names):
    """새 특징만 계산합니다. 이름의 부위는 post_velocity_group과 독립적입니다."""
    result = {}
    wrist_prefixes = ('opening_start_wrist_position__', 'opening_complete_wrist_position__')
    change_names = [name for name in names if name.startswith(POST_WRIST_CHANGE_PREFIXES)]
    for group in ('wrist', 'arm'):
        speed_name = f'opening_{group}_speed'
        peak_name = f'post_opening_peak_{group}_speed'
        position_names = [n for n in names if n.startswith(wrist_prefixes)] if group == 'wrist' else []
        iqr_name = f'opening_{group}_speed_iqr'
        use_iqr = iqr_name in names
        joint_changes = change_names if group == 'wrist' else []
        if not ({speed_name, peak_name} & set(names) or position_names or use_iqr or joint_changes):
            continue
        group_config = replace(velocity_config, post_velocity_group=group)
        episode = load_episode(path, group_config)
        times = episode.timestamps
        positions = episode.get_positions(group_config.velocity_columns)
        if speed_name in names or use_iqr:
            v, w = window_segments(times, positions, start, complete)
            speed = np.abs(v)
            if speed_name in names:
                result[speed_name] = float(np.average(speed, axis=0, weights=w).mean())
            if use_iqr:
                q25, q75 = np.percentile(speed, [25, 75], axis=0)
                result[iqr_name] = float((q75 - q25).mean())
        if peak_name in names:
            seconds = config.post_opening_peak_window_seconds
            if seconds is None:
                raise ValueError('직후 최대 속력에는 post_opening_peak_window_seconds를 지정하세요.')
            v, _ = window_segments(times, positions, complete, complete + seconds)
            result[peak_name] = float(np.abs(v).max())
        for name in position_names:
            prefix = next(p for p in wrist_prefixes if name.startswith(p))
            suffix = name.removeprefix(prefix)
            if suffix not in group_config.wrist_joint_suffixes:
                raise ValueError(f'{name}: 설정된 wrist_joint_suffixes에 없는 손목 관절입니다.')
            time = start if prefix == wrist_prefixes[0] else complete
            # 검출 시각은 샘플 시각이며, 입력 source가 다를 경우에도 동일 시각을 사용합니다.
            result[name] = float(np.interp(time, times, positions[:, group_config.wrist_joint_suffixes.index(suffix)]))
        for name in joint_changes:
            _, suffix = name.split('__', 1)
            seconds = (0.25 if name.startswith(LEGACY_POST_WRIST_CHANGE_PREFIX)
                       else config.post_opening_wrist_angle_change_window_seconds)
            end = complete + seconds
            if end > times[-1] + 1e-9:
                raise ValueError(f'손목 각도 변화에는 개방 완료 후 {seconds:g}초의 기록이 필요합니다.')
            if suffix not in group_config.wrist_joint_suffixes:
                raise ValueError(f'{name}: 설정된 wrist_joint_suffixes에 없는 손목 관절입니다.')
            angles = positions[:, group_config.wrist_joint_suffixes.index(suffix)]
            start_angle, end_angle = np.interp([complete, end], times, angles)
            result[name] = float(end_angle - start_angle)
    prefix = 'opening_complete_finger_progress__'
    progress_names = [n for n in names if n.startswith(prefix)]
    if progress_names:
        suffixes = opening_config.finger_joint_suffixes
        progress = calculate_opening_progress(
            opening_episode.get_positions(opening_config.finger_columns), opening_config)
        for name in progress_names:
            suffix = name.removeprefix(prefix)
            if suffix not in suffixes:
                raise ValueError(f'{name}: 설정된 finger_joint_suffixes에 없는 손가락 관절입니다.')
            result[name] = float(np.interp(complete, opening_episode.timestamps, progress[:, suffixes.index(suffix)]))
    return result


def is_release_feature(name):
    return name in {'opening_wrist_speed', 'opening_arm_speed',
                    'opening_wrist_speed_iqr', 'opening_arm_speed_iqr',
                    'post_opening_peak_wrist_speed', 'post_opening_peak_arm_speed'} or name.startswith((
                        'opening_start_wrist_position__', 'opening_complete_wrist_position__',
                        'opening_complete_finger_progress__', *POST_WRIST_CHANGE_PREFIXES))

"""몸통 기준 공간 위치·이동 속력과 개방 방향 손가락 진행속도."""
from dataclasses import replace
import numpy as np
from robot.joints import ARM_SUFFIXES, WRIST_SUFFIXES, load_joint_info
from robot.kinematics import forward_positions
from .episode import load_episode
from .extended import window_segments

SPATIAL_NAMES = {'opening_start_elbow_height_m','opening_start_wrist_height_m',
                 'opening_complete_wrist_height_m','opening_wrist_height_change_m',
                 'opening_elbow_linear_speed_m_s','opening_wrist_linear_speed_m_s'}
FINGER_RATE_PREFIX = 'opening_mean_finger_progress_rate__'
FOUR_FINGER_RATE = 'opening_mean_four_finger_progress_rate'
THUMB_RATE_DIFFERENCE = 'opening_thumb_minus_four_finger_progress_rate'
FOUR_FINGERS = ('hand_index', 'hand_middle', 'hand_pinky', 'hand_ring')
THUMB = 'hand_thumb_p'


def is_spatial_feature(name):
    return (name in SPATIAL_NAMES or name in {FOUR_FINGER_RATE, THUMB_RATE_DIFFERENCE}
            or name.startswith(FINGER_RATE_PREFIX))


def spatial_features(path, config, opening_config, velocity_config, start, complete, names):
    result = {}
    if set(names) & SPATIAL_NAMES:
        if config.position_unit != 'rad':
            raise ValueError('순기구학 특징은 position_unit=rad가 필요합니다.')
        # FK 경로는 관절 집계 선택과 독립적이며 모든 어깨·팔꿈치·손목 값을 요구합니다.
        fk_config = replace(velocity_config, arm_joint_suffixes=ARM_SUFFIXES,
                            wrist_joint_suffixes=WRIST_SUFFIXES, post_velocity_group='wrist_and_arm')
        episode = load_episode(path, fk_config)
        values = {f'{config.side}_{j}': episode.get_positions((fk_config.column_name(j),))[:,0]
                  for j in ARM_SUFFIXES+WRIST_SUFFIXES}
        joints = load_joint_info()
        for point,joint_suffix in [('elbow','el_p'),('wrist','wr_y')]:
            height = f'opening_start_{point}_height_m'
            speed = f'opening_{point}_linear_speed_m_s'
            complete_height = 'opening_complete_wrist_height_m'
            height_change = 'opening_wrist_height_change_m'
            point_names = {height, speed}
            if point == 'wrist':
                point_names.update((complete_height, height_change))
            if not (point_names & set(names)):
                continue
            target = joints[f'{config.side}_{joint_suffix}'].child_link
            xyz = forward_positions(values,target,reference_link='torso_link')
            if height in names:
                result[height] = float(np.interp(start,episode.timestamps,xyz[:,2]))
            if point == 'wrist' and {complete_height, height_change} & set(names):
                end_z = float(np.interp(complete, episode.timestamps, xyz[:, 2]))
                if complete_height in names:
                    result[complete_height] = end_z
                if height_change in names:
                    start_z = float(np.interp(start, episode.timestamps, xyz[:, 2]))
                    result[height_change] = end_z - start_z
            if speed in names:
                v,w = window_segments(episode.timestamps,xyz,start,complete)
                result[speed] = float(np.average(np.linalg.norm(v,axis=1),weights=w))
    rate_names = [name for name in names if name.startswith(FINGER_RATE_PREFIX)]
    use_mean = FOUR_FINGER_RATE in names
    use_difference = THUMB_RATE_DIFFERENCE in names
    if rate_names or use_mean or use_difference:
        if complete <= start:
            raise ValueError('개방 진행속도는 개방 시작~완료 시간이 양수여야 합니다.')
        selected = [name.removeprefix(FINGER_RATE_PREFIX) for name in rate_names]
        allowed = {'hand_index','hand_middle','hand_pinky','hand_ring','hand_thumb_p','hand_thumb_y'}
        if set(selected)-allowed:
            raise ValueError('지원하지 않는 개방 진행속도 손가락 관절입니다.')
        required = list(selected)
        if use_mean or use_difference:
            required.extend(FOUR_FINGERS)
        if use_difference:
            required.append(THUMB)
        # 개방 검출용 손가락은 변경하지 않습니다. 추가 관절은 측정·보정 확인에만 사용합니다.
        measured = replace(opening_config, finger_joint_suffixes=tuple(dict.fromkeys(
            (*opening_config.finger_joint_suffixes, *required))))
        measured.validate_opening_calibration()
        closed,opened = measured.opening_reference_positions()
        episode = load_episode(path,measured)
        rates = {}
        for suffix in dict.fromkeys(required):
            q = episode.get_positions((measured.column_name(suffix),))[:,0]
            delta = np.interp(complete,episode.timestamps,q)-np.interp(start,episode.timestamps,q)
            rates[suffix] = float(delta/(opened[suffix]-closed[suffix])/(complete-start))
        result.update({name: rates[suffix] for name, suffix in zip(rate_names, selected)})
        if use_mean or use_difference:
            mean_rate = sum(rates[suffix] for suffix in FOUR_FINGERS) / len(FOUR_FINGERS)
            if use_mean:
                result[FOUR_FINGER_RATE] = mean_rate
            if use_difference:
                result[THUMB_RATE_DIFFERENCE] = rates[THUMB] - mean_rate
    return result

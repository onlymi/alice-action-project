"""초 단위 코사인 보간 잡음. 관절별 action/state에 동일한 변형을 적용합니다."""
import numpy as np

def smooth_noise(times, joints, config, rng):
    times = np.asarray(times, dtype=float)
    if len(times) < 2 or not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
        raise ValueError('증강 timestamp는 유한하고 증가해야 합니다.')
    relative = times - times[0]
    spacing = config.knot_spacing_seconds
    knots = rng.uniform(-config.amplitude_rad, config.amplitude_rad,
                        (int(np.ceil(relative[-1] / spacing)) + 2, joints))
    index = np.floor(relative / spacing).astype(int)
    blend = (1 - np.cos(np.pi * (relative / spacing - index))) / 2
    return knots[index] * (1 - blend[:, None]) + knots[index + 1] * blend[:, None]

def augment_frame(frame, feature_config, config, rng):
    if feature_config.position_unit != 'rad':
        raise ValueError('부드러운 잡음 증강은 position_unit=rad 데이터에만 적용합니다.')
    result = frame.copy()
    suffixes = feature_config.wrist_joint_suffixes + feature_config.arm_joint_suffixes
    if set(suffixes) & set(feature_config.finger_joint_suffixes):
        raise ValueError('손목·팔 관절과 손가락 관절 설정이 겹칩니다.')
    if config.include_fingers:
        suffixes += feature_config.finger_joint_suffixes
    noise = smooth_noise(frame[feature_config.timestamp_column].to_numpy() *
                         feature_config.timestamp_scale_to_seconds, len(suffixes), config, rng)
    for j, suffix in enumerate(suffixes):
        for source in ('action', 'state'):
            column = f'{source}.{feature_config.side}_{suffix}'
            if column not in result:
                raise ValueError(f'증강에 필요한 컬럼이 없습니다: {column}')
            result[column] = frame[column].to_numpy() + noise[:, j]
    return result

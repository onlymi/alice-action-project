"""부드러운 잡음 또는 프레임 독립 잡음. 관절별 action/state에는 동일 변형."""
import numpy as np

from .time_warp import warp_frame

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

def jitter_noise(times, joints, config, rng):
    """프레임·관절별 독립 U(-amplitude_rad, +amplitude_rad) 잡음."""
    times = np.asarray(times, dtype=float)
    if times.ndim != 1 or len(times) < 2 or not np.isfinite(times).all() or np.any(np.diff(times) <= 0):
        raise ValueError('증강 timestamp는 유한하고 증가해야 합니다.')
    return rng.uniform(-config.amplitude_rad, config.amplitude_rad, (len(times), joints))


def augment_frame(frame, feature_config, config, rng, used_plans=None):
    if config.method == 'local_time_warp':
        return warp_frame(frame, feature_config, config, rng, used_plans)
    if feature_config.position_unit != 'rad':
        raise ValueError('관절 잡음 증강은 position_unit=rad 데이터에만 적용합니다.')
    result = frame.copy()
    suffixes = feature_config.wrist_joint_suffixes + feature_config.arm_joint_suffixes
    if set(suffixes) & set(feature_config.finger_joint_suffixes):
        raise ValueError('손목·팔 관절과 손가락 관절 설정이 겹칩니다.')
    if config.include_fingers:
        suffixes += feature_config.finger_joint_suffixes
    noise_function = jitter_noise if config.method == "jittering" else smooth_noise
    timestamp = feature_config.timestamp_column
    if timestamp not in frame:
        raise ValueError(f'증강에 필요한 시간 컬럼이 없습니다: {timestamp}')
    times = frame[timestamp].to_numpy(dtype=float) * feature_config.timestamp_scale_to_seconds
    noise = noise_function(times, len(suffixes), config, rng)
    for j, suffix in enumerate(suffixes):
        for source in ('action', 'state'):
            canonical = f'{source}.{feature_config.side}_{suffix}'
            column = feature_config.column_mapping.get(canonical, canonical)
            if column not in result:
                raise ValueError(f'증강에 필요한 컬럼이 없습니다: {column}')
            values = frame[column].to_numpy(dtype=float)
            if not np.isfinite(values).all():
                raise ValueError(f'증강 관절값에 NaN 또는 무한대가 있습니다: {column}')
            result[column] = values + noise[:, j]
    return result

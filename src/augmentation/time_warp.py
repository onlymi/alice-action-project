"""Local time warping on irregularly sampled joint trajectories."""
import numpy as np


def time_steps(times, max_gap_seconds=None):
    steps = np.diff(times)
    if (times.ndim != 1 or len(times) < 2 or not np.isfinite(times).all()
            or not np.isfinite(steps).all() or np.any(steps <= 0)):
        raise ValueError('Timestamp must be finite and strictly increasing.')
    if max_gap_seconds is not None and np.any(steps > max_gap_seconds):
        raise ValueError('Timestamp gap exceeds max_gap_seconds.')
    return steps


def kinematics(times, positions):
    """Differentiate on the supplied clock, returning velocity, acceleration and jerk."""
    time_steps(times)
    derivatives = []
    for _ in range(3):
        positions = np.gradient(positions, times, axis=0, edge_order=2 if len(times) > 2 else 1)
        if not np.isfinite(positions).all():
            raise ValueError('Nonfinite derivative on the supplied timestamp grid.')
        derivatives.append(positions)
    return derivatives


def quintic(p0, p1, v0, v1, a0, a1, h):
    """Ascending coefficients in normalized time u=(t-t0)/h."""
    c0, c1, c2 = p0, h * v0, (0.5 * h * h) * a0
    dp = p1 - (c0 + c1 + c2)
    dv = h * v1 - (c1 + 2 * c2)
    da = h * h * a1 - 2 * c2
    return np.stack((c0, c1, c2, 10 * dp - 4 * dv + da / 2,
                     -15 * dp + 7 * dv - da, 6 * dp - 3 * dv + da / 2))


def warp_frame(frame, feature_config, config, rng, used_plans=None):
    timestamp = feature_config.timestamp_column
    if timestamp not in frame:
        raise ValueError(f'Missing timestamp column: {timestamp}')
    raw = frame[timestamp].to_numpy(dtype=float)
    scale = feature_config.timestamp_scale_to_seconds
    times = (raw - raw[0]) * scale if len(raw) else raw
    steps = time_steps(times, config.max_gap_seconds)
    low, high = config.warp_segments_range
    if low > len(steps):
        raise ValueError('Episode has fewer intervals than warp_segments_range requires.')
    from math import comb

    high = min(high, len(steps))
    row_low, row_high = config.warp_rows_range
    capacity = sum(comb(len(steps), size) * (row_high - row_low + 1) ** size
                   for size in range(low, high + 1))
    if used_plans is not None and len(used_plans) >= capacity:
        raise ValueError('No distinct local time warp insertion plans remain.')
    # A bounded retry reports exhaustion explicitly rather than silently duplicating a copy.
    for attempt in range(10000):
        count = rng.integers(low, high + 1)
        edges = sorted(rng.choice(len(steps), count, replace=False))
        inserted = rng.integers(row_low, row_high + 1, size=count)
        plan = tuple((int(edge), int(n)) for edge, n in zip(edges, inserted))
        if used_plans is None or plan not in used_plans:
            break
    else:
        raise ValueError('Could not draw a distinct insertion plan after 10000 attempts.')
    if used_plans is not None:
        used_plans.add(plan)

    mapping = feature_config.column_mapping
    wrist_arm = feature_config.wrist_joint_suffixes + feature_config.arm_joint_suffixes
    suffixes = wrist_arm + feature_config.finger_joint_suffixes
    required = [mapping.get(name, name) for source in ('action', 'state') for suffix in suffixes
                for name in [f'{source}.{feature_config.side}_{suffix}']]
    missing = set(required) - set(frame.columns)
    if missing:
        raise ValueError(f'Missing joint columns: {sorted(missing)}')
    # Include every joint channel present under either hand, including mapped channels.
    mapped = {value for key, value in mapping.items() if key.startswith(
        ('action.l_', 'action.r_', 'state.l_', 'state.r_'))}
    columns = [c for c in frame if c in mapped or c.startswith(
        ('action.l_', 'action.r_', 'state.l_', 'state.r_'))]
    positions = frame[columns].to_numpy(dtype=float)
    if not np.isfinite(positions).all():
        raise ValueError('Joint positions must be finite.')
    velocity, acceleration, original_jerk = kinematics(times, positions)

    repeats = np.ones(len(frame), dtype=int)
    repeats[edges] += inserted
    originals = np.r_[0, np.cumsum(repeats[:-1])]
    result = frame.iloc[np.repeat(np.arange(len(frame)), repeats)].reset_index(drop=True)
    values = result[columns].to_numpy(dtype=float, copy=True)
    shift = np.zeros(len(frame))
    overshoot = []
    for edge, n in zip(edges, inserted):
        h = steps[edge]
        coefficients = quintic(positions[edge], positions[edge + 1],
                               velocity[edge], velocity[edge + 1],
                               acceleration[edge], acceleration[edge + 1], h)
        samples = np.polynomial.polynomial.polyval(
            np.arange(1, n + 1) / (n + 1), coefficients).T
        start = originals[edge]
        values[start+1:start+n+1] = samples
        shift[edge+1] = n * h
        lower, upper = np.sort(positions[edge:edge+2], axis=0)
        overshoot.append(float(np.max(np.maximum(0, np.maximum(lower - samples, samples - upper)))))
    warped = raw + np.cumsum(shift) / scale
    output_times = warped[np.repeat(np.arange(len(frame)), repeats)]
    for edge, n in zip(edges, inserted):
        start = originals[edge]
        output_times[start+1:start+n+1] = warped[edge] + np.arange(1, n+1) * (steps[edge] / scale)
    expected = np.repeat(steps, repeats[:-1])
    actual = time_steps((output_times - output_times[0]) * scale)
    if not np.allclose(actual, expected, rtol=1e-7, atol=0):
        raise ValueError('Timestamp precision cannot represent the requested intervals.')
    if not np.isfinite(values).all():
        raise ValueError('Interpolation produced nonfinite joint positions.')
    result[timestamp] = output_times
    for index, column in enumerate(columns):
        result[column] = values[:, index]
    after = kinematics((output_times - output_times[0]) * scale, values)
    result.attrs['local_time_warp'] = [
        {'original_edge': int(edge), 'inserted_rows': int(n),
         'max_sample_overshoot': excess,
         'boundary_max_abs_delta': dict(zip(('velocity', 'acceleration', 'jerk'), (
             float(np.max(np.abs(new[originals[edge:edge+2]] - old[edge:edge+2])))
             for new, old in zip(after, (velocity, acceleration, original_jerk)))))}
        for edge, n, excess in zip(edges, inserted, overshoot)
    ]
    result.attrs['duration_increase_seconds'] = float(sum(steps[edge] * n for edge, n in plan))
    result.attrs['plan_attempt'] = attempt
    return result


def plot_comparison(original, augmented, timestamp, scale, column):
    """Return a comparison figure for one joint on each frame's actual clock."""
    from matplotlib.figure import Figure

    figure = Figure(figsize=(10, 9), layout='constrained')
    axes = figure.subplots(4, 1, sharex=True)
    for label, frame in (('original', original), ('warped', augmented)):
        raw = frame[timestamp].to_numpy(dtype=float)
        times = (raw - raw[0]) * scale
        position = frame[column].to_numpy(dtype=float)
        for axis, values in zip(axes, (position, *kinematics(times, position))):
            axis.plot(times, values, label=label)
    for axis, label in zip(axes, ('Position', 'Velocity', 'Acceleration', 'Jerk')):
        axis.set_ylabel(label)
        axis.legend()
    axes[-1].set_xlabel('Time (s)')
    return figure

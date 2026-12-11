"""학습에 쓰는 개방 검출 결과와 경계 주변 샘플을 저장합니다."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pandas as pd

from .config import FeatureConfig
from .episode import load_episode, resolve_episode_hand
from .events import calculate_opening_progress, detect_opening, resolve_opening_config
from .thumb import first_held_completion


def finger_crossings(times, progress, event, config):
    """같은 개방 동작에서 손가락별 최초 통과와 유지 완료를 기록합니다."""
    start = event.start_time
    complete = event.complete_time
    for suffix, values in zip(config.finger_joint_suffixes, progress.T):
        onset = first_complete = held = None
        if start is not None:
            first = times.searchsorted(start)
            stop = len(times) if complete is None else times.searchsorted(complete, side="right")
            crossed = np.flatnonzero(values[first:stop] > config.opening_start_ratio)
            if crossed.size:
                onset_index = first + int(crossed[0])
                onset = float(times[onset_index])
                reached = np.flatnonzero(values[onset_index:stop] >= config.opening_complete_ratio)
                if reached.size:
                    complete_index = onset_index + int(reached[0])
                    first_complete = float(times[complete_index])
                    held_stop = len(times) if complete is None else (
                        times.searchsorted(complete + config.opening_hold_seconds - 1e-9) + 1
                    )
                    try:
                        held = first_held_completion(times[complete_index:held_stop],
                                                     values[complete_index:held_stop],
                                                     config.opening_complete_ratio,
                                                     config.opening_hold_seconds)
                    except ValueError:
                        pass
        yield {
            "finger": suffix,
            "onset_s": onset,
            "first_complete_s": first_complete,
            "held_complete_s": held,
            "onset_delay_from_common_start_s": None if onset is None or start is None else onset - start,
            "first_opening_duration_s": None if onset is None or first_complete is None else first_complete - onset,
            "delay_from_first_to_held_s": None if first_complete is None or held is None else held - first_complete,
        }


def wrist_changes(path, event, config):
    """개방 중과 완료 직후의 손목 관절각 차이를 부호와 함께 반환합니다."""
    start, complete = event.start_time, event.complete_time
    if start is None or complete is None:
        return []
    wrist_config = replace(config, post_velocity_group="wrist")
    episode = load_episode(path, wrist_config)
    times = episode.timestamps
    seconds = config.post_opening_wrist_angle_change_window_seconds
    end = complete + seconds
    rows = []
    for suffix, values in zip(config.wrist_joint_suffixes, episode.get_positions(wrist_config.wrist_columns).T):
        start_angle, complete_angle = np.interp([start, complete], times, values)
        end_angle = np.interp(end, times, values) if end <= times[-1] + 1e-9 else None
        rows.append({
            "joint": suffix,
            "post_window_seconds": seconds,
            "start_angle": start_angle, "complete_angle": complete_angle, "post_angle": end_angle,
            "during_change": complete_angle - start_angle,
            "post_change": None if end_angle is None else end_angle - complete_angle,
        })
    return rows


def save_opening_diagnostics(manifests, config: FeatureConfig, output_dir: Path) -> None:
    """원본 에피소드별 검출 상태와 경계 전후 0.25초 진행도를 기록합니다."""
    source_config = replace(config, source="state") if config.source == "both" else config
    radius = 0.25
    events = []
    samples = []
    crossings = []
    wrists = []
    references = []
    for split, manifest in manifests.items():
        for path, label in manifest[["path", "label"]].itertuples(index=False, name=None):
            identity = {"split": split, "path": path, "label": label}
            row = {**identity, "opening_source": source_config.source, "status": "input_error",
                   "opening_start_s": None, "opening_complete_s": None,
                   "opening_duration_s": None, "error": ""}
            events.append(row)
            try:
                opening_config = resolve_episode_hand(Path(path), source_config)
                row["working_hand"] = opening_config.hand
                episode = load_episode(Path(path), opening_config)
                times = episode.timestamps
                positions = episode.get_positions(opening_config.finger_columns)
                resolved = resolve_opening_config(opening_config, positions, times)
                event = detect_opening(times, positions, resolved)
                progress = calculate_opening_progress(positions, resolved)
                closed_refs, open_refs = resolved.opening_reference_positions()
                references.extend({**identity, "opening_source": resolved.source, "finger": suffix,
                                   "closed_position": closed_refs[suffix],
                                   "open_position": open_refs[suffix]}
                                  for suffix in resolved.finger_joint_suffixes)
            except (ValueError, OSError, FloatingPointError) as error:
                row["error"] = str(error)
                continue

            start, complete = event.start_time, event.complete_time
            row.update(status=event.status, opening_start_s=start, opening_complete_s=complete)
            if start is not None and complete is not None:
                row["opening_duration_s"] = complete - start
            details = {**identity, "opening_source": opening_config.source, "status": event.status}
            crossings.extend({**details, **values}
                             for values in finger_crossings(times, progress, event, opening_config))
            try:
                wrists.extend({**details, "position_unit": opening_config.position_unit, **values}
                              for values in wrist_changes(Path(path), event, opening_config))
            except (ValueError, OSError) as error:
                row["wrist_diagnostic_error"] = str(error)
            for boundary, timestamp in (("start", start), ("complete", complete)):
                if timestamp is None:
                    continue
                # 인덱스는 CSV 헤더를 제외한 0부터 시작하는 행 번호입니다.
                first = times.searchsorted(timestamp - radius - 1e-9)
                last = times.searchsorted(timestamp + radius + 1e-9, side="right")
                for index in range(first, last):
                    samples.append({
                        **identity, "boundary": boundary, "sample_index": index,
                        "timestamp_s": times[index], "relative_to_boundary_s": times[index] - timestamp,
                        **dict(zip(opening_config.finger_joint_suffixes, progress[index])),
                    })
    pd.DataFrame(references).to_csv(output_dir / "opening_reference_positions.csv", index=False)
    pd.DataFrame(events).to_csv(output_dir / "opening_events.csv", index=False)
    sample_columns = ["split", "path", "label", "boundary", "sample_index", "timestamp_s",
                      "relative_to_boundary_s", *source_config.finger_joint_suffixes]
    pd.DataFrame(samples, columns=sample_columns).to_csv(
        output_dir / "opening_progress_samples.csv", index=False,
    )
    shared_columns = ["split", "path", "label", "opening_source", "status"]
    pd.DataFrame(crossings, columns=[
        *shared_columns, "finger", "onset_s", "first_complete_s", "held_complete_s",
        "onset_delay_from_common_start_s", "first_opening_duration_s", "delay_from_first_to_held_s",
    ]).to_csv(output_dir / "opening_finger_crossings.csv", index=False)
    pd.DataFrame(wrists, columns=[
        *shared_columns, "position_unit", "joint", "post_window_seconds", "start_angle", "complete_angle", "post_angle",
        "during_change", "post_change",
    ]).to_csv(output_dir / "opening_wrist_angle_changes.csv", index=False)

"""학습에 쓰는 개방 검출 결과와 경계 주변 샘플을 저장합니다."""

from dataclasses import replace
from pathlib import Path

import pandas as pd

from .config import FeatureConfig
from .episode import load_episode
from .events import calculate_opening_progress, detect_opening


def save_opening_diagnostics(manifests, config: FeatureConfig, output_dir: Path) -> None:
    """원본 에피소드별 검출 상태와 경계 전후 0.25초 진행도를 기록합니다."""
    opening_config = replace(config, source="state") if config.source == "both" else config
    radius = 0.25
    events = []
    samples = []
    for split, manifest in manifests.items():
        for path, label in manifest[["path", "label"]].itertuples(index=False, name=None):
            identity = {"split": split, "path": path, "label": label}
            row = {**identity, "opening_source": opening_config.source, "status": "input_error",
                   "opening_start_s": None, "opening_complete_s": None,
                   "opening_duration_s": None, "error": ""}
            events.append(row)
            try:
                episode = load_episode(Path(path), opening_config)
                times = episode.timestamps
                positions = episode.get_positions(opening_config.finger_columns)
                event = detect_opening(times, positions, opening_config)
                progress = calculate_opening_progress(positions, opening_config)
            except (ValueError, OSError, FloatingPointError) as error:
                row["error"] = str(error)
                continue

            start, complete = event.start_time, event.complete_time
            row.update(status=event.status, opening_start_s=start, opening_complete_s=complete)
            if start is not None and complete is not None:
                row["opening_duration_s"] = complete - start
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
    pd.DataFrame(events).to_csv(output_dir / "opening_events.csv", index=False)
    sample_columns = ["split", "path", "label", "boundary", "sample_index", "timestamp_s",
                      "relative_to_boundary_s", *opening_config.finger_joint_suffixes]
    pd.DataFrame(samples, columns=sample_columns).to_csv(
        output_dir / "opening_progress_samples.csv", index=False,
    )

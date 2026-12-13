from dataclasses import dataclass, replace
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd

from .config import FeatureConfig
from experiment.paths import resolve_episode_path
from robot.joints import validate_joint_positions
from working_hand import select_working_hand


def read_joint_frame(path: Path, config: FeatureConfig) -> pd.DataFrame:
    """CSV를 메모리에서 공통 관절 이름으로 변환합니다. 원본은 변경하지 않습니다."""
    df = pd.read_csv(resolve_episode_path(path))
    rename = {}
    for canonical, original in config.column_mapping.items():
        if original == canonical or original not in df:
            continue
        if canonical in df:
            raise ValueError(f'{path}: 컬럼 매핑이 기존 컬럼과 충돌합니다: {canonical}')
        rename[original] = canonical
    return df.rename(columns=rename)

def resolve_episode_hand(path: Path, config: FeatureConfig, *, frame: pd.DataFrame | None = None) -> FeatureConfig:
    """고정 손 설정을 보존하고 자동 설정은 원본 state에서 판정합니다."""
    if config.hand != "auto":
        return config
    if frame is None:
        frame = read_joint_frame(path, config)
    try:
        selection = select_working_hand(frame)
    except ValueError as exc:
        raise ValueError(f"{path}: {exc}") from exc
    return replace(config, hand=selection.hand)


@dataclass(frozen=True)
class Episode:
    path: Path

    # 첫 기록을 0초로 맞춘 시간 배열: (T,)
    timestamps: np.ndarray

    # 관절 위치 배열: (T, J)
    positions: np.ndarray

    # positions의 열 순서
    joint_columns: tuple[str, ...]

    @property
    def n_frames(self) -> int:
        return len(self.timestamps)

    @property
    def duration_seconds(self) -> float:
        return float(self.timestamps[-1] - self.timestamps[0])

    def get_positions(
        self,
        columns: Sequence[str],
    ) -> np.ndarray:
        """지정한 관절들을 요청한 순서로 반환합니다: (T, J)."""
        if not columns:
            raise ValueError("관절을 하나 이상 지정해야 합니다.")

        column_indices = {
            name: index
            for index, name in enumerate(self.joint_columns)
        }

        missing = [
            name
            for name in columns
            if name not in column_indices
        ]

        if missing:
            raise ValueError(
                f"{self.path}: 읽지 않은 관절 컬럼입니다: {missing}"
            )

        indices = [
            column_indices[name]
            for name in columns
        ]

        return self.positions[:, indices]


def load_episode(
    path: Path,
    config: FeatureConfig,
) -> Episode:
    """CSV 하나를 읽고 시간·관절값을 검사합니다."""
    path = resolve_episode_path(path)

    if not path.is_file():
        raise FileNotFoundError(path)

    df = read_joint_frame(path, config)

    if len(df) < 2:
        raise ValueError(
            f"{path}: 최소 2개 시점이 필요합니다."
        )

    # 하나의 파일에 여러 에피소드가 섞였는지 확인합니다.
    if "episode_index" in df.columns:
        episode_ids = np.asarray(df["episode_index"])

        if np.asarray(pd.isna(episode_ids)).any() or len(pd.unique(episode_ids)) != 1:
            raise ValueError(
                f"{path}: episode_index가 누락되었거나 "
                "여러 에피소드가 섞여 있습니다."
            )

    joint_columns = config.required_columns
    required = (
        config.timestamp_column,
        *joint_columns,
    )

    missing = [
        column
        for column in required
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{path}: 필요한 컬럼이 없습니다: {missing}"
        )

    try:
        timestamps = np.asarray(pd.to_numeric(
            df[config.timestamp_column],
            errors="raise",
        ), dtype=np.float64)

        positions = (
            df[list(joint_columns)]
            .apply(pd.to_numeric, errors="raise")
            .to_numpy(dtype=np.float64)
        )

    except (ValueError, TypeError) as error:
        raise ValueError(
            f"{path}: 시간 또는 관절값에 숫자가 아닌 값이 있습니다."
        ) from error

    if not np.isfinite(timestamps).all():
        raise ValueError(
            f"{path}: timestamp에 NaN 또는 무한대가 있습니다."
        )

    if not np.isfinite(positions).all():
        raise ValueError(
            f"{path}: 관절값에 NaN 또는 무한대가 있습니다."
        )

    if config.validate_urdf_limits:
        try:
            validate_joint_positions(
                positions, joint_columns, position_unit=config.position_unit,
                finger_mapping_confirmed=config.finger_mapping_confirmed,
                tolerance=config.joint_limit_tolerance_rad,
            )
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc

    # 시간 단위를 초로 변환합니다.
    timestamps = (
        timestamps * config.timestamp_scale_to_seconds
    )

    if not np.isfinite(timestamps).all():
        raise ValueError(
            f"{path}: 시간 단위 변환 후 비정상 값이 발생했습니다."
        )

    # 시간 차이는 유지하면서 시작 시각을 0초로 맞춥니다.
    timestamps = timestamps - timestamps[0]

    time_differences = np.diff(timestamps)

    if not np.isfinite(time_differences).all():
        raise ValueError(
            f"{path}: 시간 간격 계산 결과가 비정상입니다."
        )

    if np.any(time_differences <= 0):
        raise ValueError(
            f"{path}: timestamp는 중복 없이 증가해야 합니다. "
            "시간 역행 또는 중복 기록을 확인하세요."
        )

    return Episode(
        path=path,
        timestamps=timestamps,
        positions=positions,
        joint_columns=joint_columns,
    )
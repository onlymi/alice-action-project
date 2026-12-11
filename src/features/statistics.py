"""통계 특징의 학습·저장 모델 평가 공통 구현."""

from pathlib import Path

import numpy as np

from robot.joints import validate_joint_positions
from .config import FeatureConfig
from .episode import read_joint_frame, resolve_episode_hand


def statistical_features(path: Path, config: FeatureConfig, columns: tuple[str, ...]) -> dict[str, float]:
    """저장된 입력 열 순서로 통계를 계산합니다."""
    df = read_joint_frame(path, config)
    selected = resolve_episode_hand(path, config, frame=df)
    physical_columns = tuple(column.replace(".working_", f".{selected.side}_")
                             if ".working_" in column else column for column in columns)

    missing = [
        column
        for column in physical_columns
        if column not in df.columns
    ]

    if missing:
        raise ValueError(
            f"{path}: 관절 컬럼이 없습니다: {missing}"
        )

    if len(df) < 2:
        raise ValueError(
            f"{path}: 최소 2개 시점이 필요합니다."
        )

    try:
        q = df[
            list(physical_columns)
        ].to_numpy(dtype=np.float64)

    except (TypeError, ValueError) as error:
        raise ValueError(
            f"{path}: 관절값은 숫자여야 합니다."
        ) from error

    if not np.isfinite(q).all():
        raise ValueError(
            f"{path}: 관절값에 NaN 또는 무한대가 있습니다."
        )

    if config.validate_urdf_limits:
        validate_joint_positions(
            q, physical_columns, position_unit=config.position_unit,
            finger_mapping_confirmed=config.finger_mapping_confirmed,
            tolerance=config.joint_limit_tolerance_rad,
        )

    statistics = {
        "mean": q.mean(axis=0),
        "std": q.std(axis=0, ddof=0),
        "min": q.min(axis=0),
        "max": q.max(axis=0),
    }

    features: dict[str, float] = {}

    for statistic, values in statistics.items():
        for column, value in zip(
            columns,
            values,
        ):
            name = f"{statistic}__{column}"
            features[name] = float(value)

    return features

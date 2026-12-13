"""State 시계열을 이용한 에피소드별 작업 손 선택."""

from dataclasses import dataclass
from typing import Literal

import numpy as np
import pandas as pd


FINGERS = ("hand_index", "hand_middle", "hand_ring", "hand_pinky")


@dataclass(frozen=True)
class HandSelection:
    hand: Literal["left", "right"]
    left_mean_std: float
    right_mean_std: float


def select_working_hand(frame: pd.DataFrame) -> HandSelection:
    """공통 이름으로 매핑된 state 열에서 손별 평균 모집단 표준편차를 비교합니다."""
    columns = [f"state.{side}_{finger}" for side in ("l", "r") for finger in FINGERS]
    missing = [column for column in columns if column not in frame]
    if missing:
        raise ValueError(f"작업 손 판정에 필요한 state 컬럼이 없습니다: {missing}")
    if len(frame) < 2:
        raise ValueError("작업 손 판정에는 최소 2개 시점이 필요합니다.")
    try:
        positions = frame[columns].to_numpy(dtype=float)
    except (TypeError, ValueError) as exc:
        raise ValueError("작업 손 판정의 state 관절값은 숫자여야 합니다.") from exc
    if not np.isfinite(positions).all():
        raise ValueError("작업 손 판정의 state 관절값에 NaN 또는 무한대가 있습니다.")
    with np.errstate(over="ignore", invalid="ignore"):
        std = positions.std(axis=0, ddof=0)
    if not np.isfinite(std).all():
        raise ValueError("작업 손 판정의 표준편차가 유한하지 않습니다.")
    left = float(np.mean(std[:len(FINGERS)]))
    right = float(np.mean(std[len(FINGERS):]))
    if left == right:
        raise ValueError(f"좌우 네 손가락 평균 표준편차가 같아 작업 손을 결정할 수 없습니다: {left:g}")
    return HandSelection("left" if left > right else "right", left, right)

"""Train 전용 시계열 증강 설정. 생략하면 비활성입니다."""
from dataclasses import dataclass
from typing import Literal
import math
from contextlib import contextmanager
from contextvars import ContextVar

_override: ContextVar['AugmentationConfig | None'] = ContextVar('augmentation_override', default=None)

@dataclass(frozen=True)
class AugmentationConfig:
    enabled: bool = False
    save_timeseries: bool = True
    include_fingers: bool = False
    copies_per_original: int = 1
    amplitude_rad: float = 0.005
    knot_spacing_seconds: float = 0.5
    seed: int = 42
    method: Literal["smooth", "jittering", "local_time_warp"] = "smooth"

    warp_segments_range: tuple[int, int] | list[int] = (1, 1)
    warp_rows_range: tuple[int, int] | list[int] = (1, 3)
    max_gap_seconds: float | None = None

    def __post_init__(self):
        for name in ('warp_segments_range', 'warp_rows_range'):
            value = getattr(self, name)
            if (not isinstance(value, (list, tuple)) or len(value) != 2
                    or any(type(n) is not int for n in value) or not 1 <= value[0] <= value[1]):
                raise ValueError(f'augmentation.{name}는 양의 정수 [최소, 최대]여야 합니다.')
            object.__setattr__(self, name, tuple(value))
        if self.method == 'local_time_warp' and self.warp_rows_range[1] > 3:
            raise ValueError('local_time_warp의 추가 행 수는 1~3이어야 합니다.')
        gap = self.max_gap_seconds
        if gap is not None and (type(gap) not in (int, float) or not math.isfinite(gap) or gap <= 0):
            raise ValueError('augmentation.max_gap_seconds는 유한한 양수 또는 null이어야 합니다.')
        if self.method not in ("smooth", "jittering", "local_time_warp"):
            raise ValueError('augmentation.method는 smooth, jittering 또는 local_time_warp이어야 합니다.')
        if type(self.enabled) is not bool:
            raise ValueError('augmentation.enabled는 bool이어야 합니다.')
        if type(self.save_timeseries) is not bool:
            raise ValueError('augmentation.save_timeseries는 bool이어야 합니다.')
        if type(self.include_fingers) is not bool:
            raise ValueError('augmentation.include_fingers는 bool이어야 합니다.')
        if type(self.copies_per_original) is not int or self.copies_per_original < 1:
            raise ValueError('augmentation.copies_per_original은 양의 정수여야 합니다.')
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError('augmentation.seed는 0 이상 정수여야 합니다.')
        for name in ('amplitude_rad', 'knot_spacing_seconds'):
            value = getattr(self, name)
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError(f'augmentation.{name}는 유한한 양수여야 합니다.')

def read_augmentation():
    current = _override.get()
    if current is not None:
        return current
    from experiment.settings import read_settings
    return AugmentationConfig(**read_settings().get('augmentation', {}))


@contextmanager
def augmentation_settings(config):
    """그룹 전용 설정을 예외·중단 시에도 복구합니다."""
    token = _override.set(config)
    try:
        yield
    finally:
        _override.reset(token)

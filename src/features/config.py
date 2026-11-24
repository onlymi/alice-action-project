from dataclasses import dataclass, field
from typing import Literal


# 선택 가능한 추가 특징입니다. FEATURE_NAMES에 필요한 이름을 넣으세요.
EXTENDED_FEATURE_NAMES = (
    "pre_opening_joint_speed",  # 개방 직전 손목·팔 관절의 평균 절댓값 속도
    "post_opening_max_joint_speed",  # 개방 완료 후 손목·팔 관절의 최대 절댓값 속도
    "post_opening_joint_travel",  # 개방 완료 후 관절별 누적 이동량의 평균
    "finger_completion_spread_s",  # 손가락별 개방 완료 시각의 최대 차이(초)
    "opening_progress_reversal",  # 개방 중 다시 닫히는 진행도 감소량의 손가락별 평균
    "pre_opening_still_duration_s",  # 개방 직전 모든 손목·팔 관절이 정지 기준을 유지한 시간(초)
    "post_opening_mean_abs_acceleration",  # 개방 완료 후 손목·팔 관절의 평균 절댓값 가속도
    "post_opening_max_abs_acceleration",  # 개방 완료 후 손목·팔 관절의 최대 절댓값 가속도
    "tracking_error_mae",  # 개방 중 명령(action)과 상태(state)의 평균 절댓값 오차
    "tracking_error_max_abs",  # 개방 중 명령(action)과 상태(state)의 최대 절댓값 오차
    "opening_joint_velocity_std",  # 개방 전후 관절 속도 표준편차의 관절별 평균
)

# 모델 입력에 사용할 특징 순서입니다.
FEATURE_NAMES: tuple[str, ...] = (
    # "opening_duration_s",  # 손가락 개방 시작부터 완료까지 걸린 시간(초)
    # "post_opening_joint_speed",  # 개방 완료 후 선택한 부위의 평균 절댓값 속도
    # 추가 특징은 위 EXTENDED_FEATURE_NAMES에서 골라 넣으세요.
    # "stage_duration_s__approach",  # 접근 단계의 총 소요 시간(초)
    # "stage_duration_s__grasp",  # 잡기 단계의 총 소요 시간(초)
    # "stage_duration_s__lift",  # 들기 단계의 총 소요 시간(초)
    # "stage_duration_s__release",  # 놓기 단계의 총 소요 시간(초)
)


@dataclass(frozen=True)
class FeatureConfig:
    # 실제 사용하는 손으로 변경하세요.
    hand: Literal["left", "right"] = "left"

    # action: 명령 궤적 / state: 기록된 관절 상태
    source: Literal["action", "state"] = "action"

    timestamp_column: str = "timestamp"

    # 원본 timestamp × 이 값 = 초
    # 원본이 초라면 1.0, 밀리초라면 0.001
    timestamp_scale_to_seconds: float = 1.0

    # 관절값 단위를 확인해서 기록하세요.
    position_unit: str = "unconfirmed"

    # 실제 파지에 참여하는 관절만 포함하도록 조정하세요.
    finger_joint_suffixes: tuple[str, ...] = (
        "hand_index",
        "hand_middle",
        "hand_pinky",
        "hand_ring",
        "hand_thumb_y",
        "hand_thumb_p",
    )

    wrist_joint_suffixes: tuple[str, ...] = (
        "wr_y",
        "wr_p",
        "wr_r",
    )

    arm_joint_suffixes: tuple[str, ...] = (
        "sh_p",
        "sh_r",
        "sh_y",
        "el_p",
    )

    # 예시 초기 설정입니다. 실제 기록으로 확인해야 합니다.
    opening_start_ratio: float = 0.1
    opening_complete_ratio: float = 0.9
    opening_hold_seconds: float = 0.1

    pre_opening_window_seconds: float = 0.5
    post_opening_window_seconds: float = 0.5

    # 완료 후 속도를 어느 부위에서 계산할지 지정합니다.
    post_velocity_group: Literal[
        "wrist", "arm", "wrist_and_arm"
    ] = "wrist"

    # 정지 판정: 선택한 모든 손목·팔 관절의 절댓값 속도가 이 값 이하.
    # 관절 위치 단위/초로, 실제 단위를 확인해 지정하세요.
    still_speed_threshold: float | None = None

    # 단계별 시간은 CSV의 명시적 단계 주석을 사용합니다.
    stage_column: str | None = None
    stage_names: tuple[str, ...] = ()

    # 손가락별 닫힘·열림 기준 위치입니다.
    # 키는 "hand_index" 같은 suffix를 사용합니다.
    # 값을 임의로 넣지 않고, 확인 후 입력하세요.
    closed_positions: dict[str, float] = field(default_factory=dict)
    open_positions: dict[str, float] = field(default_factory=dict)

    def __post_init__(self) -> None:
        import math

        for value in (
            self.timestamp_scale_to_seconds, self.opening_hold_seconds,
            self.pre_opening_window_seconds, self.post_opening_window_seconds,
        ):
            if not math.isfinite(value):
                raise ValueError("시간 설정은 유한해야 합니다.")
        if self.still_speed_threshold is not None and (
            not math.isfinite(self.still_speed_threshold)
            or self.still_speed_threshold < 0
        ):
            raise ValueError("정지 속력 기준은 유한한 0 이상 값이어야 합니다.")
        if len(set(self.stage_names)) != len(self.stage_names) or any(
            not isinstance(name, str) or not name.strip() for name in self.stage_names
        ):
            raise ValueError("단계 이름은 비어 있지 않고 중복되지 않아야 합니다.")
        if self.stage_names and not self.stage_column:
            raise ValueError("단계 이름을 사용하려면 stage_column이 필요합니다.")

        if self.hand not in {"left", "right"}:
            raise ValueError("hand는 left 또는 right여야 합니다.")

        if self.source not in {"action", "state"}:
            raise ValueError("source는 action 또는 state여야 합니다.")

        if self.timestamp_scale_to_seconds <= 0:
            raise ValueError("시간 변환 배율은 양수여야 합니다.")

        if not (
            0 <= self.opening_start_ratio
            < self.opening_complete_ratio <= 1
        ):
            raise ValueError(
                "개방 기준은 0 ≤ 시작 < 완료 ≤ 1이어야 합니다."
            )

        if self.opening_hold_seconds <= 0:
            raise ValueError("개방 유지 시간은 양수여야 합니다.")

        if (
            self.pre_opening_window_seconds <= 0
            or self.post_opening_window_seconds <= 0
        ):
            raise ValueError("관찰 구간 길이는 양수여야 합니다.")

        if self.post_velocity_group not in {
            "wrist", "arm", "wrist_and_arm"
        }:
            raise ValueError("잘못된 속도 계산 부위입니다.")

        for group in (
            self.finger_joint_suffixes,
            self.wrist_joint_suffixes,
            self.arm_joint_suffixes,
        ):
            if not group or len(group) != len(set(group)):
                raise ValueError(
                    "관절 목록은 비어 있거나 중복되면 안 됩니다."
                )

    @property
    def side(self) -> str:
        return "l" if self.hand == "left" else "r"

    def column_name(self, suffix: str) -> str:
        """예: hand_index → action.r_hand_index"""
        return f"{self.source}.{self.side}_{suffix}"

    @property
    def finger_columns(self) -> tuple[str, ...]:
        return tuple(
            self.column_name(suffix)
            for suffix in self.finger_joint_suffixes
        )

    @property
    def wrist_columns(self) -> tuple[str, ...]:
        return tuple(
            self.column_name(suffix)
            for suffix in self.wrist_joint_suffixes
        )

    @property
    def arm_columns(self) -> tuple[str, ...]:
        return tuple(
            self.column_name(suffix)
            for suffix in self.arm_joint_suffixes
        )

    @property
    def velocity_columns(self) -> tuple[str, ...]:
        if self.post_velocity_group == "wrist":
            return self.wrist_columns

        if self.post_velocity_group == "arm":
            return self.arm_columns

        return self.wrist_columns + self.arm_columns

    @property
    def required_columns(self) -> tuple[str, ...]:
        """특징 계산에 필요한 관절 컬럼을 중복 없이 반환합니다."""
        return tuple(dict.fromkeys(
            self.finger_columns + self.velocity_columns
        ))

    def validate_opening_calibration(self) -> None:
        """개방 탐지 전에 손가락별 닫힘·열림 기준값을 검사합니다."""
        for suffix in self.finger_joint_suffixes:
            if (
                suffix not in self.closed_positions
                or suffix not in self.open_positions
            ):
                raise ValueError(
                    f"{suffix}: 닫힘·열림 기준값이 필요합니다."
                )

            closed = self.closed_positions[suffix]
            opened = self.open_positions[suffix]

            # NaN·무한대도 함께 차단합니다.
            import math

            if not math.isfinite(closed) or not math.isfinite(opened):
                raise ValueError(
                    f"{suffix}: 기준값은 유한한 숫자여야 합니다."
                )

            if closed == opened:
                raise ValueError(
                    f"{suffix}: 닫힘·열림 기준값이 같습니다."
                )

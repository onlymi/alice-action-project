from dataclasses import dataclass, field, replace
from typing import Literal

from robot.joints import (
    ARM_SUFFIXES, WRIST_SUFFIXES, FINGER_SUFFIXES,
    limit_opening_calibration, validate_joint_positions, JOINT_SUFFIXES,
)


# 모델 입력에 사용할 특징 순서입니다. 사용할 항목의 주석을 해제하세요.
# 기본 선택은 없습니다. 로컬 feature_names에서 선택하세요. 통계 특징은 ["statistics"]로 명시합니다.
FEATURE_NAMES: tuple[str, ...] = (
    # 자동 단계별 특징
    # "approach_tracking_error_std",  # 접근 단계 팔 7관절 action-state L2 오차의 표준편차, rad
    # "grasp_lift_thumb_finger_gap_mean",  # 잡기·들기에서 엄지 2관절 절댓값 평균 − 네 손가락 절댓값 평균, 음수 가능, rad
    # "lift_hand_closure_slope",  # 들기 단계 여섯 손가락 관절 절댓값 평균의 시간 회귀 기울기, rad/s
    # "post_release_palm_angular_speed_max",  # 닫힘 기반 release 후 손바닥 회전 각속력 최대, rad/s
    # "transport_palm_y_velocity_mean",  # carry_right 단계 몸통 기준 손바닥 Y 속도의 평균, m/s

    # 손바닥 자세·이동과 개방 동시성
    # "opening_start_palm_tilt_rad",
    # "opening_palm_tilt_change_rad",
    # "opening_palm_vertical_velocity_mean",
    # "opening_palm_path_efficiency",  # 개방 중 손바닥 순변위 / 누적 이동거리
    # "post_opening_palm_horizontal_displacement_m",
    # "post_opening_palm_tilt_range_rad",  # 개방 완료 후 손바닥 최대 기울기 − 최소 기울기
    # "opening_finger_midpoint_spread_s",
    # "opening_finger_progress_dispersion_mean",  # 개방 중 손가락별 진행도 표준편차의 시간 평균
    # "palm_motion_onset_detected",  # 이동 시작 검출 1, 미검출 0. 상대 시각과 함께 선택
    # "palm_motion_onset_relative_to_opening_complete_s",  # 미검출은 0초로 채움

    # 개방 시작 전
    # "pre_opening_wrist_speed",  # 개방 시작 직전 손목 관절의 평균 절댓값 속력
    # "pre_opening_arm_speed",  # 개방 시작 직전 팔 관절의 평균 절댓값 속력
    # "pre_opening_joint_speed",  # 개방 직전 선택한 부위의 평균 절댓값 속도
    # "pre_opening_mean_finger_speed",  # 설정된 손가락별 평균 속력의 전체 평균
    # "pre_opening_mean_finger_speed__hand_index",  # 개방 시작 직전 검지 평균 절댓값 속력
    # "pre_opening_mean_finger_speed__hand_middle",  # 중지 평균 절댓값 속력
    # "pre_opening_mean_finger_speed__hand_pinky",  # 소지 평균 절댓값 속력
    # "pre_opening_mean_finger_speed__hand_ring",  # 약지 평균 절댓값 속력
    # "pre_opening_mean_finger_speed__hand_thumb_p",  # 엄지 굽힘 관절 평균 절댓값 속력
    # "pre_opening_mean_finger_position__hand_index",  # 개방 시작 직전 검지 평균 관절 위치
    # "pre_opening_mean_finger_position__hand_middle",  # 중지 평균 관절 위치
    # "pre_opening_mean_finger_position__hand_pinky",  # 소지 평균 관절 위치
    # "pre_opening_mean_finger_position__hand_ring",  # 약지 평균 관절 위치
    # "pre_opening_mean_finger_position__hand_thumb_p",  # 엄지 굽힘 관절 평균 위치
    # "pre_opening_still_duration_s",  # 개방 직전 선택한 모든 관절이 정지 기준을 유지한 시간(초)
    # "pre_opening_tracking_error_mae",  # 개방 시작 전 명령 위치와 실제 위치의 평균 절댓값 오차
    # "pre_opening_tracking_error_slope",  # 개방 전 action-state L2 오차의 시간 회귀 기울기
    # "pre_opening_tracking_error_max_abs",  # 개방 시작 전 명령 위치와 실제 위치의 최대 절댓값 오차
    # "pre_opening_low_wrist_motion_duration_s",  # 마지막 낮은 손목 수평 이동 구간의 길이(초)
    # "pre_opening_low_wrist_motion_to_opening_delay_s",  # 해당 구간 종료부터 개방 시작까지의 시간(초)

    # "pre_opening_mean_abs_acceleration__arm",  # 개방 시작 직전 팔의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__arm",  # 개방 시작 직전 팔의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__wrist",  # 개방 시작 직전 손목의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__wrist",  # 개방 시작 직전 손목의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__finger",  # 개방 시작 직전 설정된 손가락 전체의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__finger",  # 개방 시작 직전 설정된 손가락 전체의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__hand_index",  # 개방 시작 직전 검지의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__hand_index",  # 개방 시작 직전 검지의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__hand_middle",  # 개방 시작 직전 중지의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__hand_middle",  # 개방 시작 직전 중지의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__hand_pinky",  # 개방 시작 직전 소지의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__hand_pinky",  # 개방 시작 직전 소지의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__hand_ring",  # 개방 시작 직전 약지의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__hand_ring",  # 개방 시작 직전 약지의 최대 절댓값 각가속도
    # "pre_opening_mean_abs_acceleration__hand_thumb_p",  # 개방 시작 직전 엄지 굽힘의 평균 절댓값 각가속도
    # "pre_opening_max_abs_acceleration__hand_thumb_p",  # 개방 시작 직전 엄지 굽힘의 최대 절댓값 각가속도

    # 개방 시작 시점
    # "opening_start_elbow_height_m",  # 개방 시작 팔꿈치 높이, torso_link Z (m)
    # "opening_start_wrist_height_m",  # 개방 시작 손목 높이, torso_link Z (m)
    # "opening_start_wrist_position__wr_y",  # 개방 시작 손목 wr_y 위치
    # "opening_start_wrist_position__wr_p",  # 개방 시작 손목 wr_p 위치
    # "opening_start_wrist_position__wr_r",  # 개방 시작 손목 wr_r 위치

    # 개방 중 (시작~완료)
    # "opening_duration_s",  # 손가락 개방 시작부터 완료까지 걸린 시간(초)
    # "opening_elbow_linear_speed_m_s",  # 개방 중 팔꿈치 공간 이동 속력 (m/s)
    # "opening_wrist_linear_speed_m_s",  # 개방 중 손목 공간 이동 속력 (m/s)
    # "opening_wrist_height_change_m",  # 개방 완료 높이 - 시작 높이 (m)
    # "opening_mean_finger_progress_rate__hand_index",  # 개방 중 검지 순 개방 진행속도 (1/s)
    # "opening_mean_finger_progress_rate__hand_middle",  # 개방 중 중지 순 개방 진행속도 (1/s)
    # "opening_mean_finger_progress_rate__hand_pinky",  # 개방 중 소지 순 개방 진행속도 (1/s)
    # "opening_mean_finger_progress_rate__hand_ring",  # 개방 중 약지 순 개방 진행속도 (1/s)
    # "opening_mean_four_finger_progress_rate",  # 개방 중 엄지 제외 네 손가락 평균 순 개방 진행속도 (1/s)
    # "opening_thumb_minus_four_finger_progress_rate",  # 엄지 굽힘 순 개방 진행속도에서 네 손가락 평균을 뺀 값 (1/s)
    # "thumb_initial_opening_duration_s",  # 엄지 굽힘 첫 시작 기준 초과~첫 완료 기준 도달 시간 (초)
    # "thumb_opening_max_reversal",  # 개방 중 엄지 굽힘 진행도의 최대 되돌림 (무차원)
    # "thumb_completion_delay_s",  # 엄지 최초 유지 완료 시각−다른 검출 손가락 평균 완료 시각 (초)
    # "opening_mean_finger_progress_rate__hand_thumb_p",  # 개방 중 엄지 굽힘 순 개방 진행속도 (1/s)
    # "opening_mean_finger_progress_rate__hand_thumb_y",  # 개방 중 엄지 회전, 별도 보정값 필요 순 개방 진행속도 (1/s)
    # "opening_wrist_speed",  # 개방 시작~완료 손목 평균 속력
    # "opening_wrist_speed_iqr",  # 개방 중 관절별 손목 속력 IQR의 평균
    # "opening_arm_speed_iqr",  # 개방 중 관절별 팔 속력 IQR의 평균
    # "opening_arm_speed",  # 개방 시작~완료 팔 평균 속력
    # "tracking_error_mae",  # 개방 중 명령(action)과 상태(state)의 평균 절댓값 오차
    # "tracking_error_max_abs",  # 개방 중 명령(action)과 상태(state)의 최대 절댓값 오차
    # "opening_progress_reversal",  # 개방 중 다시 닫히는 진행도 감소량의 손가락별 평균

    # 개방 완료 시점
    # "opening_complete_wrist_height_m",  # 개방 완료 손목 높이, torso_link Z (m)
    # "opening_complete_wrist_position__wr_y",  # 개방 완료 손목 wr_y 위치
    # "opening_complete_wrist_position__wr_p",  # 개방 완료 손목 wr_p 위치
    # "opening_complete_wrist_position__wr_r",  # 개방 완료 손목 wr_r 위치
    # "opening_complete_finger_progress__hand_index",  # 개방 완료 시 해당 손가락의 정규화 진행도
    # "opening_complete_finger_progress__hand_middle",  # 개방 완료 시 해당 손가락의 정규화 진행도
    # "opening_complete_finger_progress__hand_pinky",  # 개방 완료 시 해당 손가락의 정규화 진행도
    # "opening_complete_finger_progress__hand_ring",  # 개방 완료 시 해당 손가락의 정규화 진행도
    # "opening_complete_finger_progress__hand_thumb_p",  # 개방 완료 시 해당 손가락의 정규화 진행도
    # "finger_completion_spread_s",  # 손가락별 개방 완료 시각의 최대 차이(초)

    # 개방 완료 후
    # "post_opening_wrist_angle_change__wr_r",  # 개방 완료 후 설정 구간의 손목 roll 각도 변화
    # "post_opening_wrist_angle_change__wr_y",  # 개방 완료 후 설정 구간의 손목 yaw 각도 변화
    # "post_opening_thumb_max_reversal",  # 개방 완료 후 엄지 굽힘 진행도의 최대 되닫힘 폭
    # "post_opening_wrist_speed",  # 개방 완료 후 손목 3개 관절의 평균 절댓값 속도
    # "post_opening_arm_speed",  # 개방 완료 후 어깨 3개·팔꿈치 1개 관절의 평균 절댓값 속도
    # "post_opening_joint_speed",  # 개방 완료 후 선택한 부위의 평균 절댓값 속도
    # "post_opening_peak_wrist_speed",  # 개방 직후 짧은 구간 손목 최대 속력
    # "post_opening_peak_arm_speed",  # 개방 직후 짧은 구간 팔 최대 속력
    # "post_opening_max_joint_speed",  # 개방 완료 후 선택한 부위의 최대 절댓값 속도
    # "post_opening_joint_travel",  # 개방 완료 후 관절별 누적 이동량의 평균
    # "post_opening_mean_abs_acceleration",  # 개방 완료 후 선택한 부위의 평균 절댓값 가속도
    # "post_opening_max_abs_acceleration",  # 개방 완료 후 선택한 부위의 최대 절댓값 가속도

    # 개방 전후 전체·작업 단계
    # "opening_joint_velocity_std",  # 개방 전후 관절 속도 표준편차의 관절별 평균
    # "stage_duration_s__approach",  # 접근 단계의 총 소요 시간(초)
    # "stage_duration_s__grasp",  # 잡기 단계의 총 소요 시간(초)
    # "stage_duration_s__lift",  # 들기 단계의 총 소요 시간(초)
    # "stage_duration_s__release",  # 놓기 단계의 총 소요 시간(초)
)


@dataclass(frozen=True)
class FeatureConfig:
    # 고정 손 또는 에피소드별 자동 판정.
    hand: Literal["left", "right", "auto"] = "left"

    # action: 명령 궤적 / state: 기록된 관절 상태 / both: 두 입력의 특징을 결합
    source: Literal["action", "state", "both"] = "action"

    timestamp_column: str = "timestamp"

    # 원본 timestamp × 이 값 = 초
    # 원본이 초라면 1.0, 밀리초라면 0.001
    timestamp_scale_to_seconds: float = 1.0

    # 공통 관절 이름 → 원본 CSV 컬럼. 비어 있으면 기존 형식을 사용합니다.
    column_mapping: dict[str, str] = field(default_factory=dict)
    statistics_joint_suffixes: tuple[str, ...] = JOINT_SUFFIXES

    # 관절값 단위를 확인해서 기록하세요.
    position_unit: str = "unconfirmed"

    # 실제 파지에 참여하는 관절만 포함하도록 조정하세요.
    finger_joint_suffixes: tuple[str, ...] = FINGER_SUFFIXES
    wrist_joint_suffixes: tuple[str, ...] = WRIST_SUFFIXES
    arm_joint_suffixes: tuple[str, ...] = ARM_SUFFIXES

    # CSV 단위와 손가락 별칭 대응을 확인한 뒤 범위 검사를 활성화하세요.
    validate_urdf_limits: bool = False
    finger_mapping_confirmed: bool = False
    joint_limit_tolerance_rad: float = 1e-6

    # 기본 manual은 실제 파지 기준값 사용. urdf_limits는 확인한 방향으로 끝점 사용.
    opening_calibration: Literal["manual", "urdf_limits"] = "manual"
    closed_at_upper: dict[str, bool] = field(default_factory=dict)

    # 공통 개방 판정 기준과 관찰 길이입니다. 이 값을 수정하면 모든 실행에 적용됩니다.
    # fixed는 기존 보정, episode_tail는 에피소드의 닫힘 분위수와 종료 자세 기준입니다.
    opening_reference_mode: Literal["fixed", "episode_tail"] = "fixed"
    opening_reference_tail_seconds: float | None = None
    opening_reference_closed_quantile: float | None = None
    opening_event_selection: Literal["first", "last"] = "first"

    # 기존 단계 추정은 보존하고 저주기 입력은 실제 초 기반 방식을 선택합니다.
    phase_segmentation_mode: Literal["legacy_samples", "time_based"] = "legacy_samples"
    phase_smoothing_seconds: float | None = None
    phase_grasp_hold_seconds: float | None = None
    phase_transition_hold_seconds: float | None = None

    opening_start_ratio: float = 0.1
    opening_complete_ratio: float = 0.9
    opening_hold_seconds: float = 0.1

    pre_opening_window_seconds: float = 2
    post_opening_window_seconds: float = 1
    post_release_window_seconds: float = 0.4

    # 개방 전 낮은 손목 움직임 기준. 높이는 torso_link 기준입니다.
    pre_opening_low_wrist_height_threshold_m: float | None = None
    pre_opening_low_wrist_min_horizontal_speed_m_s: float | None = None

    # 직후 최대 속력 전용 구간. 사용할 때 로컬 설정에 명시합니다.
    post_opening_peak_window_seconds: float | None = None
    post_opening_wrist_angle_change_window_seconds: float = 0.25

    # 손바닥 기준 축과 이동 시작 검출 기준은 사용할 때 명시합니다.
    palm_tilt_axis: Literal["x", "y", "z"] | None = None
    palm_motion_speed_threshold_m_s: float | None = None
    palm_motion_hold_seconds: float | None = None
    palm_path_min_travel_m: float | None = None

    # 일반 운동·추종 특징에서 사용할 관절 부위입니다.
    # pre/post_opening_wrist_speed / pre/post_opening_arm_speed는 이름의 부위 사용.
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
        import re
        if not self.statistics_joint_suffixes or len(set(self.statistics_joint_suffixes)) != len(self.statistics_joint_suffixes) or set(self.statistics_joint_suffixes)-set(JOINT_SUFFIXES):
            raise ValueError('statistics_joint_suffixes에는 중복 없는 지원 관절을 선택하세요.')
        if not isinstance(self.column_mapping, dict) or any(
            not isinstance(k, str) or not re.fullmatch(r'(state|action)\.[lr]_[a-z_]+', k)
            or not isinstance(v, str) or not v.strip() for k, v in self.column_mapping.items()
        ) or len(set(self.column_mapping.values())) != len(self.column_mapping):
            raise ValueError('column_mapping은 중복 없는 공통 관절 이름과 실제 CSV 컬럼의 대응이어야 합니다.')

        if self.opening_reference_mode not in ("fixed", "episode_tail"):
            raise ValueError("opening_reference_mode는 fixed 또는 episode_tail여야 합니다.")
        if self.opening_event_selection not in ("first", "last"):
            raise ValueError("opening_event_selection은 first 또는 last여야 합니다.")
        if self.opening_reference_mode == "episode_tail":
            tail, quantile = self.opening_reference_tail_seconds, self.opening_reference_closed_quantile
            if tail is None or not math.isfinite(tail) or tail <= 0:
                raise ValueError("episode_tail에는 양의 opening_reference_tail_seconds가 필요합니다.")
            if quantile is None or not (.5 < quantile < 1):
                raise ValueError("닫힘 분위수는 0.5 초과 1 미만이어야 합니다.")
            if self.opening_calibration != "manual":
                raise ValueError("episode_tail는 manual 보정에서만 사용할 수 있습니다.")
            if any(s not in self.closed_at_upper for s in self.finger_joint_suffixes):
                raise ValueError("episode_tail는 모든 검출 손가락의 closed_at_upper 방향이 필요합니다.")
        if self.phase_segmentation_mode not in ("legacy_samples", "time_based"):
            raise ValueError("phase_segmentation_mode는 legacy_samples 또는 time_based여야 합니다.")
        for key in ("phase_smoothing_seconds", "phase_grasp_hold_seconds", "phase_transition_hold_seconds"):
            value = getattr(self, key)
            if value is not None and (not math.isfinite(value) or value <= 0):
                raise ValueError(f"{key}는 유한한 양수여야 합니다.")
            if self.phase_segmentation_mode == "time_based" and value is None:
                raise ValueError(f"time_based 단계 검출에는 {key} 설정이 필요합니다.")

        if self.palm_tilt_axis not in (None, "x", "y", "z"):
            raise ValueError("palm_tilt_axis는 x, y, z 중 선택하세요.")
        for key in ("palm_motion_speed_threshold_m_s", "palm_motion_hold_seconds",
                    "palm_path_min_travel_m"):
            value = getattr(self, key)
            if value is not None and (not math.isfinite(value) or value <= 0):
                raise ValueError(f"{key}는 유한한 양수여야 합니다.")

        wrist_window = self.post_opening_wrist_angle_change_window_seconds
        if not math.isfinite(wrist_window) or wrist_window <= 0:
            raise ValueError('post_opening_wrist_angle_change_window_seconds는 유한한 양수여야 합니다.')

        if self.post_opening_peak_window_seconds is not None and (
            not math.isfinite(self.post_opening_peak_window_seconds)
            or self.post_opening_peak_window_seconds <= 0
        ):
            raise ValueError('post_opening_peak_window_seconds는 유한한 양수여야 합니다.')

        for value in (
            self.timestamp_scale_to_seconds, self.opening_hold_seconds, self.post_release_window_seconds,
            self.pre_opening_window_seconds, self.post_opening_window_seconds,
        ):
            if not math.isfinite(value):
                raise ValueError("시간 설정은 유한해야 합니다.")
        if self.still_speed_threshold is not None and (
            not math.isfinite(self.still_speed_threshold)
            or self.still_speed_threshold < 0
        ):
            raise ValueError("정지 속력 기준은 유한한 0 이상 값이어야 합니다.")
        height = self.pre_opening_low_wrist_height_threshold_m
        speed = self.pre_opening_low_wrist_min_horizontal_speed_m_s
        if height is not None and not math.isfinite(height):
            raise ValueError("pre_opening_low_wrist_height_threshold_m은 유한해야 합니다.")
        if speed is not None and (not math.isfinite(speed) or speed <= 0):
            raise ValueError("pre_opening_low_wrist_min_horizontal_speed_m_s는 유한한 양수여야 합니다.")
        if len(set(self.stage_names)) != len(self.stage_names) or any(
            not isinstance(name, str) or not name.strip() for name in self.stage_names
        ):
            raise ValueError("단계 이름은 비어 있지 않고 중복되지 않아야 합니다.")
        if self.stage_names and not self.stage_column:
            raise ValueError("단계 이름을 사용하려면 stage_column이 필요합니다.")

        if self.opening_calibration not in {"manual", "urdf_limits"}:
            raise ValueError("잘못된 개방 기준 종류입니다.")
        if not math.isfinite(self.joint_limit_tolerance_rad) or self.joint_limit_tolerance_rad < 0:
            raise ValueError("관절 범위 허용 오차는 유한한 0 이상 값이어야 합니다.")
        if self.validate_urdf_limits and self.position_unit != "rad":
            raise ValueError('URDF 범위 검사는 position_unit="rad" 설정이 필요합니다.')
        if self.opening_calibration == "urdf_limits":
            if self.closed_positions or self.open_positions:
                raise ValueError("URDF 끝점 기준과 수동 기준을 동시에 지정할 수 없습니다.")
            # 값을 객체에 저장하지 않고 필요 시 계산하므로 replace()로 손을 바꿔도 안전합니다.
            if self.hand != "auto":
                self.opening_reference_positions()

        if self.hand not in {"left", "right", "auto"}:
            raise ValueError("hand는 left, right, auto 중 하나여야 합니다.")

        if self.source not in {"action", "state", "both"}:
            raise ValueError("source는 action, state, both 중 하나여야 합니다.")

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
            self.post_release_window_seconds <= 0 or self.pre_opening_window_seconds <= 0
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
        if self.hand == "auto":
            raise ValueError("관절 컬럼을 선택하기 전에 에피소드에서 작업 손을 판정하세요.")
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

    def validate_feature_selection(self, names: tuple[str, ...]) -> None:
        """미검출 보조 특징의 동시 선택과 평균 속력·이동량 중복을 검사합니다."""
        if not names or len(set(names)) != len(names):
            raise ValueError("특징 이름은 비어 있거나 중복되면 안 됩니다.")
        from .inputs import active_motion_feature_names, single_source_motion_feature_names
        selected = set(active_motion_feature_names(names, self.source) if self.source == "both"
                       else single_source_motion_feature_names(names, self.source))
        for prefix in ("", "state__", "action__"):
            pair = {prefix + "palm_motion_onset_detected",
                    prefix + "palm_motion_onset_relative_to_opening_complete_s"}
            if selected & pair and not pair <= selected:
                raise ValueError("손바닥 이동 시작은 같은 source의 palm_motion_onset_detected와 "
                                 "palm_motion_onset_relative_to_opening_complete_s를 함께 선택하세요.")
        if "post_opening_joint_travel" not in names:
            return
        speed_names = {"post_opening_joint_speed"}
        if self.post_velocity_group == "wrist":
            speed_names.add("post_opening_wrist_speed")
        elif self.post_velocity_group == "arm":
            speed_names.add("post_opening_arm_speed")
        if speed_names.intersection(names):
            raise ValueError(
                "같은 부위의 완료 후 평균 속력과 누적 이동량은 "
                "고정 관찰 시간의 배율 관계이므로 둘 중 하나만 선택하세요."
            )

    def opening_reference_positions(self) -> tuple[dict[str, float], dict[str, float]]:
        """실제 파지 기준 또는 명시적으로 선택한 URDF 끝점을 반환합니다."""
        if self.opening_calibration == "urdf_limits":
            if self.hand == "auto":
                raise ValueError("URDF 개방 기준을 읽기 전에 작업 손을 판정하세요.")
            return limit_opening_calibration(
                self.hand, self.finger_joint_suffixes,
                closed_at_upper=self.closed_at_upper, position_unit=self.position_unit,
                finger_mapping_confirmed=self.finger_mapping_confirmed,
            )
        return self.closed_positions, self.open_positions

    def validate_opening_calibration(self) -> None:
        """개방 탐지 전에 손가락별 닫힘·열림 기준값을 검사합니다."""
        if self.hand == "auto":
            for hand in ("left", "right"):
                replace(self, hand=hand).validate_opening_calibration()
            return
        closed_positions, open_positions = self.opening_reference_positions()
        for suffix in self.finger_joint_suffixes:
            if (
                suffix not in closed_positions
                or suffix not in open_positions
            ):
                raise ValueError(
                    f"{suffix}: 닫힘·열림 기준값이 필요합니다."
                )

            closed = closed_positions[suffix]
            opened = open_positions[suffix]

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

        if self.validate_urdf_limits:
            # both 모드의 공통 개방 판정은 state의 관절을 사용합니다.
            columns = (
                tuple(f"state.{self.side}_{suffix}" for suffix in self.finger_joint_suffixes)
                if self.source == "both" else self.finger_columns
            )
            validate_joint_positions(
                [[closed_positions[s] for s in self.finger_joint_suffixes],
                 [open_positions[s] for s in self.finger_joint_suffixes]],
                columns, position_unit=self.position_unit,
                finger_mapping_confirmed=self.finger_mapping_confirmed,
                tolerance=self.joint_limit_tolerance_rad,
            )


# 공통 실행 설정: cv / test / batch-cv가 모두 이 객체를 사용합니다.
# 위 클래스 기본값을 그대로 사용하며, 데이터 고유의 설정만 아래에서 지정합니다.
# 동작 특징을 사용하는 경우 실제 task에 맞게 수정하세요.
# 통계 모드에서는 source와 관절 목록을 사용하며, auto인 경우 작업 손만 집계합니다.
FEATURE_CONFIG = FeatureConfig(
    source="state",
    position_unit="rad",  # CSV 단위를 확인한 뒤 rad로 변경
    # 기본 manual 보정·URDF 검사 비활성 사용: 이 CSV 범위는 URDF와 불일치합니다.
    # episode_000001 영상·state CSV에서 얻은 실험용 기준입니다.
    # thumb_y는 초기 대립 동작·놓은 뒤 회전이 포함되어 개방 완료 조건에서 제외합니다.
    finger_joint_suffixes=(
        "hand_index", "hand_middle", "hand_pinky", "hand_ring", "hand_thumb_p",
    ),
    # URDF의 양의 굽힘·엄지 회전 방향을 바탕으로 한 전체 범위 기준 후보입니다.
    # CSV에서 실제 물병 파지/개방 방향을 검증한 값은 아닙니다.
    # manual 모드에서는 사용하지 않으며, urdf_limits 모드에서만 적용됩니다.
    closed_at_upper={
        "hand_index": True,    # 검지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_middle": True,   # 중지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_pinky": True,    # 소지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_ring": True,     # 약지 proximal: 상한 1.41 rad → 닫힘 후보
        "hand_thumb_y": True,  # 엄지 metacarpal: 상한 1.57 rad, 대립 회전 후보
        "hand_thumb_p": True,  # 엄지 proximal: 상한 1.03 rad → 굽힘 후보
    },

    # 아래 숫자는 관절 자세의 기준값이며 특정 시각을 나타내지 않습니다.
    # 각 에피소드의 시작·완료는 해당 CSV의 관절 변화로 독립적으로 탐지합니다.
    # 기준 출처·구간·한계: docs/analysis/data1_calibration.md
    closed_positions={
        "hand_index": 1.5432607,
        "hand_middle": 1.5707963,
        "hand_pinky": 1.5707963,
        "hand_ring": 1.5707963,
        "hand_thumb_p": 0.9540282,
    },
    open_positions={
        "hand_index": 9.362675e-08,
        "hand_middle": 0.0,
        "hand_pinky": 0.0,
        "hand_ring": 0.0,
        "hand_thumb_p": 0.0,
    },
)


# 로컬 실험 설정을 모든 실행 모드에 공통 적용합니다.
from typing import get_type_hints
from experiment.settings import read_settings, validate_value

_local = read_settings()
if "feature_names" in _local:
    FEATURE_NAMES = _local["feature_names"]
if "feature_config" in _local or _local.get("dataset", {}).get("name") == "combined":
    _hints = get_type_hints(FeatureConfig)
    _overrides = {"hand": "auto"} if _local.get("dataset", {}).get("name") == "combined" else {}
    for _key, _value in _local.get("feature_config", {}).items():
        if _key not in _hints:
            raise ValueError(f"알 수 없는 feature_config 설정: {_key}")
        _overrides[_key] = validate_value(_value, _hints[_key], f"feature_config.{_key}")
    FEATURE_CONFIG = replace(FEATURE_CONFIG, **_overrides)

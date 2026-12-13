"""실험 설정에서 사용할 특징 목록과 계산 조건을 읽습니다."""

from dataclasses import replace
from typing import get_type_hints

from experiment.settings import read_settings, validate_value
from .schema import FeatureConfig as FeatureConfig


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


def _read_feature_settings(default: FeatureConfig) -> tuple[FeatureConfig, tuple[str, ...]]:
    local = read_settings()
    hints = get_type_hints(FeatureConfig)
    overrides = {"hand": "auto"} if local.get("dataset", {}).get("name") == "combined" else {}
    for key, value in local.get("feature_config", {}).items():
        if key not in hints:
            raise ValueError(f"알 수 없는 feature_config 설정: {key}")
        overrides[key] = validate_value(value, hints[key], f"feature_config.{key}")
    return replace(default, **overrides), local.get("feature_names", ())


FEATURE_CONFIG, FEATURE_NAMES = _read_feature_settings(FEATURE_CONFIG)

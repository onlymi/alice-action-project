from pathlib import Path

from .config import FeatureConfig
from .episode import load_episode


def extract_episode_features(
    path: Path,
    config: FeatureConfig,
) -> dict[str, float]:
    # 닫힘·열림 기준값이 준비됐는지 확인
    config.validate_opening_calibration()

    # CSV 읽기
    episode = load_episode(path, config)

    # 개방 탐지에 사용할 데이터
    timestamps = episode.timestamps
    finger_positions = episode.get_positions(
        config.finger_columns
    )

    # 완료 후 속도 계산에 사용할 데이터
    velocity_positions = episode.get_positions(
        config.velocity_columns
    )

    # 여기부터 직접 구현하시면 됩니다.
    #
    # 1. 손가락 개방 진행률 계산
    # 2. 개방 시작·완료 시각 탐지
    # 3. 완료 후 관찰 구간 선택
    # 4. 해당 구간의 평균 절대 관절속도 계산
    #
    # 반환할 키:
    # {
    #     "opening_duration_s": ...,
    #     "post_opening_joint_speed": ...,
    # }

    raise NotImplementedError("동작 특징 추출 로직을 구현해 주세요.")
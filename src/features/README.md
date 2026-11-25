# 특징 추출 패키지

> 실험 설정은 이제 Git에서 제외되는 `experiment.local.json`에서 변경할 수 있습니다. [로컬 실험 설정 사용법](../../docs/local_experiment_config.md)을 먼저 참고하세요. 아래 코드 config 설명은 로컬 파일에서 생략한 항목의 기본값에 해당합니다.

에피소드별 관절 시계열 CSV에서 성공·실패 분류에 사용할 숫자 특징을 계산합니다.
모델 학습 자체는 `training/runner.py`가 담당하며, 분류기 생성·선택은 [models 패키지](../models/README.md)에서 관리합니다.

## 파일별 역할

| 파일 | 역할 | 주요 항목 |
|---|---|---|
| `config.py` | 사용할 특징과 계산 조건을 정의합니다. | `FEATURE_NAMES`: 학습에 사용할 특징 이름과 순서. `FeatureConfig`: 사용 손·입력 종류·관절·시간 단위·개방 기준·관찰 길이·정지 기준·단계 주석 설정 및 검사 |
| `episode.py` | CSV를 읽어 검증한 뒤 시간·관절 배열로 제공합니다. | `load_episode()`: 필수 컬럼, 숫자·유한값, 단일 에피소드, 시간 증가 검사 및 초 단위 변환. `Episode.get_positions()`: 요청한 순서로 관절 배열 선택 |
| `events.py` | 손가락이 열리기 시작하고 완료되는 시점을 찾습니다. | `calculate_opening_progress()`: 닫힘·열림 기준에 따른 진행도. `detect_opening()`: 닫힘 관측 후 첫 완료 개방 탐지. `OpeningEvent`: 시작·완료 시각과 탐지 상태 |
| `kinematics.py` | 관절 위치와 시간으로 속도를 계산하는 공통 수치 함수를 제공합니다. | 배열 검증, 구간별 관절 속도, 시간 가중 평균 절댓값 속도, 관절 간 평균 |
| `extractor.py` | 특징 추출의 진입점으로 데이터 읽기·개방 탐지·계산을 연결합니다. | `extract_episode_features()`: 선택한 특징을 `{특징 이름: 숫자}`로 반환. 기존 개방 시간·완료 후 평균 속도 계산 및 추가 특징 호출 |
| `extended.py` | 개방 전후의 추가 특징을 계산합니다. | 설정한 부위의 직전 속력, 완료 후 최대 속력·이동량·가속도, 손가락 완료 시차, 진행도 되돌림, 정지 유지 시간, 추종 오차, 속도 변동성, 주석 기반 단계별 시간 |
| `__init__.py` | Python 패키지 구성 파일입니다. | 현재 비어 있으며 별도 초기화나 재노출하는 함수가 없습니다. |
| `README.md` | 패키지 구조와 사용 흐름을 설명합니다. | 이 문서 |

## 처리 흐름

1. `training/runner.py`가 `config.py`의 `FEATURE_NAMES`를 읽습니다.
2. 동작 특징을 선택했다면 `extractor.py`를 호출합니다.
3. `episode.py`가 CSV를 읽고 `events.py`가 개방 구간을 찾습니다.
4. `kinematics.py`와 `extended.py`가 선택한 특징을 계산합니다.
5. 반환된 숫자를 `FEATURE_NAMES` 순서로 배열화하여 모델에 전달합니다.

기본 특징은 없으며 `FEATURE_NAMES`가 비어 있으면 실행 전에 안내 후 종료합니다. 통계 특징 104개는 로컬 `feature_names`에서 `["statistics"]`로 명시합니다.
`extract_episode_features()`를 직접 호출하면서 `feature_names`를 생략하면 기존 두 동작 특징을 반환합니다.
추가 계산 파일인 `extended.py`는 별도 특징 선택 목록을 갖지 않습니다.

## 설정할 때 확인할 사항

- 실제 학습 설정인 `features/config.py`의 `FEATURE_CONFIG`에서 손·입력 종류·손가락별 기준값을 지정합니다.
- 일반 운동·추종 특징은 `post_velocity_group`을 따릅니다. `pre_opening_wrist_speed`·`pre_opening_arm_speed`는 개방 시작 직전, `post_opening_wrist_speed`·`post_opening_arm_speed`는 개방 완료 후에 손목과 팔을 각각 독립적으로 계산합니다. 이름으로 지정한 부위는 `post_velocity_group`을 무시합니다.
- 정지 유지 시간에는 `still_speed_threshold`가 필요합니다.
- 단계 시간에는 CSV 단계 주석과 `stage_column`, `stage_names`가 필요합니다. 관절값만으로 작업 단계를 추정하지 않습니다.
- 누락된 데이터, 개방 탐지 실패, 부족한 관찰 구간은 오류로 처리합니다.
- 자세한 특징 이름과 계산 규칙은 [프로젝트 README](../../README.md)를 참고하세요.

## 자동 생성 폴더

`__pycache__/`에는 Python이 실행 속도를 위해 생성한 `.pyc` 캐시가 저장됩니다.
직접 작성하는 소스나 실험 결과가 아니며 수정할 필요가 없습니다.

관절 목록·범위는 [robot 모듈](../robot/README.md)과 연결되어 있습니다.
`validate_urdf_limits`로 범위 검사를 켜고, `opening_calibration`으로 수동 파지 기준 또는 명시적 URDF 끝점 기준을 선택합니다.

## 에피소드마다 다른 동작 시점

분석 영상의 특정 시간대를 다른 에피소드에 적용하지 않습니다.
각 CSV 전체에서 관절값에 따른 닫힘 관측 → 개방 시작 → 완료 유지 조건을 독립적으로 찾습니다.
설정한 전후 관찰 창도 각 에피소드에서 탐지한 시작·완료 시각 기준의 상대 구간입니다.
보정 에피소드의 시간 구간은 자세 기준값을 산출하는 근거일 뿐, 런타임 탐지 구간이 아닙니다.

같은 부위의 완료 후 평균 속력과 누적 이동량은 고정 창 길이의 배율 관계이므로 함께 선택할 수 없습니다.

`pre_opening_mean_finger_position__관절이름`은 개방 시작 직전의 설정한 시간 동안 손가락별 평균 관절 위치를 계산합니다. 경계는 선형 보간하고 시간을 가중해 평균합니다. [설정 예시](../../docs/pre_opening_finger_positions.md)를 참고하세요.

개방 전 손가락 평균 속력은 `pre_opening_mean_finger_speed__관절이름`(손가락별)과 `pre_opening_mean_finger_speed`(설정된 전체 손가락 평균)를 지원합니다. `pre_opening_window_seconds` 동안의 시간 가중 평균 절댓값 속력이며, 위치와 같은 개방 입력을 사용합니다. 상세 설정과 중복 관계는 [프로젝트 README](../../README.md)를 참고하세요.

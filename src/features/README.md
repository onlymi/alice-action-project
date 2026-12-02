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
| `phases.py` | 손바닥 FK 높이·이동과 손 닫힘 신호로 접근·잡기·들기·이동·놓기·후퇴를 추정합니다. | `estimate_phases()` |
| `phase_features.py` | 자동 단계별 추종 오차·손가락·손바닥 특징을 계산합니다. | `phase_features()` |
| `__init__.py` | Python 패키지 구성 파일입니다. | 현재 비어 있으며 별도 초기화나 재노출하는 함수가 없습니다. |
| `README.md` | 패키지 구조와 사용 흐름을 설명합니다. | 이 문서 |

## 처리 흐름

1. `training/runner.py`가 `config.py`의 `FEATURE_NAMES`를 읽습니다.
2. 동작 특징을 선택했다면 `extractor.py`를 호출합니다.
3. `episode.py`가 CSV를 읽고 `events.py`가 개방 구간을 찾습니다.
4. `kinematics.py`와 `extended.py`가 선택한 특징을 계산합니다.
5. 반환된 숫자를 `FEATURE_NAMES` 순서로 배열화하여 모델에 전달합니다.

기본 특징은 없으며 `FEATURE_NAMES`가 비어 있으면 실행 전에 안내 후 종료합니다. 통계 특징은 단일 입력에서 104개, both에서 208개이며 로컬 `feature_names`에서 `["statistics"]`로 명시합니다.
`extract_episode_features()`를 직접 호출하면서 `feature_names`를 생략하면 기존 두 동작 특징을 반환합니다.
추가 계산 파일인 `extended.py`는 별도 특징 선택 목록을 갖지 않습니다.

## 설정할 때 확인할 사항

- `experiment.local.json`의 `feature_config`에서 손·입력 종류·손가락별 기준값을 지정합니다.
- 일반 운동·추종 특징은 `post_velocity_group`을 따릅니다. `pre_opening_wrist_speed`·`pre_opening_arm_speed`는 개방 시작 직전, `post_opening_wrist_speed`·`post_opening_arm_speed`는 개방 완료 후에 손목과 팔을 각각 독립적으로 계산합니다. 이름으로 지정한 부위는 `post_velocity_group`을 무시합니다.
- 정지 유지 시간에는 `still_speed_threshold`가 필요합니다.
- `stage_duration_s__...`에는 CSV 단계 주석과 `stage_column`, `stage_names`가 필요합니다. 아래 자동 단계 특징은 FK와 손 닫힘 신호로 별도로 구간을 추정합니다.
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

`pre_opening_mean_finger_position__관절이름`은 개방 시작 직전의 설정한 시간 동안 손가락별 평균 관절 위치를 계산합니다. 경계는 선형 보간하고 시간을 가중해 평균합니다. [설정 예시](../../docs/feature_guide.md)를 참고하세요.

개방 전 손가락 평균 속력은 `pre_opening_mean_finger_speed__관절이름`(손가락별)과 `pre_opening_mean_finger_speed`(설정된 전체 손가락 평균)를 지원합니다. `pre_opening_window_seconds` 동안의 시간 가중 평균 절댓값 속력이며, 위치와 같은 개방 입력을 사용합니다. 상세 설정과 중복 관계는 [프로젝트 README](../../README.md)를 참고하세요.

## 자동 단계별 특징

사용자가 제공한 단계 추정식을 features/phases.py에 연결했습니다. 손바닥은 URDF의 l_hand/r_hand 고정 관절 끝 링크로 몸통 기준입니다. 손 닫힘은 검지·중지·소지·약지·엄지 회전·엄지 굽힘 관절의 절댓값 평균입니다.

| 특징 | 계산 |
|---|---|
| approach_tracking_error_std | 접근 단계 팔 7관절 action-state L2 오차의 표준편차, rad |
| grasp_lift_thumb_finger_gap_mean | 잡기·들기에서 (엄지 2관절 절댓값 평균) − (네 손가락 절댓값 평균)의 샘플 평균, rad. 엄지 평균이 작으면 음수 |
| lift_hand_closure_slope | 들기 단계 여섯 손가락 관절 절댓값 평균의 시간 회귀 기울기, rad/s |
| post_release_palm_angular_speed_max | 닫힘 기반 release 후 손바닥 회전 각속력 최대, rad/s |
| transport_palm_y_velocity_mean | carry_right 단계 몸통 기준 손바닥 Y 속도의 평균, m/s |

7샘플 이동평균 뒤 닫힘 범위의 55% 상승 통과와 25% 하강 통과로 단계를 추정합니다. 유지 샘플 수는 max(3, 전체 샘플 수 // 80)입니다. 잡기 유지 길이는 max(6, 전체 샘플 수의 4%)이고, 닫힌 동안 높이 최고점으로 들기와 이동을 나눕니다. 최고점에서 2cm 또는 상승 높이의 20% 이상 내려오면서 하강할 때 place를 시작합니다. 닫힘 신호가 거의 없으면 참고 코드의 시간·높이 기반 대체 분할을 사용합니다.

놓은 직후 특징의 release는 원본 닫힘 범위 55% 이상을 관측한 뒤 처음 25% 이하가 된 샘플입니다. 기존 개방 완료와 다른 기준입니다. post_release_window_seconds로 관찰 길이를 정하며 기본 0.4초입니다. 인접 회전행렬의 최단 상대 회전각을 실제 시간 차로 나눈 구간 각속력을 사용합니다. release 이전에 끝나는 간격은 제외하고 관찰 구간과 겹치는 간격만 사용합니다. 샘플 사이 회전은 최단 경로로 가정하므로 한 간격에 π rad를 넘는 실제 회전은 복원할 수 없습니다.

단계 통계는 샘플 동일 가중치입니다. 회귀 기울기는 참고 코드의 프레임당 값에서 초당 값으로 바꿨습니다. 잘못된 timestamp는 30Hz로 치환하지 않고 기존 검증 오류를 사용합니다. 단계 누락·놓기 미검출·관찰 길이 부족도 오류를 냅니다. both에서는 추종 오차를 state 기반 단계에서 한 번 계산하고 다른 특징은 각 입력별로 계산합니다. 기존 CSV stage 라벨은 이 자동 추정에 필요하지 않습니다.

단계 검출의 7샘플 이동평균은 양끝 값을 연장하여 계산합니다. 기록 밖을 0으로 채워 가짜 손 열림이나 높이 변화를 만들지 않습니다. 단계는 휴리스틱 추정이며 영상에서 확정한 접촉 시각이 아닙니다.

## 손바닥 자세·이동과 손가락 중간 개방 시차

`features/palm.py`에서 계산합니다. `t_s`는 공통 개방 시작, `t_c`는 공통 개방 완료입니다. 손바닥은 URDF의 좌/우 hand 관절 child link 원점이며 기존 손바닥 각속력과 동일한 FK 프레임입니다. 몸통 기준 위치 단위는 m, 관절 입력은 rad가 필요합니다.

| 특징 이름 | 계산과 해석 |
|---|---|
| `opening_start_palm_tilt_rad` | `acos(clip((R(t_s) a)·Z, −1, 1))`. 손바닥 로컬 기준 축과 몸통 +Z 사이 각도, 0~π rad |
| `opening_palm_tilt_change_rad` | 완료 기울기 − 시작 기울기, rad. 양수면 기준 축이 +Z에서 더 멀어짐. 특정 roll/pitch 방향을 의미하지 않음 |
| `opening_palm_vertical_velocity_mean` | `(p_z(t_c) − p_z(t_s))/(t_c − t_s)`, m/s. 양수 상승, 음수 하강. 개방 시간이 0이면 오류 |
| `post_opening_palm_horizontal_displacement_m` | `norm(p_xy(t_c + T) − p_xy(t_c))`, m. T는 `post_opening_window_seconds`. 왕복 거리가 아닌 순변위 |
| `opening_finger_midpoint_spread_s` | 검출용 각 손가락 진행도의 첫 0.5 상승 통과 시각 최대 − 최소, 초 |
| `palm_motion_onset_detected` | 이동 시작 검출 시 1, 미검출 시 0. 무차원 |
| `palm_motion_onset_relative_to_opening_complete_s` | 손바닥 이동 시작 − 개방 완료, 초. 음수는 완료 전 이동, 양수는 완료 후 이동. 미검출은 0으로 채움 |

기울기 기준 축은 `palm_tilt_axis`에 `"x"`, `"y"`, `"z"` 중 선택합니다. 선택한 손바닥 프레임의 **양의 로컬 축**이며 기본 선택은 없습니다. URDF의 고정 hand 변환까지 반영합니다. `"z"`는 손바닥 프레임 +Z를 사용한다는 의미이며, 실제 손바닥 법선·물병 축과 같다는 보장은 없습니다. 로봇 시각화와 대조하여 고정하세요. 시작·완료는 실제 샘플 시각이므로 해당 회전행렬을 직접 사용합니다.

50% 통과는 `finger_joint_suffixes`와 기존 열림·닫힘 보정을 사용합니다. 공통 시작 직전 한 샘플부터 공통 완료까지에서 `<0.5 → >=0.5`인 첫 상승 통과를 찾고 두 샘플 사이를 선형 보간합니다. 재닫힘 뒤 재통과는 무시하며 유지 시간은 적용하지 않습니다. 한 손가락이라도 상승 통과를 확인할 수 없으면 오류입니다. 진행도가 시작 샘플에서 크게 뛰면 보간 시각이 공통 시작보다 앞설 수 있습니다. thumb_y는 목록에 넣고 보정한 경우에만 포함됩니다.

이동 시작은 `[t_s − pre_opening_window_seconds, t_c + post_opening_window_seconds]` 전체에서 찾습니다. 샘플 간 FK 공간 속력 `norm(Δp)/Δt`가 `palm_motion_speed_threshold_m_s`를 **초과**한 상태가 `palm_motion_hold_seconds` 이상 연속 지속되는 첫 구간의 시작입니다. 실제 겹침 시간으로 유지 길이를 계산하며 시작 시각은 기록 간격의 왼쪽 경계입니다. 먼저 기준 이하 속력의 구간을 관측해야 합니다. 왼쪽 경계에서 이미 움직이는 경우 해당 진행 중 움직임은 제외하고, 정지 후 다음 움직임을 찾습니다. 미검출은 검출 여부 0과 상대 시각 0으로 반환합니다. 검출 여부와 상대 시각을 **같은 source의 한 쌍으로 반드시 선택**해야 하며 단독 선택은 오류입니다. `(1, 0)`은 완료와 동시 검출, `(0, 0)`은 미검출로 구별합니다. 이때 기준 이하를 관측하지 못한 경우와 지속 조건을 만족한 재이동이 없는 경우는 모두 미검출입니다. 구간 부족, 설정 누락, 잘못된 입력은 그대로 오류이며 미검출로 숨기지 않습니다.

설정 예시입니다. 아래 속력과 유지 시간은 사용법 예시이며 데이터에서 검증된 최적값이 아닙니다.

```json
{
  "feature_names": [
    "opening_start_palm_tilt_rad",
    "opening_palm_tilt_change_rad",
    "opening_palm_vertical_velocity_mean",
    "post_opening_palm_horizontal_displacement_m",
    "opening_finger_midpoint_spread_s",
    "palm_motion_onset_detected",
    "palm_motion_onset_relative_to_opening_complete_s"
  ],
  "feature_config": {
    "palm_tilt_axis": "z",
    "palm_motion_speed_threshold_m_s": 0.03,
    "palm_motion_hold_seconds": 0.1
  }
}
```

기존 로컬 설정의 해당 키에 추가합니다. `experiment.example.json`에는 새 선택값을 null로 남겼습니다. 특징과 모델의 실제 선택은 변경하지 않았습니다. `both`에서는 기존 운동 특징과 동일하게 state/action 별도 열을 만들고 state의 공통 개방 시각을 사용합니다. 50% 통과는 각 입력의 손가락 진행도로 계산합니다. 높이 변화·개방 시간 등 기존 특징과의 중복성은 별도 실험으로 확인해야 합니다.

미검출 처리를 반영하면 원래 손바닥 후보 6개는 입력 열 7개가 됩니다. 현재 G그룹은 공통 특징 10개와 이동 시작 2개로 12개 입력입니다. 검출된 에피소드의 상대 시각 정의는 유지되지만, 기존 모델에 검출 열을 임의 추가할 수는 없으므로 새 입력 구성으로 재학습해야 합니다. 이전 결과 파일은 보존합니다.

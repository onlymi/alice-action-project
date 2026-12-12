# alice-action-project

## 실험 실행

프로젝트 루트에서 `./run <프로필> <실행 방식>`을 사용합니다. 기존
`src/train_baseline.py` 명령과 옵션도 사용할 수 있습니다.

| 프로필 | 로컬 설정 | 입력 CSV |
|---|---|---|
| `default` | `experiment.local.json` | 기본 통합 설정 |
| `data1` | `experiment.data1.local.json` | `data/raw/data1_sim/` |
| `data2` | `experiment.data2.local.json` | `data/raw/data2/` |
| `combined` | `experiment.combined.local.json` | `data/raw/combine/` |

data1 실험은 data2와 같은 열 이름을 쓰는 변환 CSV와 `data/splits_data1_sim/`을 사용합니다.
data1 로컬 파일이 없다면 `experiment.data1.example.json`을 `experiment.data1.local.json`에
복사하고 모델과 특징을 고릅니다. [로컬 설정과 분할 안내](docs/experiment_guide.md)를 참고하세요.

```bash
./run data1 cv
./run data2 cv
./run combined batch-cv
./run combined nested-cv
./run combined test
./run combined saved-test --model-file 경로/model.joblib
```

`cv`는 Development 교차검증입니다. `test`는 Development 전체로 학습한 새 모델을 고정 Test에서
평가하고, `saved-test`는 저장 모델을 Test에서 평가합니다.

## Data1 전체 조합 실험

`src/training/full_factorial/`은 Data1의 특징 그룹 3개, 고정 모델 2개,
증강 조건 10개와 분할 Seed 42·43·44의 전체 조합을 실행합니다. 증강 조건은
증강 없는 기준 1개와 Jittering·Smooth·Local Time Warp 각각의 복제 수 1·3·5입니다.
Seed별 60개, 전체 180개 조건이며 CV는 5-Fold입니다. Seed 42는 기존 분할을 사용하고,
나머지는 별도 분할을 사용합니다.

증강과 학습되는 전처리는 각 Fold의 Train 또는 최종 Development에서만 적용하며,
Valid와 Test는 원본을 사용합니다. 선택된 특징값이 원본과 같은 증강 복제본도 학습에
포함하고 `feature_unchanged`로 기록합니다. 완료 결과와 캐시는 입력 및 결과의 무결성을
확인한 뒤 재사용하며, 일치하지 않으면 중단합니다. 모든 조건의 CV가 완료된 뒤 Test를
진행합니다. 기존 `cv`와 `test` 명령은 별도로 유지됩니다.

설정, 개별·배치 실행 순서와 명령은 [Data1 전체 조합 설계](docs/analysis/data1_full_factorial_design.md)를
참고하세요. 명령은 실제 특징 계산·증강·학습·평가를 수행하므로 실행에는 별도 명시적 허가가
필요합니다. 결과와 로그는 `outputs/data1/full_factorial/`에 저장되며, 종합 및 Seed별
보고서는 그 아래 `reports/`에 있습니다. 기존 결과의 완료 상태와 평가상 제약은 보고서를 확인하세요.

## CX 작업 라우팅

명시적 `Task Routing`을 포함한 자동 분류는 Qwen Planner를 사용합니다. CX는 명시된
작업 수와 Profile 순서를 분류 결과와 대조하고, 허용된 인접 동일 Profile 작업을 병합합니다.
각 단계에 원 요청과 해당 작업 범위를 전달하며, 명시적 분류가 실패하거나 일치하지 않으면
실행을 중단합니다. 상세 설정과 사용법은 [모델 라우팅 안내](docs/codex/model-routing.md)를
참고하세요.

## 증강 CSV 저장

```bash
./augment combined smooth
./augment data2 jittering
```

`./augment`는 선택한 프로필의 Development 원본을 증강해
`data/augmentation/<데이터셋>/<방식>/<실행시각>/`에 CSV와 출처 목록을 저장합니다.
잡음 크기와 복제 수는 로컬 JSON의 `augmentation`에서 설정합니다.
[증강 설정과 저장 형식](src/augmentation/README.md)을 참고하세요.

### 추가 동작 특징 선택

실제 특징 선택은 `experiment.local.json`의 `feature_names`에서 합니다. 아래는 사용 가능한 특징 이름의 예시입니다. 개방 시작 전 → 시작 시점 → 개방 중 → 완료 시점 → 완료 후 순서이며, 전후 전체·작업 단계 특징은 마지막에 모았습니다.
`training/runner.py`가 선택한 특징만 추출합니다. 기본 특징은 없습니다. 선택하지 않으면 안내 후 종료합니다.
동작 특징에는 `features/config.py`의 `FEATURE_CONFIG`에 손가락별 닫힘·열림 기준값이 필요합니다.

```python
FEATURE_NAMES = (
    # 자동 단계별 특징
    "approach_tracking_error_std",  # 접근 단계 팔 7관절 action-state L2 오차의 표준편차, rad
    "grasp_lift_thumb_finger_gap_mean",  # 잡기·들기에서 엄지 2관절 절댓값 평균 - 네 손가락 절댓값 평균, rad
    "lift_hand_closure_slope",  # 들기 단계 여섯 손가락 관절 절댓값 평균의 시간 회귀 기울기, rad/s
    "post_release_palm_angular_speed_max",  # 닫힘 기반 release 후 손바닥 회전 각속력 최대, rad/s
    "transport_palm_y_velocity_mean",  # carry_right 단계 몸통 기준 손바닥 Y 속도의 평균, m/s

    # 개방 시작 전
    "pre_opening_wrist_speed",  # 개방 시작 직전 손목 속력
    "pre_opening_arm_speed",  # 개방 시작 직전 팔 속력
    "pre_opening_joint_speed",  # 개방 직전 선택한 부위의 평균 절댓값 속도
    "pre_opening_mean_finger_speed",  # 개방 직전 설정된 손가락 전체 평균 속력
    "pre_opening_mean_finger_speed__hand_index",  # 개방 직전 검지 평균 속력
    "pre_opening_mean_finger_speed__hand_middle",  # 개방 직전 중지 평균 속력
    "pre_opening_mean_finger_speed__hand_pinky",  # 개방 직전 소지 평균 속력
    "pre_opening_mean_finger_speed__hand_ring",  # 개방 직전 약지 평균 속력
    "pre_opening_mean_finger_speed__hand_thumb_p",  # 개방 직전 엄지 굽힘 평균 속력
    "pre_opening_low_wrist_motion_duration_s",  # 개방 전 마지막 낮은 손목 수평 이동 시간
    "pre_opening_low_wrist_motion_to_opening_delay_s",  # 해당 이동 종료부터 개방 시작까지 걸린 시간
    "pre_opening_mean_finger_position__hand_index",  # 개방 직전 검지 평균 위치
    "pre_opening_mean_finger_position__hand_middle",  # 개방 직전 중지 평균 위치
    "pre_opening_mean_finger_position__hand_pinky",  # 개방 직전 소지 평균 위치
    "pre_opening_mean_finger_position__hand_ring",  # 개방 직전 약지 평균 위치
    "pre_opening_mean_finger_position__hand_thumb_p",  # 개방 직전 엄지 굽힘 관절 평균 위치
    "pre_opening_still_duration_s",  # 개방 직전 선택한 모든 관절이 정지 기준을 유지한 시간(초)
    "pre_opening_tracking_error_mae",  # 개방 시작 전 명령 위치와 실제 위치의 평균 절댓값 오차
    "pre_opening_tracking_error_max_abs",  # 개방 시작 전 명령 위치와 실제 위치의 최대 절댓값 오차

    "pre_opening_mean_abs_acceleration__arm",  # 개방 시작 직전 팔의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__arm",  # 개방 시작 직전 팔의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__wrist",  # 개방 시작 직전 손목의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__wrist",  # 개방 시작 직전 손목의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__finger",  # 개방 시작 직전 설정된 손가락 전체의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__finger",  # 개방 시작 직전 설정된 손가락 전체의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__hand_index",  # 개방 시작 직전 검지의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__hand_index",  # 개방 시작 직전 검지의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__hand_middle",  # 개방 시작 직전 중지의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__hand_middle",  # 개방 시작 직전 중지의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__hand_pinky",  # 개방 시작 직전 소지의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__hand_pinky",  # 개방 시작 직전 소지의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__hand_ring",  # 개방 시작 직전 약지의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__hand_ring",  # 개방 시작 직전 약지의 최대 절댓값 각가속도
    "pre_opening_mean_abs_acceleration__hand_thumb_p",  # 개방 시작 직전 엄지 굽힘의 평균 절댓값 각가속도
    "pre_opening_max_abs_acceleration__hand_thumb_p",  # 개방 시작 직전 엄지 굽힘의 최대 절댓값 각가속도

    # 개방 시작 시점
    "opening_start_elbow_height_m",  # 개방 시작 팔꿈치 높이, torso_link Z (m)
    "opening_start_wrist_height_m",  # 개방 시작 손목 높이, torso_link Z (m)
    "opening_start_wrist_position__wr_y",  # 개방 시작 손목 wr_y 위치
    "opening_start_wrist_position__wr_p",  # 개방 시작 손목 wr_p 위치
    "opening_start_wrist_position__wr_r",  # 개방 시작 손목 wr_r 위치

    # 개방 중 (시작~완료)
    "opening_duration_s",  # 손가락 개방 시작부터 완료까지 걸린 시간(초)
    "opening_elbow_linear_speed_m_s",  # 개방 중 팔꿈치 공간 이동 속력 (m/s)
    "opening_wrist_linear_speed_m_s",  # 개방 중 손목 공간 이동 속력 (m/s)
    "opening_wrist_height_change_m",  # 개방 완료 높이에서 시작 높이를 뺀 값 (m)
    "opening_mean_finger_progress_rate__hand_index",  # 개방 중 검지 순 개방 진행속도 (1/s)
    "opening_mean_finger_progress_rate__hand_middle",  # 개방 중 중지 순 개방 진행속도 (1/s)
    "opening_mean_finger_progress_rate__hand_pinky",  # 개방 중 소지 순 개방 진행속도 (1/s)
    "opening_mean_finger_progress_rate__hand_ring",  # 개방 중 약지 순 개방 진행속도 (1/s)
    "opening_mean_four_finger_progress_rate",  # 개방 중 검지·중지·소지·약지의 평균 순 개방 진행속도 (1/s)
    "opening_thumb_minus_four_finger_progress_rate",  # 개방 중 엄지 굽힘 순 개방 진행속도에서 위 평균을 뺀 값 (1/s)
    "thumb_initial_opening_duration_s",  # 엄지 굽힘 첫 시작 기준 초과~첫 완료 기준 도달 시간 (초)
    "thumb_opening_max_reversal",  # 개방 중 엄지 굽힘 진행도의 최대 되돌림 (무차원)
    "thumb_completion_delay_s",  # 엄지 최초 유지 완료 시각−다른 검출 손가락 평균 완료 시각 (초)
    "opening_mean_finger_progress_rate__hand_thumb_p",  # 개방 중 엄지 굽힘 순 개방 진행속도 (1/s)
    "opening_mean_finger_progress_rate__hand_thumb_y",  # 개방 중 엄지 회전, 별도 보정값 필요 순 개방 진행속도 (1/s)
    "opening_wrist_speed",  # 개방 시작~완료 손목 평균 속력
    "opening_wrist_speed_iqr",  # 개방 중 관절별 손목 속력 IQR의 평균
    "opening_arm_speed_iqr",  # 개방 중 관절별 팔 속력 IQR의 평균
    "opening_arm_speed",  # 개방 시작~완료 팔 평균 속력
    "tracking_error_mae",  # 개방 중 명령(action)과 상태(state)의 평균 절댓값 오차
    "tracking_error_max_abs",  # 개방 중 명령(action)과 상태(state)의 최대 절댓값 오차
    "opening_progress_reversal",  # 개방 중 다시 닫히는 진행도 감소량의 손가락별 평균

    # 개방 완료 시점
    "opening_complete_wrist_position__wr_y",  # 개방 완료 손목 wr_y 위치
    "opening_complete_wrist_position__wr_p",  # 개방 완료 손목 wr_p 위치
    "opening_complete_wrist_position__wr_r",  # 개방 완료 손목 wr_r 위치
    "opening_complete_finger_progress__hand_index",  # 개방 완료 시 해당 손가락의 정규화 진행도
    "opening_complete_wrist_height_m",  # 개방 완료 손목 높이, torso_link Z (m)
    "opening_complete_finger_progress__hand_middle",  # 개방 완료 시 해당 손가락의 정규화 진행도
    "opening_complete_finger_progress__hand_pinky",  # 개방 완료 시 해당 손가락의 정규화 진행도
    "opening_complete_finger_progress__hand_ring",  # 개방 완료 시 해당 손가락의 정규화 진행도
    "opening_complete_finger_progress__hand_thumb_p",  # 개방 완료 시 해당 손가락의 정규화 진행도
    "finger_completion_spread_s",  # 손가락별 개방 완료 시각의 최대 차이(초)

    # 개방 완료 후
    "post_opening_wrist_angle_change__wr_r",  # 완료 후 설정 구간의 손목 roll 각도 변화
    "post_opening_wrist_angle_change__wr_y",  # 완료 후 설정 구간의 손목 yaw 각도 변화
    "post_opening_thumb_max_reversal",  # 개방 완료 후 엄지 굽힘 진행도의 최대 되닫힘 폭
    "post_opening_wrist_speed",  # 개방 완료 후 손목 3개 관절의 평균 절댓값 속도
    "post_opening_arm_speed",  # 개방 완료 후 어깨 3개·팔꿈치 1개 관절의 평균 절댓값 속도
    "post_opening_peak_wrist_speed",  # 개방 직후 짧은 구간 손목 최대 속력
    "post_opening_peak_arm_speed",  # 개방 직후 짧은 구간 팔 최대 속력
    "post_opening_max_joint_speed",  # 개방 완료 후 선택한 부위의 최대 절댓값 속도
    # "post_opening_joint_travel",  # 개방 완료 후 관절별 누적 이동량의 평균
    "post_opening_mean_abs_acceleration",  # 개방 완료 후 선택한 부위의 평균 절댓값 가속도
    "post_opening_max_abs_acceleration",  # 개방 완료 후 선택한 부위의 최대 절댓값 가속도

    # 개방 전후 전체·작업 단계
    "opening_joint_velocity_std",  # 개방 전후 관절 속도 표준편차의 관절별 평균
)
```

| 이름 | 계산 규칙 |
|---|---|
| `pre_opening_wrist_speed` | 손가락이 열리기 시작하기 직전의 설정한 시간 동안, 손목 3개 관절의 시간 가중 평균 절댓값 속력을 관절 간 평균 |
| `pre_opening_arm_speed` | 손가락이 열리기 시작하기 직전의 설정한 시간 동안, 어깨 3개·팔꿈치 1개의 시간 가중 평균 절댓값 속력을 관절 간 평균 |
| `pre_opening_joint_speed` | 손가락이 열리기 시작하기 직전의 설정한 시간 동안 시간 가중 평균 절댓값 속도, 관절 간 평균 |
| `pre_opening_mean_finger_speed` | 같은 구간에서 `finger_joint_suffixes`에 설정된 모든 손가락의 평균 속력을 계산한 뒤 동일 가중치로 평균. 현재 설정은 5개 관절 |
| `pre_opening_mean_finger_speed__관절이름` | 손가락이 열리기 시작하기 직전의 설정한 시간 동안, 지정한 손가락 관절의 시간 가중 평균 절댓값 속력 |
| `pre_opening_mean_finger_position__hand_index` | 개방 시작 직전 설정한 시간 동안 검지 관절 위치의 시간 가중 평균. 위치의 부호 유지 |
| `pre_opening_mean_finger_position__hand_middle` | 개방 시작 직전 설정한 시간 동안 중지 관절 위치의 시간 가중 평균. 위치의 부호 유지 |
| `pre_opening_mean_finger_position__hand_pinky` | 개방 시작 직전 설정한 시간 동안 소지 관절 위치의 시간 가중 평균. 위치의 부호 유지 |
| `pre_opening_mean_finger_position__hand_ring` | 개방 시작 직전 설정한 시간 동안 약지 관절 위치의 시간 가중 평균. 위치의 부호 유지 |
| `pre_opening_mean_finger_position__hand_thumb_p` | 개방 시작 직전 설정한 시간 동안 엄지 굽힘 관절 위치의 시간 가중 평균. 위치의 부호 유지 |
| `pre_opening_still_duration_s` | 시작 직전 모든 관절 속력이 기준 이하인 연속 구간 길이; 에피소드 시작까지 탐색 |
| `tracking_error_mae` / `tracking_error_max_abs` | 개방 시작~완료 샘플에서 같은 관절의 action−state 절댓값 평균 / 최대 |
| `pre_opening_tracking_error_mae` / `pre_opening_tracking_error_max_abs` | 개방 시작 직전 `pre_opening_window_seconds` 동안 같은 관절의 action−state 절댓값 평균 / 최대. 개방 시작 샘플은 제외하며 `post_velocity_group`으로 관절 부위를 선택 |
| `opening_progress_reversal` | 개방 시작~완료 샘플에서 진행도 감소량의 합, 손가락 간 평균 |
| `finger_completion_spread_s` | 시작 이후 손가락별 완료 기준·유지 시간을 처음 충족한 구간 시작 시각의 범위 |
| `post_opening_wrist_speed` | 손가락 개방이 완료된 뒤 설정한 시간 동안 손목 관절 3개의 시간 가중 평균 절댓값 속도를 관절 간 평균 |
| `post_opening_arm_speed` | 손가락 개방이 완료된 뒤 설정한 시간 동안 어깨 3개·팔꿈치 1개의 시간 가중 평균 절댓값 속도를 관절 간 평균 |
| `post_opening_joint_speed` | 손가락 개방이 완료된 뒤 설정한 시간 동안 `post_velocity_group`으로 선택한 부위의 평균 절댓값 속도 |
| `post_opening_max_joint_speed` | 손가락 개방 완료 후 설정한 관찰 구간과 겹치는 각 기록 구간에서, 선택한 모든 관절의 절댓값 속도 중 최댓값 |
| `post_opening_joint_travel` | 손가락 개방이 완료된 뒤 설정한 시간 동안 절댓값 속도×겹침 시간의 합, 관절 간 평균 |
| `post_opening_mean_abs_acceleration` | 구간 속도를 시간 중점에 놓고 차분; 중점 사이 시간으로 가중 평균 후 관절 간 평균 |
| `post_opening_max_abs_acceleration` | 위 가속도의 모든 관절·시간 최대 절댓값 |
| `opening_joint_velocity_std` | 개방 시작보다 설정한 시간만큼 앞선 시점부터 개방 완료보다 설정한 시간만큼 뒤인 시점까지, 관절별 부호 있는 속도의 시간 가중 모집단 표준편차를 계산한 뒤 관절 간 평균 |
| `stage_duration_s__단계이름` | CSV 단계 주석이 해당 이름인 시간 간격의 길이 합; 재시도 구간도 합산 |

일반 운동·추종 특징은 모두 `post_velocity_group` 설정을 따릅니다.
`"wrist"`는 손목 3개, `"arm"`은 어깨 3개·팔꿈치 1개, `"wrist_and_arm"`은 7개 전체입니다.
`pre_opening_wrist_speed`·`pre_opening_arm_speed`와 `post_opening_wrist_speed`·`post_opening_arm_speed`는 일반 설정과 관계없이 이름에 지정한 부위를 각각 계산합니다.
따라서 같은 시점의 손목·팔 특징 두 개를 선택하면 모델 입력도 두 개가 되어 부위별 움직임을 구분할 수 있습니다.
반면 `pre_opening_joint_speed` 또는 `post_opening_joint_speed`를 `wrist_and_arm`으로 계산하면 **7개 관절을 평균한 값 하나**입니다.
기본 관절 구성에서는 통합 평균 = `(3 × 손목 평균 + 4 × 팔 평균) / 7`이며, 두 특징을 따로 쓰는 것과 같지 않습니다.
예를 들어 손목 평균 1, 팔 평균 3이면 별도 입력은 `[1, 3]`, 통합 입력은 약 `[2.143]`입니다.

같은 부위의 고정 관찰 구간에서는 **누적 이동량 = 관찰 시간 × 평균 절댓값 속도**입니다.
`post_opening_joint_speed`와 `post_opening_joint_travel`은 둘 중 하나만 선택하세요.
이동량의 선택 부위가 손목 또는 팔이면 해당 부위의 이름 있는 속력 특징과 함께 선택하는 것도 오류로 처리합니다.
이전 실험에서 이동량은 설정과 달리 7개 전체를 사용했습니다. 수정 후에는 설정을 따르므로 이전 결과와 의미가 달라질 수 있습니다.
실험의 특징 버전을 `motion_v3`로 변경했으며, 이전 결과는 그대로 보관됩니다.
개방 전후의 관찰 시간은 `experiment.local.json`의 `feature_config`에서 지정합니다.

- `pre_opening_window_seconds`: 손가락이 열리기 **시작하기 직전**에 관찰할 시간. 예를 들어 2초이면 개방 시작 2초 전부터 시작 시각까지 계산합니다.
- `post_opening_window_seconds`: 손가락이 열린 상태로 **개방이 완료된 뒤**에 관찰할 시간. 예를 들어 0.5초이면 개방 완료 시각부터 0.5초 뒤까지 계산합니다.

실제로 적용된 시간은 해당 실행의 설정 파일과 로그에서 확인하세요.
관절 위치는 샘플 사이에서 선형으로 변한다고 가정합니다. 위치 단위가 동일한 관절끼리 집계해야 합니다.
가속도 계산에는 개방 완료 후 설정한 관찰 구간 안에 완전히 포함되는 기록 구간이 최소 2개 필요합니다.
실제 관절 단위·샘플링 노이즈에 따라 해석이 달라지므로 단위와 필터링 조건을 확인하세요.

정지 시간을 선택할 때는 `FEATURE_CONFIG`에 `still_speed_threshold`를 지정하세요.
기준 단위는 관절 위치 단위/초이며 임의의 기본 임계값은 사용하지 않습니다.

작업 단계 시간은 관절값만으로 접근·잡기·들기를 추정하지 않습니다.
CSV에 `stage` 같은 단계 주석 컬럼을 추가하고 다음과 같이 설정합니다.

```python
# features/config.py의 FEATURE_CONFIG에 추가
stage_column="stage",
stage_names=("approach", "grasp", "lift", "release"),
# 사용할 특징은 로컬 JSON의 feature_names에서 선택
# "stage_duration_s__approach",  # 접근 단계의 총 소요 시간(초)
# "stage_duration_s__grasp",     # 잡기 단계의 총 소요 시간(초)
# "stage_duration_s__lift",      # 들기 단계의 총 소요 시간(초)
# "stage_duration_s__release",   # 놓기 단계의 총 소요 시간(초)
```

각 행의 단계는 해당 시각부터 다음 행 시각까지 적용됩니다. 마지막 행 이후 시간은 계산하지 않습니다.
요청한 단계가 없거나 주석·관절 데이터가 누락되거나 설정한 시간만큼의 기록이 없으면 오류를 반환합니다.
`action`과 `state`는 같은 시각에 정렬되고 같은 단위여야 하며, 추종 오차에 별도 지연 보정은 적용하지 않습니다.
직접 호출할 때는 `extract_episode_features(path, config, feature_names=(...))`로 선택합니다.
`feature_names`를 생략하면 기존 두 특징을 반환합니다.

검증: `.venv/bin/python -m unittest discover -s tests -v`

### 로봇 관절 사양과 기준값

관절 하한·상한, 속도·effort, 회전축과 mimic 관계는 `src/robot/joints.py`에서 URDF를 읽어 제공합니다.
범위 검사 활성화 및 URDF 끝점 개방 기준 선택 방법은 [robot README](src/robot/README.md)를 참고하세요.
실험 결과에는 `robot_joint_info.json`이 추가되며 최종 모델에도 사양이 저장됩니다.
기본 수동 모드의 파지 기준값은 실제 데이터에서 지정해야 합니다.

### 특징 수별 결과 폴더

선택한 특징 수에 따라 결과를 분리합니다. 특징 수는 실제 모델 입력인 `ACTIVE_FEATURE_NAMES`의 길이입니다.

```text
outputs/data1/baseline/
├── custom/
│   ├── 1_features/
│   │   └── lda/cv_실행시각/
│   └── 2_features/
│       ├── lda/cv_실행시각/
│       └── lda/test_실행시각/
└── statistics/
    └── 104_features/
        └── lda/cv_실행시각/
```

각 실행 폴더에는 기존처럼 로그·지표·예측·특징값 등이 저장됩니다.
같은 개수의 다른 특징 조합도 실행 시각별로 분리되며, 사용한 특징 이름은 로그에서 확인할 수 있습니다.
기존 결과 폴더는 이동하지 않고 이후 실행부터 새 구조를 사용합니다.

### 모델 선택

`src/models/config.py`의 `MODEL_CONFIG.name`을 `lda`, `linear_svm`, `nu_svm`, `rbf_svm`, `decision_tree`, `knn`, `kmeans`, `logistic_regression`, `random_forest`, `extra_trees`, `gaussian_nb`, `gradient_boosting`, `ripper` 중 하나로 설정합니다.
`parameters`로 해당 모델의 하이퍼파라미터를 지정할 수 있습니다. 특징 선택은 기존 `FEATURE_NAMES`를 사용합니다.

```sh
.venv/bin/python src/train_baseline.py cv --model linear_svm
.venv/bin/python src/train_baseline.py cv --model nu_svm
.venv/bin/python src/train_baseline.py cv --model rbf_svm
.venv/bin/python src/train_baseline.py cv --model decision_tree
.venv/bin/python src/train_baseline.py cv --model knn
.venv/bin/python src/train_baseline.py cv --model kmeans
```

`--model`을 생략하면 로컬 설정 파일의 이름·파라미터를 사용하고, 지정하면 해당 모델의 기본 파라미터를 사용합니다.
단독 실행의 기본 모델은 없습니다. 로컬 모델이 없거나 이름이 비어 있으면 “모델을 선택하세요” 안내 후 학습 전에 종료합니다.
결과는 `outputs/data1/baseline/{특징 모드}/{특징 수}_features/{모델명}/{실행 모드}_실행시각/`에 저장됩니다.
실제 모델 설정은 `model_config.json`에 남깁니다.
RIPPER 실행, 로지스틱 회귀의 L1·Elastic Net 설정, 모델별 기본값은 [모델 사용법](src/models/README.md)을 참고하세요.

## 특징 그룹 × 모델 일괄 CV

설정 예시, 부분 실행, 결과 해석, 최종 Test 전환은 [일괄 CV 사용법](docs/experiment_guide.md)을 참고하세요.

기존 `cv`·`test`와 별도로 `batch-cv` 모드를 사용합니다.
`src/comparison/config.py`에서 `FEATURE_GROUPS`에 N개 특징 묶음,
`MODEL_VARIANTS`에 M개 모델 설정을 남기면 N×M개 조합을 실행합니다.
각 조합에서 기존과 동일한 5-fold CV를 수행하며 고정 Test는 사용하지 않습니다.
단일 실행의 `FEATURE_NAMES`·`MODEL_CONFIG`는 변경하지 않습니다.
손·입력 종류·개방 기준·관찰 길이는 기존 `features/config.py`의 `FEATURE_CONFIG`를 공유합니다.

```sh
.venv/bin/python src/train_baseline.py batch-cv
# 일부 그룹과 모델만 선택 (키는 batch_config.py 기준)
.venv/bin/python src/train_baseline.py batch-cv --feature-groups A_arm C_wrist_arm --models lda nu_svm_linear nu_svm_rbf
```

비교 목록에는 기본 선택이 없습니다. A: 팔, B: 손목, C: 손목+팔, D: 개방 시간+손목+팔의 4그룹과
3-NN·5-NN을 각각 포함한 8개 모델 설정으로 총 32개 CV 실험(160개 Fold)을 수행합니다.
ν-SVM은 `ModelConfig(name="nu_svm", parameters={"kernel": "linear"})`와
`parameters={"kernel": "rbf"}`를 독립된 열로 비교합니다.
`linear_svm`(LinearSVC), `rbf_svm`(C-SVC)과 각각 별개입니다.
모델 파라미터도 각 설정의 `parameters`에서 지정할 수 있습니다.
빈 특징 목록·그룹은 오류입니다. 통계 특징 104개는 `["statistics"]`로 명시합니다.

결과는 `outputs/data1/baseline/batch_cv/실행시각/`에 저장됩니다.

- `comparison.md`: 지표별 비교 표, 특징 설명·계산 기준, 모델별 전체 적용 파라미터
- `matrix_지표명.csv`: accuracy, balanced_accuracy, macro_f1, failure_recall 비교 표
- `summary.csv`: 조합별 상태, 오류, Fold 평균·표준편차 및 전체 OOF 지표
- `batch_config.json`: 특징 그룹, 모델별 실제 파라미터, 공통 특징 조건 기록
- `그룹키/모델키/`: 기존 CV 지표·OOF 예측·Fold별 특징 CSV 및 로그

일부 조합이 실패해도 나머지를 실행하고 표에 실패를 표시하며 종료 코드는 1입니다.
완료한 조합마다 표를 갱신합니다. 평균 ± 표준편차와 전체 OOF 지표는 서로 다른 요약입니다.
여러 조합을 비교한 CV 점수는 모델 선택용이며, 최종 설정을 정한 후 기존 `test` 모드로 평가합니다.

## 특징 쌍 산점도

```bash
.venv/bin/python src/plot_feature_scatter.py
```

`experiment.local.json`의 `scatter.group`·`scatter.model`로 선택한 결과의 모든 특징 쌍에 대해 성공·실패 분포와 오분류 강조 PDF를 만듭니다. 기본 선택은 없으며, 누락 시 안내 후 종료합니다.
전체 특징 쌍은 페이지당 6개씩 PDF 두 개에 묶어 저장합니다. 입력 선택, 부분 특징 비교, 결과 파일과 해석은 [산점도 사용법](docs/visualization_guide.md)을 참고하세요.

## K-means 군집 그림

K-means 실행은 각 Fold에 Train·Valid 군집 분할, 군집 중심, 실제 라벨과 오류 그림을 자동 저장합니다.
2·3개 군집 모두 지원합니다. [K-means 시각화 사용법](docs/visualization_guide.md)을 참고하세요.

## 라이브러리 버전 고정

현재 검증 환경은 **Python 3.14.4**입니다. 고정된 라이브러리의 최소 요구 버전에 맞춰
프로젝트 Python 조건은 `>=3.12`입니다. 직접·하위 실행 의존성은 `requirements.txt`와
`pyproject.toml`에 같은 `==` 버전으로 고정했고, 빌드 백엔드 setuptools도 고정했습니다.
Python 자체는 위 파일의 패키지 버전 고정과 별개이므로 같은 환경을 재현하려면 3.14.4를 사용하세요.

```bash
python3.14 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install --no-build-isolation -e .
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s tests -q
```

패키지 버전을 의도적으로 변경할 때는 두 파일을 함께 갱신하고 테스트하세요.

## 개방 직전 손가락 평균 위치: 손가락별 5개

`experiment.local.json`에서 다음과 같이 선택하면 검지·중지·소지·약지·엄지 굽힘 관절의
평균 위치가 각각 하나의 입력이 됩니다. 다섯 손가락을 합친 평균값 하나가 아닙니다.

```json
"feature_names": [
  "pre_opening_mean_finger_position__hand_index",
  "pre_opening_mean_finger_position__hand_middle",
  "pre_opening_mean_finger_position__hand_pinky",
  "pre_opening_mean_finger_position__hand_ring",
  "pre_opening_mean_finger_position__hand_thumb_p"
]
```

관찰 시간은 기존 `feature_config`의 `pre_opening_window_seconds`에서 정합니다.
예를 들어 2이면 **손가락이 열리기 시작하기 2초 전부터 개방 시작 시각까지**의 평균 위치입니다.
기록 사이 위치를 선형으로 보간하고 시간에 대해 적분한 뒤 관찰 시간으로 나눕니다.
위치가 음수이면 부호를 유지하며, 입력 단위가 rad이면 평균 위치의 단위도 rad입니다.
이 값은 **관절의 자세**이며, 손가락 속력·손끝의 공간 좌표·개방 진행률과 다릅니다.

각 특징의 손가락은 `finger_joint_suffixes`에 포함되어 있어야 합니다.
현재 목록은 위 다섯 관절이며 `hand_thumb_y`는 포함하지 않습니다.
`post_velocity_group`과 개방 후 관찰 시간은 손가락 평균 위치 계산에 영향을 주지 않습니다.
개방 시작 이전에 설정한 시간만큼의 기록이 없으면 오류로 처리합니다.

이 조합만 사용하면 모델 입력은 5개입니다. 개방 전 팔·손목 속력 2개와 개방 후 팔·손목 속력 2개를
함께 추가하면 총 9개입니다. 전체 설정 예시는 [손가락 평균 위치 사용법](docs/feature_guide.md)을 참고하세요.



## 개방 직전 손가락 평균 속력: 손가락별 5개 + 전체 평균 1개

관찰 구간은 `feature_config.pre_opening_window_seconds`를 사용합니다.
2초로 설정하면 개방 시작 2초 전부터 시작 시각까지 계산합니다.
손가락 평균 위치와는 별개의 특징이며, **움직임의 방향을 없앤 절댓값 속력**입니다.
위치가 rad이면 속력 단위는 rad/s입니다. 손끝의 공간 이동 속력은 아닙니다.

```text
기록 구간별 속력 = |다음 위치 − 현재 위치| / 시간 차이
손가락별 평균 속력 = Σ(구간 속력 × 관찰 구간과 겹친 시간) / 관찰 시간
전체 평균 속력 = 설정된 손가락별 평균 속력의 산술평균
```

왕복 움직임도 반영하므로, 시작 위치와 끝 위치가 같아도 평균 속력이 0이 되지 않을 수 있습니다.
구간 경계와 겹치는 기록의 일부 시간도 반영하며, 관찰 시간 전체를 확보하지 못하면 오류입니다.
`post_velocity_group`과 개방 후 관찰 시간은 이 특징 계산에 영향을 주지 않습니다.
입력은 `source`와 `hand`를 따르며, 추출 API에서 `opening_source`를 따로 지정하면 해당 손가락 기록을 사용합니다.

손가락별 다섯 값을 사용하려면 `experiment.local.json`에 다음을 넣으세요.

```json
"feature_names": [
  "pre_opening_mean_finger_speed__hand_index",
  "pre_opening_mean_finger_speed__hand_middle",
  "pre_opening_mean_finger_speed__hand_pinky",
  "pre_opening_mean_finger_speed__hand_ring",
  "pre_opening_mean_finger_speed__hand_thumb_p"
]
```

전체 평균 값 하나만 사용하려면:

```json
"feature_names": ["pre_opening_mean_finger_speed"]
```

총 여섯 특징을 모두 지원하므로 필요하면 위 다섯 항목에 전체 평균 이름을 추가할 수도 있습니다.
다만 전체 평균은 같은 다섯 값으로부터 정확히 계산되는 값이므로, 여섯 개를 동시에 넣으면 정보가 중복됩니다.
**손가락별 5개 입력과 전체 평균 1개 입력을 별도 실험으로 비교**하는 편이 해석하기 쉽습니다.
전체 평균은 함께 선택한 개별 특징 목록이 아니라 `finger_joint_suffixes`의 전체 관절을 사용합니다.
현재는 검지·중지·소지·약지·엄지 굽힘 관절 5개이며, 손가락 목록을 바꾸면 평균 대상도 바뀝니다.
이름에 지정한 관절이 그 목록에 없으면 오류로 처리합니다.

단독·batch 모두 같은 이름으로 선택할 수 있으며, 기존 평균 위치·팔·손목 속력과도 함께 사용할 수 있습니다.
현재 로컬 특징 선택은 자동 변경하지 않았습니다.

```bash
.venv/bin/python -m training cv
```

## 개방 순간을 보완하는 특징

기존 평균 속력과 별도로 다음 15개 특징을 선택할 수 있습니다. 기본 특징 목록과 로컬 실험 설정은 자동으로 바뀌지 않습니다.

| 특징 묶음 | 개수 | 계산 기준 |
|---|---:|---|
| `opening_wrist_speed`, `opening_arm_speed` | 2 | 개방 시작~완료의 관절별 시간 가중 평균 절댓값 속력을 부위 내에서 평균 |
| `opening_wrist_speed_iqr`, `opening_arm_speed_iqr` | 2 | 개방 시작~완료와 겹치는 기록 간격에서 해당 부위의 관절별 절댓값 각속력의 75백분위수와 25백분위수 차이를 구한 뒤 관절 간 평균. 각 간격의 가중치는 동일하며, 관절각이 rad이면 단위는 rad/s |
| `opening_start_wrist_position__wr_y/wr_p/wr_r` | 3 | 개방 시작 시점의 손목 관절 각도. 실제 이름은 관절별로 하나씩 지정 |
| `opening_complete_wrist_position__wr_y/wr_p/wr_r` | 3 | 개방 완료 시점의 손목 관절 각도. 부호 유지 |
| `post_opening_peak_wrist_speed`, `post_opening_peak_arm_speed` | 2 | 완료 직후 짧은 구간과 겹치는 기록 구간의 모든 해당 부위 관절 중 최대 절댓값 속력 |
| `opening_complete_finger_progress__관절이름` | 5 | 전체 손가락의 완료 유지 구간 시작 시각에서 손가락별 `(위치−닫힘 기준)/(열림 기준−닫힘 기준)` |

손목 각도는 `wr_y`, `wr_p`, `wr_r`라는 관절 위치이며, 물체나 손의 공간 자세를 직접 계산한 값은 아닙니다.
부위별 새 속력 특징은 `post_velocity_group`과 무관하게 이름의 손목·팔을 사용합니다.
손가락 진행도는 `finger_joint_suffixes`에 설정된 관절만 선택할 수 있으며 0~1로 잘라내지 않습니다.
완료 판정 자체가 모든 손가락이 완료 기준 이상임을 요구하므로, 이 특징의 변별력은 작을 수도 있습니다.

직후 최대 속력은 샘플 사이 차분으로 근사한 최대값입니다. 기존 `post_opening_max_joint_speed`는 기존 완료 후 전체 구간과 선택 부위를 쓰며, 새 특징은 **별도의 짧은 구간**과 **명시한 부위**를 씁니다.
이 특징을 사용할 때는 로컬 `feature_config`에 시간을 반드시 지정하세요. 예를 들어:

```json
"feature_config": {
  "post_opening_peak_window_seconds": 0.2
}
```

위 값은 기존 `feature_config`에 추가할 항목입니다. 기존 `post_opening_window_seconds`의 1초 평균 구간은 유지됩니다.
지정 구간이 원본 에피소드 안에 온전히 없으면 짧게 자르거나 0으로 대체하지 않고 오류를 냅니다.
위치·진행도는 해당 검출 시각의 값을 사용하며 필요한 경우 위치를 선형 보간합니다.

기존 5개를 기준으로 새 묶음을 **하나씩** `feature_names` 또는 `batch.feature_groups`에 추가한 뒤 Development에서 `cv` 또는 `batch-cv`로 비교하세요. 기존 Test를 반복 평가해서 선택하지 않습니다.

```json
"feature_names": [
  "post_opening_wrist_speed",
  "post_opening_arm_speed",
  "pre_opening_arm_speed",
  "pre_opening_mean_finger_speed",
  "tracking_error_mae",
  "opening_wrist_speed",
  "opening_arm_speed"
]
```

```bash
.venv/bin/python src/train_baseline.py cv
```

## Train 전용 부드러운 잡음 증강

설정과 미리보기·CV 실행 방법은 [증강 사용법](src/augmentation/README.md)을 참고하세요.
원본 시계열을 변형해 특징을 재계산하며, Valid·Test는 증강하지 않습니다. 기존 `test` 진입점은 증강 활성화 시 실행을 차단합니다. 위 Data1 전체 조합 전용 경로는 Development 학습 데이터에만 증강을 적용해 Test를 평가합니다.

## 개방 순간의 높이·공간 이동 속력·손가락 진행속도

[새 공간 특징과 개방 진행속도 사용법](docs/feature_guide.md)을 참고하세요.
높이는 URDF 순기구학으로 계산한 **torso_link 기준 상대 Z(m)**이며 바닥 기준 높이가 아닙니다.
팔꿈치·손목의 공간 이동 속력(m/s)은 기존 관절 각속력(rad/s)과 구분합니다.
손가락별 진행속도(1/s)는 엄지 굽힘·회전을 독립 선택하며, 엄지 회전은 실제 닫힘·열림 보정값이 필요합니다.

엄지 굽힘의 `thumb_initial_opening_duration_s`, `thumb_opening_max_reversal`,
`thumb_completion_delay_s`도 사용할 수 있습니다. 각각 초기 기준 도달 시간, 진행도 최대 되돌림,
다른 손가락 평균 대비 최초 유지 완료 시각 차이입니다. 상세 정의와 8개 입력 예시는
[엄지 특징 사용법](docs/feature_guide.md#엄지-초기-열림되돌림상대-완료-시각)에 있습니다.

개방 전 각가속도는 `pre_opening_window_seconds` 구간에서 관절 각속도가 얼마나 빠르게 변하는지를 나타냅니다. 평균 절댓값은 구간 전반의 변화 크기, 최대 절댓값은 가장 큰 변화를 나타냅니다. 관절각이 rad이면 단위는 rad/s²입니다. [계산 기준](docs/feature_guide.md#개방-시작-전-각가속도)

중첩 교차검증은 `.venv/bin/python src/train_baseline.py nested-cv`로 실행합니다. 후보 설정과 결과 파일은 [중첩 CV 사용법](docs/experiment_guide.md)을 참고하세요.

손바닥 기울기·개방 중 수직 속도·개방 후 수평 순변위·손가락 50% 개방 시차·손바닥 이동 시작 상대 시각 특징도 사용할 수 있습니다. 이름과 수식, 축 선택 및 검출 설정은 [특징 설명](src/features/README.md#손바닥-자세이동과-손가락-중간-개방-시차)에 정리했습니다.

손바닥 이동 시작은 `palm_motion_onset_detected`와 `palm_motion_onset_relative_to_opening_complete_s`를 함께 선택합니다. 미검출은 `(0, 0)`, 완료와 동시 검출은 `(1, 0)`으로 구분합니다.

추가 후보 `opening_palm_path_efficiency`, `pre_opening_tracking_error_slope`, `opening_finger_progress_dispersion_mean`, `post_opening_palm_tilt_range_rad`의 수식·부호·거의 정지한 경로 처리는 [특징 README](src/features/README.md)에 정리했습니다. 경로 효율을 선택할 때는 `palm_path_min_travel_m`도 지정하세요.

증강은 `augmentation.method`로 `smooth`와 프레임별 독립 잡음 `jittering`을 선택할 수 있습니다. [증강 사용법](src/augmentation/README.md)에 강도·재현·저장 규칙을 정리했습니다.

새 데이터는 `experiment.data2.local.json`으로 기존 실험과 분리해 사용할 수 있습니다. 입력 매핑·별도 분할·통계 특징 시작 방법은 [data2 사용법](docs/data2_guide.md)에 정리했습니다.

원본은 `data/raw/data1/{fail,success,video}`와 `data/raw/data2/{fail,success,video}`로 분리합니다. [데이터 저장 구조](data/README.md)를 참고하세요.

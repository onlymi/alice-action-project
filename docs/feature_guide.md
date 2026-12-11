# 특징 선택과 계산 기준

특징 이름은 `experiment.local.json`의 단독 `feature_names` 또는 batch 그룹의 `features`에 지정합니다.
실행과 후보 비교는 [실험 가이드](experiment_guide.md), 분포 확인은 [시각화 가이드](visualization_guide.md)를 따릅니다.
전체 선택 목록은 [프로젝트 README](../README.md#추가-동작-특징-선택), 구현 구조는 [features 패키지](../src/features/README.md)를 참고하세요.

## 공통 시간·부위·단위

- 개방 시작은 닫힘을 관측한 뒤 하나 이상의 검출 손가락이 시작 기준을 초과한 샘플입니다.
- 완료는 모든 검출 손가락이 완료 기준 이상으로 유지되기 시작한 샘플입니다. 유지가 끝난 시각과 다릅니다.
- `pre_opening_window_seconds`: 개방 **시작 직전**의 관찰 시간.
- `post_opening_window_seconds`: 개방 **완료 후**의 평균 속력·일반 최대 속력 등 관찰 시간.
- `post_opening_peak_window_seconds`: 부위별 직후 최대 속력 전용 시간. 해당 특징을 사용할 때 지정합니다.
- 이름에 `wrist`·`arm`이 있는 평균/최대 속력은 그 부위를 사용합니다. 일반 `joint` 특징은 `post_velocity_group`을 따릅니다.
- 평균 절댓값 각속력은 구간별 `|Δ관절각|/Δt`를 겹침 시간으로 가중 평균한 후 관절 사이에서 평균합니다. rad/s이며 공간 이동 속력(m/s)과 다릅니다.
- 최대 속력은 관찰 구간의 **모든 관절·시간 중 최대 절댓값**입니다. 관절별 최대의 평균이 아닙니다.
- 관찰 구간 전체가 없거나 공통 개방이 검출되지 않으면 오류를 냅니다. 별도 사건의 미검출은 아래에 명시한 특징별 센티널과 구분합니다.

같은 부위·구간에서는 누적 이동량 = 평균 절댓값 속력 × 관찰 시간입니다. 중복 선택은 금지됩니다.
`post_opening_max_joint_speed`와 부위별 `post_opening_peak_*_speed`도 부위와 시간이 같으면 같은 값이므로 하나만 선택하세요.

## 개방 전 손가락 평균 위치


손가락이 열리기 시작하기 직전의 설정한 시간 동안 각 손가락 관절의 평균 위치를 계산합니다.
`feature_config.pre_opening_window_seconds`가 2이면 개방 시작 2초 전부터 시작 시각까지 사용합니다.
평균은 위치를 시간에 대해 적분한 값을 관찰 시간으로 나눈 **시간 가중 평균**입니다.
기록 사이 위치는 선형으로 변한다고 가정하고 관찰 구간 경계는 보간합니다.
음수 위치를 절댓값으로 바꾸거나 개방 진행률로 정규화하지 않습니다.
단위는 입력 관절 위치와 같으며, 손끝의 공간 좌표나 접촉 여부를 직접 측정하는 특징이 아닙니다.

### 평균 위치 5개를 포함한 입력 예시

`experiment.local.json`의 `feature_names`를 다음과 같이 선택합니다.

```json
"feature_names": [
  "pre_opening_arm_speed",
  "pre_opening_wrist_speed",
  "pre_opening_mean_finger_position__hand_index",
  "pre_opening_mean_finger_position__hand_middle",
  "pre_opening_mean_finger_position__hand_pinky",
  "pre_opening_mean_finger_position__hand_ring",
  "pre_opening_mean_finger_position__hand_thumb_p",
  "post_opening_arm_speed",
  "post_opening_wrist_speed"
]
```

기존 `feature_config`의 다른 설정은 유지하고 `pre_opening_window_seconds`를 2로 지정하세요.
이 예시는 선택 가능한 조합이며 현재 로컬 설정이 이 조합이라는 뜻은 아닙니다.

```bash
.venv/bin/python src/train_baseline.py cv
```

손가락을 각각 넣으므로 총 **9개 입력 특징**이며 단독 결과는 `custom/9_features/모델명/`에 저장됩니다.
모델은 로컬 `model` 항목에서 직접 선택해야 합니다. 위 배열을 `batch.feature_groups`의 원하는
그룹 값으로 넣으면 비교 실행에서도 사용할 수 있습니다. 기존 batch 그룹은 자동 변경하지 않습니다.

### 손가락 선택과 입력 종류

| 특징 끝부분 | 관절 |
|---|---|
| `hand_index` | 검지 |
| `hand_middle` | 중지 |
| `hand_pinky` | 소지 |
| `hand_ring` | 약지 |
| `hand_thumb_p` | 엄지 굽힘 축 |

특징 끝부분은 `finger_joint_suffixes`에 설정된 관절 중에서 선택해야 합니다.
설정에 없는 관절은 조용히 대체하지 않고 오류로 처리합니다.
이 data1 예시는 `hand_thumb_y`를 개방 판정에서 제외합니다. 실제 관절 목록은 선택한 파일의 설정을 확인합니다.

로컬 실행은 `source`와 `hand`에 지정된 입력을 사용합니다.
추출 API에서 개방 입력을 따로 지정한 경우에는 `opening_source`와 같은 손가락 기록을 사용합니다.
`post_velocity_group`은 손가락 평균 위치 계산에 영향을 주지 않습니다.

개방 시작을 찾지 못하거나, 개방 시작 전에 2초의 기록이 확보되지 않으면 오류입니다.
손가락 위치만 선택했을 때는 개방 완료 후 관찰 구간 길이를 확보할 필요가 없습니다.
다만 기존 공통 추출 정책에 따라 개방 완료 자체는 탐지되어야 합니다.

평균 위치가 거의 동일하게 나오는 관절은 이번 데이터에서 분류 정보가 적을 수 있습니다.
실험 결과의 특징 CSV와 모든 특징 쌍 산점도로 분포를 확인하세요.


## 개방 시작 전 각가속도

`pre_opening_mean_abs_acceleration__부위`와 `pre_opening_max_abs_acceleration__부위`를
선택할 수 있습니다. 부위는 `arm`, `wrist`, `finger`(설정된 손가락 전체)
또는 설정된 개별 손가락 이름(예를 들어 `hand_thumb_p`)입니다.

`pre_opening_window_seconds`로 지정한 개방 직전 구간에 완전히 포함되는 기록 간격만
사용합니다. 각 간격의 관절 속도를 중점에 배치하고 인접 속도 차이를 중점 간 시간으로
나눕니다. 평균은 관절별 절댓값을 시간 가중 평균한 뒤 관절끼리 평균합니다.
최대는 해당 관절·시간 전체에서 가장 큰 절댓값입니다. 입력이 rad이면 단위는 rad/s²입니다.
온전한 기록 간격이 두 개 미만이면 계산 오류를 표시합니다.

## 높이·공간 이동 속력·손가락 개방 진행속도

기존 관절 평균 각속력(rad/s)과 별도의 특징입니다. 손목 관절각을 높이로 대체해 해석하지 않습니다.

### 기준 좌표계와 지점

`alice_m1_urdf/alice_m1.urdf`의 joint origin xyz/rpy와 joint axis로 순기구학을 계산합니다.
URDF 변환 순서는 `부모 변환 × origin(translation, Rz·Ry·Rx) × 관절축 회전`입니다.

- 기준: **torso_link**, Z축을 높이 축으로 사용. 몸통 좌표계에서의 상대 높이입니다.
- 팔 지점: `l_el_p` 또는 `r_el_p` 관절 원점(팔꿈치).
- 손목 지점: `l_wr_y` 또는 `r_wr_y` 관절 원점. 손끝이나 물병 중심이 아닙니다.
- 길이 단위 m. 어깨·팔꿈치 관절값은 rad여야 하며 CSV 부호·영점이 URDF 정의와 일치한다는 전제가 있습니다.
- torso 자세·이동은 포함하지 않습니다. 데이터에 몸통 관절이나 외부 기준 정보가 없으므로 바닥·상자 기준 높이는 계산하지 않습니다.
- 음수 높이는 torso 원점 아래라는 의미이며 잘못된 값이라는 뜻은 아닙니다.
- FK는 집계용 `post_velocity_group`과 무관하게 실제 URDF 경로 관절을 사용합니다. FK에서 필요한 값이 없으면 0으로 채우지 않고 오류를 냅니다.

### 특징 이름과 계산식

| 이름 | 계산 |
|---|---|
| `opening_start_elbow_height_m` | 개방 시작 시 팔꿈치 FK 위치의 Z, m |
| `opening_start_wrist_height_m` | 개방 시작 시 손목 FK 위치의 Z, m |
| `opening_complete_wrist_height_m` | 개방 완료 시 손목 FK 위치의 Z, m |
| `opening_wrist_height_change_m` | 완료 높이 − 시작 높이. 양수는 상승, 음수는 하강. 단위 m |
| `post_opening_wrist_angle_change__wr_r` / `post_opening_wrist_angle_change__wr_y` | 개방 완료 후 설정한 시각의 손목 roll / yaw 각도에서 완료 시점 각도를 뺀 값 |
| `pre_opening_low_wrist_motion_duration_s` | 개방 전 기준을 만족한 마지막 연속 손목 수평 이동 구간의 길이, 초 |
| `pre_opening_low_wrist_motion_to_opening_delay_s` | 위 구간 종료부터 개방 시작까지 걸린 시간, 초 |
| `opening_elbow_linear_speed_m_s` | 개방 시작~완료의 팔꿈치 이동거리 합 / 소요 시간, m/s |
| `opening_wrist_linear_speed_m_s` | 개방 시작~완료의 손목 이동거리 합 / 소요 시간, m/s |
| `opening_mean_finger_progress_rate__hand_index` | 검지의 순 개방 진행속도, 1/s |
| `opening_mean_finger_progress_rate__hand_middle` | 중지의 순 개방 진행속도, 1/s |
| `opening_mean_finger_progress_rate__hand_pinky` | 소지의 순 개방 진행속도, 1/s |
| `opening_mean_finger_progress_rate__hand_ring` | 약지의 순 개방 진행속도, 1/s |
| `opening_mean_finger_progress_rate__hand_thumb_p` | 엄지 굽힘의 순 개방 진행속도, 1/s |
| `opening_mean_finger_progress_rate__hand_thumb_y` | 엄지 회전의 순 개방 진행속도, 1/s. 별도 닫힘·열림 보정 필요 |

공간 평균 이동 속력은 프레임별 FK 위치 `p_i`에 대해 다음과 같습니다.

```text
Σ(||p_(i+1) − p_i|| × 해당 기록 구간의 관찰 시간 겹침 비율) / (완료 − 시작)
```

각 기록 구간의 공간 경로를 직선으로 근사합니다. 시작점에서 끝점까지의 변위 크기만 나누는 방식이 아니므로 왕복 이동도 반영됩니다.

손목 각도 변화의 관찰 길이는 `feature_config.post_opening_wrist_angle_change_window_seconds`로 지정합니다. 기본값은 0.25초이며 끝점 각도는 선형 보간합니다. `opening_wrist_angle_changes.csv`에도 같은 설정값이 기록됩니다. 이전 이름 `post_opening_wrist_angle_change_025s__...`는 기존 실행 재현을 위해 0.25초를 사용합니다.

낮은 손목 수평 이동을 계산하려면 `experiment.local.json`의 `feature_config`에서
`pre_opening_low_wrist_height_threshold_m`(몸통 기준 Z 상한, m)과
`pre_opening_low_wrist_min_horizontal_speed_m_s`(최소 XY 속력, m/s)를 숫자로 설정합니다.
관찰 길이는 기존 `pre_opening_window_seconds`를 공유합니다.
각 기록 간격을 관찰 범위에 맞춰 자르고, 겹치는 부분의 중간 시각에서 손목 높이가 기준 이하이며
XY 평균 속력이 기준 이상인지 확인합니다. 두 조건을 연속해서 만족한 마지막 구간을 사용합니다.
해당 구간이 없으면 이동 시간은 `0`, 지연은 미검출 표시값인 `-1`입니다.
구간이 개방 시작까지 이어지면 지연은 `0`입니다.
이 값은 손목 움직임을 요약하므로 상자 접촉 여부나 실제 투입 시간을 판정하는 데에는 영상이 필요합니다.

손가락 진행속도는 다음과 같습니다.

```text
r(t) = (q(t) − q_closed) / (q_open − q_closed)
특징 = [r(완료) − r(시작)] / (완료 − 시작)
```

부호를 유지한 **순 진행속도**입니다. 개방 방향은 양수, 닫힘 방향은 음수이며 왕복 움직임은 상쇄될 수 있습니다.
단위는 rad/s가 아니라 **1/s**입니다. 시간 구간 전체에서 변화율을 평균하면 이 끝점 차분과 같습니다.
기존 `pre_opening_mean_finger_speed`는 개방 전 평균 절댓값 각속력(rad/s)이므로 다른 특징입니다.

개방 시작·완료는 기존 `finger_joint_suffixes`의 검출 기준을 그대로 사용합니다.
엄지 회전을 새 특징으로 선택해도 완료 판정에 자동 추가하지 않습니다.
그 관절의 닫힘·열림 기준은 `feature_config.closed_positions`와 `open_positions`에 별도로 넣어야 합니다.
data1의 초기 수동 보정에는 `hand_thumb_y` 기준이 없으므로, 실제 동작을 확인한 값 없이 해당 특징을 선택하면 오류가 납니다.
값을 0 또는 URDF 끝점으로 임의 대체하지 않습니다.

### 후보를 비교하는 순서

관찰 구간과 FK 대응을 확인한 뒤, 기준 입력에 높이·공간 속력·손가락 진행속도 중 한 묶음씩 추가해 Development에서 비교합니다. 손목 높이와 관절 각속력은 서로 다른 정보지만, 높이 변화와 수직 속도처럼 같은 위치·시간을 공유하는 값은 중복 관계도 확인합니다. 그룹×모델 설정과 증강 전후 비교는 [실험 가이드](experiment_guide.md)에 이어집니다. 개방 시간이 한 기록 간격 정도라면 시계열을 함께 보고, 짧은 구간의 속력이나 시차를 높은 시간 해상도로 해석하지 않습니다.

## 엄지 초기 열림·되돌림·상대 완료 시각

아래 엄지 특징은 **엄지 굽힘 `hand_thumb_p`**를 대상으로 합니다. 엄지 회전 `hand_thumb_y`와 합치지 않습니다.
기존 개방 검출 설정에 `hand_thumb_p`가 포함되어 있어야 합니다. 계산은 개방 검출과 같은 source·닫힘/열림 보정을 사용합니다.

| 특징 | 계산 |
|---|---|
| `thumb_initial_opening_duration_s` | 공통 시작~완료 안에서 엄지가 처음 시작 기준을 초과한 샘플부터 처음 완료 기준에 도달한 샘플까지 시간(초) |
| `thumb_opening_max_reversal` | 같은 구간의 엄지 진행도에서 `max(이전까지 최고 진행도 − 현재 진행도)` |
| `post_opening_thumb_max_reversal` | 공통 개방 완료부터 `post_opening_window_seconds` 동안의 엄지 진행도 최대 되닫힘 폭. 관찰 구간 내부의 최고값만 기준으로 삼고, 끝 시각이 샘플 사이이면 선형 보간합니다. 되닫힘이 없으면 0입니다. |
| `thumb_completion_delay_s` | 엄지의 최초 유지 완료 시각 − 다른 검출 손가락의 최초 유지 완료 시각 평균(초) |

- 첫 특징은 **첫 도달**을 측정하며 완료 유지 조건을 적용하지 않습니다. 초기 열림 후 재닫힘이 있어도 첫 도달 시각을 씁니다.
- 시작·완료 비율은 `opening_start_ratio`, `opening_complete_ratio`를 따릅니다(현재 0.1·0.9). 시각은 보간하지 않아 한 프레임에서 두 기준을 넘으면 0초입니다. 이것은 실제 동작 시간이 정확히 0초라는 뜻이 아닙니다.
- 최대 되돌림은 감소량 누적합과 다릅니다. 진행도 `0.2→1.0→0.8→1.0→0.8`의 값은 0.2이며 0.4가 아닙니다. 진행도는 0~1로 잘라내지 않습니다.
- 상대 완료 시각은 양수면 엄지가 늦고, 음수면 빠릅니다. 다른 손가락은 `finger_joint_suffixes` 중 `hand_thumb_p`를 제외한 관절입니다.
- 완료는 각 손가락이 완료 기준 이상을 `opening_hold_seconds`만큼 처음 유지한 구간의 시작 시각입니다. 이후 다시 닫혀도 최초 유지 완료를 사용합니다. 전체 손가락이 최종적으로 동시에 유지된 시각과는 다를 수 있습니다.
- 유지 확인은 공통 완료 시각+유지 시간에 도달한 첫 기록 샘플까지만 사용합니다. 다른 동작의 나중 개방을 찾지 않습니다.

기존 5개에 이 세 항목을 추가하면 입력 8개입니다. 우선 하나씩 또는 세 개 묶음으로 Development CV에서 비교할 수 있습니다.

```json
"feature_names": [
  "pre_opening_arm_speed",
  "pre_opening_mean_finger_speed",
  "tracking_error_mae",
  "post_opening_wrist_speed",
  "post_opening_arm_speed",
  "thumb_initial_opening_duration_s",
  "thumb_opening_max_reversal",
  "thumb_completion_delay_s"
]
```

## 자동 단계별 특징

기존 샘플 수 방식과 실제 초 기반 방식을 `phase_segmentation_mode`로 구분합니다. 9.3Hz data2 설정은 [후속 보정](data2_guide.md#8-93hz-입력의-후속-수정)을 참고하세요. 방식에 따라 이송·release 기준의 정의도 달라지므로 과거 결과와 구별합니다.

다섯 특징의 계산식, 자동 단계 추정, release 정의와 설정은 [특징 패키지 README](../src/features/README.md#자동-단계별-특징)에 정리했습니다.

## 손바닥 경로·자세와 진행도 불균형

개방 구간을 확인한 뒤 평균 각속력이 놓치는 움직임을 보완할 때는 손바닥 기울기·수직 속도·수평 순변위·경로 효율과 손가락 개방 동시성을 비교할 수 있습니다. 손바닥의 축·FK 좌표와 물체 자세는 구별합니다.

| 확인할 정보 | 대표 특징 | 필요한 기준 |
|---|---|---|
| 시작 기울기·개방 중 변화 | `opening_start_palm_tilt_rad`, `opening_palm_tilt_change_rad` | `palm_tilt_axis`, rad 단위·FK 대응 |
| 개방 중 수직 순이동 속도 | `opening_palm_vertical_velocity_mean` | FK Z, 개방 시간 0 초과 |
| 개방 후 수평 순변위 | `post_opening_palm_horizontal_displacement_m` | 완료 후 관찰 길이 |
| 손가락별 중간 개방 시차 | `opening_finger_midpoint_spread_s` | 각 손가락 진행도 0.5 최초 통과 |
| 정지 뒤 재이동 순서 | `palm_motion_onset_detected`, `palm_motion_onset_relative_to_opening_complete_s` | 두 특징 함께 선택, 속력 기준·유지 시간 |
| 개방 중 경로 효율 | `opening_palm_path_efficiency` | 순변위/누적 이동거리, `palm_path_min_travel_m` |
| 개방 전 추종 오차의 변화 | `pre_opening_tracking_error_slope` | action/state와 개방 전 관찰 길이 |
| 진행도의 시점별 불균형 | `opening_finger_progress_dispersion_mean` | 손가락별 보정, 진행도 표준편차의 시간 평균 |
| 놓은 뒤 자세 변동 | `post_opening_palm_tilt_range_rad` | 완료 후 구간, 기준 축·FK |

재이동 미검출은 검출 여부 0·상대 시각 0의 쌍으로 표현합니다. 검출 여부가 1일 때에만 상대 시각의 부호를 해석하세요. 전체 수식·시간 보간·계산 불가 조건과 미검출 정책은 [특징 패키지](../src/features/README.md)에서 관리합니다. data2의 축·임계값은 [데이터별 보정 가이드](data2_guide.md)를 확인합니다.

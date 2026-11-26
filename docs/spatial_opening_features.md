# 개방 순간 높이·공간 이동 속력·손가락 개방 진행속도

기존 관절 평균 각속력(rad/s)과 별도의 특징입니다. 손목 관절각을 높이로 대체해 해석하지 않습니다.

## 기준 좌표계와 지점

`alice_m1_urdf/alice_m1.urdf`의 joint origin xyz/rpy와 joint axis로 순기구학을 계산합니다.
URDF 변환 순서는 `부모 변환 × origin(translation, Rz·Ry·Rx) × 관절축 회전`입니다.

- 기준: **torso_link**, Z축을 높이 축으로 사용. 몸통 좌표계에서의 상대 높이입니다.
- 팔 지점: `l_el_p` 또는 `r_el_p` 관절 원점(팔꿈치).
- 손목 지점: `l_wr_y` 또는 `r_wr_y` 관절 원점. 손끝이나 물병 중심이 아닙니다.
- 길이 단위 m. 어깨·팔꿈치 관절값은 rad여야 하며 CSV 부호·영점이 URDF 정의와 일치한다는 전제가 있습니다.
- torso 자세·이동은 포함하지 않습니다. 데이터에 몸통 관절이나 외부 기준 정보가 없으므로 바닥·상자 기준 높이는 계산하지 않습니다.
- 음수 높이는 torso 원점 아래라는 의미이며 잘못된 값이라는 뜻은 아닙니다.
- FK는 집계용 `post_velocity_group`과 무관하게 실제 URDF 경로 관절을 사용합니다. FK에서 필요한 값이 없으면 0으로 채우지 않고 오류를 냅니다.

## 특징 이름과 계산식

| 이름 | 계산 |
|---|---|
| `opening_start_elbow_height_m` | 개방 시작 시 팔꿈치 FK 위치의 Z, m |
| `opening_start_wrist_height_m` | 개방 시작 시 손목 FK 위치의 Z, m |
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
현재 수동 보정에는 `hand_thumb_y` 기준이 없으므로, 실제 동작을 확인한 값 없이 해당 특징을 선택하면 오류가 납니다.
값을 0 또는 URDF 끝점으로 임의 대체하지 않습니다.

## 첫 비교

기존 5개를 유지하고 새 묶음을 하나씩 추가합니다. `feature_names` 또는 batch 그룹의 `features`에 추가하세요.

```json
"feature_names": [
  "post_opening_wrist_speed",
  "post_opening_arm_speed",
  "pre_opening_arm_speed",
  "pre_opening_mean_finger_speed",
  "tracking_error_mae",
  "opening_start_elbow_height_m",
  "opening_start_wrist_height_m"
]
```

이 예시는 높이 2개를 추가한 7개 입력입니다. 공간 속력 비교는 마지막 두 항목을
`opening_elbow_linear_speed_m_s`, `opening_wrist_linear_speed_m_s`로 바꿉니다.
엄지 비교는 기존 5개에 `opening_mean_finger_progress_rate__hand_thumb_p`만 추가한 6개로 시작할 수 있습니다.

```bash
.venv/bin/python src/train_baseline.py cv
```

Development에서 먼저 증강 없이 비교한 후 필요하면 그룹별 증강을 비교합니다. 기존 Test를 다시 평가하지 않습니다.
개방 구간이 한 프레임 간격 정도로 짧으면 속력·진행속도의 표본 해상도가 낮으므로 시계열과 함께 해석하세요.

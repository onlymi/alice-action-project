# 개방 직전 손가락별 평균 위치

손가락이 열리기 시작하기 직전의 설정한 시간 동안 각 손가락 관절의 평균 위치를 계산합니다.
`feature_config.pre_opening_window_seconds`가 2이면 개방 시작 2초 전부터 시작 시각까지 사용합니다.
평균은 위치를 시간에 대해 적분한 값을 관찰 시간으로 나눈 **시간 가중 평균**입니다.
기록 사이 위치는 선형으로 변한다고 가정하고 관찰 구간 경계는 보간합니다.
음수 위치를 절댓값으로 바꾸거나 개방 진행률로 정규화하지 않습니다.
단위는 입력 관절 위치와 같으며, 손끝의 공간 좌표나 접촉 여부를 직접 측정하는 특징이 아닙니다.

## 요청한 조합: 개방 전·후 팔/손목 + 손가락 위치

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
현재 로컬 단독 실행 설정에는 위 조합과 개방 전 2초를 적용했습니다.
모델과 개방 후 관찰 시간은 기존 선택을 유지했습니다.

```bash
.venv/bin/python -m training cv
```

손가락을 각각 넣으므로 총 **9개 입력 특징**이며 단독 결과는 `custom/9_features/모델명/`에 저장됩니다.
모델은 로컬 `model` 항목에서 직접 선택해야 합니다. 위 배열을 `batch.feature_groups`의 원하는
그룹 값으로 넣으면 비교 실행에서도 사용할 수 있습니다. 기존 batch 그룹은 자동 변경하지 않습니다.

## 손가락 관절과 입력 종류

| 특징 끝부분 | 관절 |
|---|---|
| `hand_index` | 검지 |
| `hand_middle` | 중지 |
| `hand_pinky` | 소지 |
| `hand_ring` | 약지 |
| `hand_thumb_p` | 엄지 굽힘 축 |

특징 끝부분은 `finger_joint_suffixes`에 설정된 관절 중에서 선택해야 합니다.
설정에 없는 관절은 조용히 대체하지 않고 오류로 처리합니다.
`hand_thumb_y`는 현재 개방 판정의 손가락 목록에서 제외되어 있어 위 조합에도 포함하지 않습니다.

로컬 실행은 `source`와 `hand`에 지정된 입력을 사용합니다.
추출 API에서 개방 입력을 따로 지정한 경우에는 `opening_source`와 같은 손가락 기록을 사용합니다.
`post_velocity_group`은 손가락 평균 위치 계산에 영향을 주지 않습니다.

개방 시작을 찾지 못하거나, 개방 시작 전에 2초의 기록이 확보되지 않으면 오류입니다.
손가락 위치만 선택했을 때는 개방 완료 후 관찰 구간 길이를 확보할 필요가 없습니다.
다만 기존 공통 추출 정책에 따라 개방 완료 자체는 탐지되어야 합니다.

평균 위치가 거의 동일하게 나오는 관절은 이번 데이터에서 분류 정보가 적을 수 있습니다.
실험 결과의 특징 CSV와 모든 특징 쌍 산점도로 분포를 확인하세요.

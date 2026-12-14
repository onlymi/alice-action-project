# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_pre_finger_positions_4 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.4250 ± 0.1118<br>범위: 0.2500~0.5000 | 0.5000 ± 0.1250<br>범위: 0.3750~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.4250 ± 0.1425<br>범위: 0.2500~0.6250 | 0.5750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.4500 ± 0.1425<br>범위: 0.2500~0.6250 |
| B_pre_finger_positions_5 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.5500 ± 0.1425<br>범위: 0.3750~0.7500 | 0.6250 ± 0.1250<br>범위: 0.5000~0.7500 | 0.5000 ± 0.0000<br>범위: 0.5000~0.5000 | 0.5000 ± 0.1768<br>범위: 0.2500~0.6250 | 0.6000 ± 0.0559<br>범위: 0.5000~0.6250 | 0.5000 ± 0.0000<br>범위: 0.5000~0.5000 |
| C_pre_finger_speeds_4 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.6000 ± 0.1369<br>범위: 0.5000~0.7500 | 0.4250 ± 0.1896<br>범위: 0.1250~0.6250 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.4750 ± 0.1630<br>범위: 0.2500~0.6250 | 0.5250 ± 0.1369<br>범위: 0.3750~0.7500 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 |
| D_pre_finger_speeds_5 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.5750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.4000 ± 0.1854<br>범위: 0.1250~0.6250 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.4500 ± 0.1425<br>범위: 0.2500~0.6250 | 0.5000 ± 0.0884<br>범위: 0.3750~0.6250 | 0.6250 ± 0.1250<br>범위: 0.5000~0.7500 |
| E_pre_finger_speed_mean | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.5000 ± 0.1531<br>범위: 0.3750~0.7500 | 0.4500 ± 0.2592<br>범위: 0.1250~0.7500 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5000 ± 0.1768<br>범위: 0.2500~0.6250 | 0.6000 ± 0.1630<br>범위: 0.3750~0.7500 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_pre_finger_positions_4 | 0.4250 ± 0.1392<br>범위: 0.3000~0.6250 | 0.3800 ± 0.1304<br>범위: 0.2000~0.5000 | 0.4750 ± 0.1367<br>범위: 0.3000~0.6333 | 0.5183 ± 0.0657<br>범위: 0.4667~0.6250 | 0.4733 ± 0.0435<br>범위: 0.4000~0.5000 | 0.3967 ± 0.1057<br>범위: 0.2500~0.5000 | 0.5500 ± 0.1190<br>범위: 0.4667~0.7500 | 0.4000 ± 0.1510<br>범위: 0.2000~0.6250 |
| B_pre_finger_positions_5 | 0.4250 ± 0.1392<br>범위: 0.3000~0.6250 | 0.4650 ± 0.0994<br>범위: 0.4000~0.6250 | 0.5200 ± 0.1305<br>범위: 0.3750~0.6667 | 0.5950 ± 0.1570<br>범위: 0.4000~0.7500 | 0.4533 ± 0.0506<br>범위: 0.4000~0.5000 | 0.4617 ± 0.1525<br>범위: 0.2500~0.6250 | 0.5650 ± 0.0647<br>범위: 0.5000~0.6333 | 0.4667 ± 0.0408<br>범위: 0.4000~0.5000 |
| C_pre_finger_speeds_4 | 0.5367 ± 0.1001<br>범위: 0.4000~0.6250 | 0.5567 ± 0.1738<br>범위: 0.4000~0.7500 | 0.3883 ± 0.1787<br>범위: 0.1000~0.5667 | 0.5450 ± 0.0971<br>범위: 0.4000~0.6333 | 0.4600 ± 0.0548<br>범위: 0.4000~0.5000 | 0.4700 ± 0.1749<br>범위: 0.2000~0.6250 | 0.4817 ± 0.1149<br>범위: 0.3750~0.6667 | 0.5500 ± 0.1091<br>범위: 0.4000~0.6333 |
| D_pre_finger_speeds_5 | 0.5700 ± 0.1344<br>범위: 0.4000~0.7333 | 0.5450 ± 0.1699<br>범위: 0.4000~0.8000 | 0.3733 ± 0.1863<br>범위: 0.1000~0.6250 | 0.4517 ± 0.1208<br>범위: 0.3000~0.6250 | 0.4600 ± 0.0548<br>범위: 0.4000~0.5000 | 0.4450 ± 0.1550<br>범위: 0.2000~0.6250 | 0.4667 ± 0.0816<br>범위: 0.3667~0.5667 | 0.5950 ± 0.1570<br>범위: 0.4000~0.7500 |
| E_pre_finger_speed_mean | 0.5767 ± 0.1050<br>범위: 0.4000~0.6667 | 0.5767 ± 0.1050<br>범위: 0.4000~0.6667 | 0.4833 ± 0.1544<br>범위: 0.3750~0.7333 | 0.4300 ± 0.2534<br>범위: 0.1000~0.7333 | 0.5517 ± 0.1055<br>범위: 0.4000~0.6667 | 0.5450 ± 0.0526<br>범위: 0.5000~0.6250 | 0.4767 ± 0.2099<br>범위: 0.2000~0.6333 | 0.6100 ± 0.1786<br>범위: 0.3667~0.8000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_pre_finger_positions_4 | 0.3552 ± 0.1204<br>범위: 0.2727~0.5636 | 0.3212 ± 0.0981<br>범위: 0.2000~0.4667 | 0.4641 ± 0.1429<br>범위: 0.2727~0.6190 | 0.4927 ± 0.0422<br>범위: 0.4667~0.5636 | 0.3703 ± 0.0583<br>범위: 0.3333~0.4667 | 0.3663 ± 0.0774<br>범위: 0.2500~0.4667 | 0.5427 ± 0.1232<br>범위: 0.4667~0.7500 | 0.3517 ± 0.1592<br>범위: 0.2000~0.6190 |
| B_pre_finger_positions_5 | 0.3929 ± 0.1492<br>범위: 0.2727~0.6190 | 0.4171 ± 0.1268<br>범위: 0.3333~0.6190 | 0.4968 ± 0.1482<br>범위: 0.3333~0.6667 | 0.5771 ± 0.1748<br>범위: 0.3333~0.7333 | 0.3600 ± 0.0596<br>범위: 0.3333~0.4667 | 0.4254 ± 0.1363<br>범위: 0.2500~0.5636 | 0.5306 ± 0.1026<br>범위: 0.3846~0.6190 | 0.4400 ± 0.0596<br>범위: 0.3333~0.4667 |
| C_pre_finger_speeds_4 | 0.4982 ± 0.1013<br>범위: 0.3333~0.5636 | 0.4933 ± 0.2191<br>범위: 0.3333~0.7333 | 0.3495 ± 0.1750<br>범위: 0.1111~0.5636 | 0.5159 ± 0.1104<br>범위: 0.3333~0.6190 | 0.3436 ± 0.0229<br>범위: 0.3333~0.3846 | 0.4318 ± 0.1534<br>범위: 0.2000~0.5636 | 0.4597 ± 0.1302<br>범위: 0.3333~0.6667 | 0.5203 ± 0.1217<br>범위: 0.3333~0.6190 |
| D_pre_finger_speeds_5 | 0.5432 ± 0.1518<br>범위: 0.3333~0.7333 | 0.4738 ± 0.1978<br>범위: 0.3333~0.7500 | 0.3476 ± 0.1608<br>범위: 0.1111~0.5636 | 0.3847 ± 0.1352<br>범위: 0.2727~0.6190 | 0.3436 ± 0.0229<br>범위: 0.3333~0.3846 | 0.4191 ± 0.1420<br>범위: 0.2000~0.5636 | 0.4391 ± 0.0918<br>범위: 0.3333~0.5636 | 0.5694 ± 0.1773<br>범위: 0.3333~0.7500 |
| E_pre_finger_speed_mean | 0.5382 ± 0.1229<br>범위: 0.3333~0.6667 | 0.5382 ± 0.1229<br>범위: 0.3333~0.6667 | 0.4409 ± 0.1834<br>범위: 0.2727~0.7333 | 0.4249 ± 0.2476<br>범위: 0.1111~0.7333 | 0.4921 ± 0.1509<br>범위: 0.3333~0.6667 | 0.4957 ± 0.0749<br>범위: 0.3846~0.5636 | 0.4660 ± 0.2112<br>범위: 0.2000~0.6190 | 0.5968 ± 0.1662<br>범위: 0.3651~0.7500 |

## failure_recall

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_pre_finger_positions_4 | 0.0500 ± 0.1118<br>범위: 0.0000~0.2500 | 0.0500 ± 0.1118<br>범위: 0.0000~0.2500 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.4667 ± 0.2252<br>범위: 0.2500~0.7500 | 0.0667 ± 0.1491<br>범위: 0.0000~0.3333 | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 | 0.4000 ± 0.1990<br>범위: 0.2500~0.7500 | 0.1000 ± 0.2236<br>범위: 0.0000~0.5000 |
| B_pre_finger_positions_5 | 0.1500 ± 0.2236<br>범위: 0.0000~0.5000 | 0.1500 ± 0.2236<br>범위: 0.0000~0.5000 | 0.4000 ± 0.2528<br>범위: 0.0000~0.6667 | 0.4500 ± 0.2981<br>범위: 0.0000~0.7500 | 0.0667 ± 0.1491<br>범위: 0.0000~0.3333 | 0.3833 ± 0.3708<br>범위: 0.0000~1.0000 | 0.4000 ± 0.3084<br>범위: 0.0000~0.7500 | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 |
| C_pre_finger_speeds_4 | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 | 0.2333 ± 0.3249<br>범위: 0.0000~0.6667 | 0.2667 ± 0.3084<br>범위: 0.0000~0.7500 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.0000 ± 0.0000<br>범위: 0.0000~0.0000 | 0.3000 ± 0.2401<br>범위: 0.0000~0.6667 | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 |
| D_pre_finger_speeds_5 | 0.4000 ± 0.3084<br>범위: 0.0000~0.7500 | 0.3500 ± 0.4873<br>범위: 0.0000~1.0000 | 0.1667 ± 0.1559<br>범위: 0.0000~0.3333 | 0.2333 ± 0.3249<br>범위: 0.0000~0.6667 | 0.0000 ± 0.0000<br>범위: 0.0000~0.0000 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.3333 ± 0.2700<br>범위: 0.0000~0.7500 | 0.4000 ± 0.3084<br>범위: 0.0000~0.7500 |
| E_pre_finger_speed_mean | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 | 0.4667 ± 0.3260<br>범위: 0.0000~0.7500 | 0.3000 ± 0.2401<br>범위: 0.0000~0.6667 | 0.1833 ± 0.1708<br>범위: 0.0000~0.3333 | 0.5500 ± 0.3891<br>범위: 0.0000~1.0000 | 0.3833 ± 0.3613<br>범위: 0.0000~0.7500 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_pre_finger_positions_4 | `pre_opening_mean_finger_position__hand_index`, `pre_opening_mean_finger_position__hand_middle`, `pre_opening_mean_finger_position__hand_pinky`, `pre_opening_mean_finger_position__hand_ring` |
| B_pre_finger_positions_5 | `pre_opening_mean_finger_position__hand_index`, `pre_opening_mean_finger_position__hand_middle`, `pre_opening_mean_finger_position__hand_pinky`, `pre_opening_mean_finger_position__hand_ring`, `pre_opening_mean_finger_position__hand_thumb_p` |
| C_pre_finger_speeds_4 | `pre_opening_mean_finger_speed__hand_index`, `pre_opening_mean_finger_speed__hand_middle`, `pre_opening_mean_finger_speed__hand_pinky`, `pre_opening_mean_finger_speed__hand_ring` |
| D_pre_finger_speeds_5 | `pre_opening_mean_finger_speed__hand_index`, `pre_opening_mean_finger_speed__hand_middle`, `pre_opening_mean_finger_speed__hand_pinky`, `pre_opening_mean_finger_speed__hand_ring`, `pre_opening_mean_finger_speed__hand_thumb_p` |
| E_pre_finger_speed_mean | `pre_opening_mean_finger_speed` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `pre_opening_mean_finger_position__hand_index` | 개방 시작 직전 2.0초, hand_index 관절 위치를 시간에 대해 적분한 뒤 관찰 시간으로 나눈 평균 위치. 경계는 선형 보간하며 부호를 유지합니다. 단위: rad. |
| `pre_opening_mean_finger_position__hand_middle` | 개방 시작 직전 2.0초, hand_middle 관절 위치를 시간에 대해 적분한 뒤 관찰 시간으로 나눈 평균 위치. 경계는 선형 보간하며 부호를 유지합니다. 단위: rad. |
| `pre_opening_mean_finger_position__hand_pinky` | 개방 시작 직전 2.0초, hand_pinky 관절 위치를 시간에 대해 적분한 뒤 관찰 시간으로 나눈 평균 위치. 경계는 선형 보간하며 부호를 유지합니다. 단위: rad. |
| `pre_opening_mean_finger_position__hand_ring` | 개방 시작 직전 2.0초, hand_ring 관절 위치를 시간에 대해 적분한 뒤 관찰 시간으로 나눈 평균 위치. 경계는 선형 보간하며 부호를 유지합니다. 단위: rad. |
| `pre_opening_mean_finger_position__hand_thumb_p` | 개방 시작 직전 2.0초, hand_thumb_p 관절 위치를 시간에 대해 적분한 뒤 관찰 시간으로 나눈 평균 위치. 경계는 선형 보간하며 부호를 유지합니다. 단위: rad. |
| `pre_opening_mean_finger_speed__hand_index` | 개방 시작 직전 2.0초, hand_index 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_middle` | 개방 시작 직전 2.0초, hand_middle 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_pinky` | 개방 시작 직전 2.0초, hand_pinky 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_ring` | 개방 시작 직전 2.0초, hand_ring 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_thumb_p` | 개방 시작 직전 2.0초, hand_thumb_p 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |

## 특징 계산 기준 (실제 적용값)

아래 값은 실행 시작 시 저장한 공통 설정입니다. 선택한 특징에 관련된 항목만 계산에 사용합니다.

| 설정 | 값 |
|---|---|
| `hand` | `"left"` |
| `source` | `"state"` |
| `timestamp_column` | `"timestamp"` |
| `timestamp_scale_to_seconds` | `1.0` |
| `position_unit` | `"rad"` |
| `finger_joint_suffixes` | `["hand_index", "hand_middle", "hand_pinky", "hand_ring", "hand_thumb_p"]` |
| `wrist_joint_suffixes` | `["wr_y", "wr_p", "wr_r"]` |
| `arm_joint_suffixes` | `["sh_p", "sh_r", "sh_y", "el_p"]` |
| `validate_urdf_limits` | `false` |
| `finger_mapping_confirmed` | `false` |
| `joint_limit_tolerance_rad` | `1e-06` |
| `opening_calibration` | `"manual"` |
| `closed_at_upper` | `{"hand_index": true, "hand_middle": true, "hand_pinky": true, "hand_ring": true, "hand_thumb_y": true, "hand_thumb_p": true}` |
| `opening_start_ratio` | `0.1` |
| `opening_complete_ratio` | `0.9` |
| `opening_hold_seconds` | `0.1` |
| `pre_opening_window_seconds` | `2.0` |
| `post_opening_window_seconds` | `1.0` |
| `post_velocity_group` | `"arm"` |
| `still_speed_threshold` | `null` |
| `stage_column` | `null` |
| `stage_names` | `[]` |
| `closed_positions` | `{"hand_index": 1.5432607, "hand_middle": 1.5707963, "hand_pinky": 1.5707963, "hand_ring": 1.5707963, "hand_thumb_p": 0.9540282}` |
| `open_positions` | `{"hand_index": 9.362675e-08, "hand_middle": 0.0, "hand_pinky": 0.0, "hand_ring": 0.0, "hand_thumb_p": 0.0}` |

개방 진행도 = (현재 위치 − 닫힘 기준) / (열림 기준 − 닫힘 기준). 모든 손가락의 진행도가 시작 기준 이하인 닫힘을 관측한 뒤 첫 개방을 찾습니다. 하나 이상이 시작 기준을 초과하면 시작, 모든 손가락이 완료 기준 이상으로 유지 시간을 만족하면 완료입니다. 완료 시각은 유지 구간의 시작 샘플이며 시각을 보간하지 않습니다.

단위는 설정에 기록된 값입니다. position_unit 표기 자체가 수집 데이터의 물리 단위를 검증하지는 않습니다.

## 모델별 하이퍼파라미터 (실제 적용값)

모든 조합은 StandardScaler와 분류기를 Fold의 Train에서만 학습합니다. requested_parameters는 명시한 값, resolved_parameters는 기본값을 포함한 전체 적용값입니다.

### lda

모델: `lda` / 구현: `LinearDiscriminantAnalysis` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "covariance_estimator": null,
    "n_components": null,
    "priors": null,
    "shrinkage": "auto",
    "solver": "lsqr",
    "store_covariance": false,
    "tol": 0.0001
  }
}
```

### linear_svm

모델: `linear_svm` / 구현: `LinearSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "C": 1.0,
    "class_weight": null,
    "dual": "auto",
    "fit_intercept": true,
    "intercept_scaling": 1,
    "loss": "squared_hinge",
    "max_iter": 20000,
    "multi_class": "ovr",
    "penalty": "l2",
    "random_state": 42,
    "tol": 0.0001,
    "verbose": 0
  }
}
```

### nu_svm_linear

모델: `nu_svm` / 구현: `NuSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "kernel": "linear"
  },
  "resolved_parameters": {
    "break_ties": false,
    "cache_size": 200,
    "class_weight": null,
    "coef0": 0.0,
    "decision_function_shape": "ovr",
    "degree": 3,
    "gamma": "scale",
    "kernel": "linear",
    "max_iter": -1,
    "nu": 0.5,
    "probability": "deprecated",
    "random_state": 42,
    "shrinking": true,
    "tol": 0.001,
    "verbose": false
  }
}
```

### nu_svm_rbf

모델: `nu_svm` / 구현: `NuSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "kernel": "rbf"
  },
  "resolved_parameters": {
    "break_ties": false,
    "cache_size": 200,
    "class_weight": null,
    "coef0": 0.0,
    "decision_function_shape": "ovr",
    "degree": 3,
    "gamma": "scale",
    "kernel": "rbf",
    "max_iter": -1,
    "nu": 0.5,
    "probability": "deprecated",
    "random_state": 42,
    "shrinking": true,
    "tol": 0.001,
    "verbose": false
  }
}
```

### rbf_svm

모델: `rbf_svm` / 구현: `SVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "C": 1.0,
    "break_ties": false,
    "cache_size": 200,
    "class_weight": null,
    "coef0": 0.0,
    "decision_function_shape": "ovr",
    "degree": 3,
    "gamma": "scale",
    "kernel": "rbf",
    "max_iter": -1,
    "probability": "deprecated",
    "random_state": 42,
    "shrinking": true,
    "tol": 0.001,
    "verbose": false
  }
}
```

### decision_tree

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 2,
    "min_samples_split": 2,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### knn_3

모델: `knn` / 구현: `KNeighborsClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "n_neighbors": 3
  },
  "resolved_parameters": {
    "algorithm": "auto",
    "leaf_size": 30,
    "metric": "minkowski",
    "metric_params": null,
    "n_jobs": null,
    "n_neighbors": 3,
    "p": 2,
    "weights": "uniform"
  }
}
```

### knn_5

모델: `knn` / 구현: `KNeighborsClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "n_neighbors": 5
  },
  "resolved_parameters": {
    "algorithm": "auto",
    "leaf_size": 30,
    "metric": "minkowski",
    "metric_params": null,
    "n_jobs": null,
    "n_neighbors": 5,
    "p": 2,
    "weights": "uniform"
  }
}
```

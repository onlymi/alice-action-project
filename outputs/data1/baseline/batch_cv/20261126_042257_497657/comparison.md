# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 |
| B_baseline_opening_speeds_7 | 0.7000 ± 0.1677<br>범위: 0.5000~0.8750 | 0.6500 ± 0.2404<br>범위: 0.2500~0.8750 | 0.7500 ± 0.1768<br>범위: 0.6250~1.0000 | 0.6000 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1768<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 | 0.6000 ± 0.1854<br>범위: 0.3750~0.8750 |
| C_baseline_wrist_positions_11 | 0.6750 ± 0.0685<br>범위: 0.6250~0.7500 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.5750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 |
| D_baseline_post_peak_speeds_7 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.0559<br>범위: 0.6250~0.7500 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1118<br>범위: 0.6250~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 |
| E_baseline_finger_completion_10 | 0.6250 ± 0.1531<br>범위: 0.3750~0.7500 | 0.6250 ± 0.1768<br>범위: 0.3750~0.8750 | 0.7000 ± 0.1677<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7150 ± 0.1146<br>범위: 0.5667~0.8333 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6583 ± 0.1539<br>범위: 0.5000~0.9000 | 0.6517 ± 0.1595<br>범위: 0.5000~0.9000 |
| B_baseline_opening_speeds_7 | 0.6850 ± 0.1732<br>범위: 0.5000~0.9000 | 0.6533 ± 0.2559<br>범위: 0.2500~0.9000 | 0.7433 ± 0.1934<br>범위: 0.5667~1.0000 | 0.6000 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6300 ± 0.1583<br>범위: 0.4667~0.8333 | 0.6583 ± 0.1539<br>범위: 0.5000~0.9000 | 0.6133 ± 0.2050<br>범위: 0.3750~0.9000 |
| C_baseline_wrist_positions_11 | 0.6617 ± 0.1076<br>범위: 0.5667~0.8000 | 0.6167 ± 0.0928<br>범위: 0.5000~0.7500 | 0.7017 ± 0.1974<br>범위: 0.4000~0.9000 | 0.5533 ± 0.0691<br>범위: 0.5000~0.6667 | 0.5867 ± 0.0931<br>범위: 0.5000~0.7000 | 0.5917 ± 0.0917<br>범위: 0.5000~0.7333 | 0.6433 ± 0.0776<br>범위: 0.5333~0.7333 |
| D_baseline_post_peak_speeds_7 | 0.7033 ± 0.0765<br>범위: 0.6250~0.8000 | 0.7283 ± 0.0639<br>범위: 0.6250~0.8000 | 0.7933 ± 0.1652<br>범위: 0.5667~1.0000 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6833 ± 0.1300<br>범위: 0.5667~0.9000 | 0.6767 ± 0.1381<br>범위: 0.5333~0.9000 |
| E_baseline_finger_completion_10 | 0.6200 ± 0.1644<br>범위: 0.3750~0.8000 | 0.6200 ± 0.1881<br>범위: 0.3750~0.9000 | 0.6850 ± 0.1732<br>범위: 0.5000~0.9000 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6583 ± 0.1539<br>범위: 0.5000~0.9000 | 0.6717 ± 0.1467<br>범위: 0.5000~0.9000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7041 ± 0.1146<br>범위: 0.5636~0.8545 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6172 ± 0.1532<br>범위: 0.4667~0.8730 | 0.6045 ± 0.1612<br>범위: 0.4667~0.8730 |
| B_baseline_opening_speeds_7 | 0.6820 ± 0.1713<br>범위: 0.5000~0.8730 | 0.6373 ± 0.2431<br>범위: 0.2500~0.8730 | 0.7239 ± 0.2005<br>범위: 0.5636~1.0000 | 0.5703 ± 0.1638<br>범위: 0.4667~0.8545 | 0.6042 ± 0.1789<br>범위: 0.4667~0.8545 | 0.6172 ± 0.1532<br>범위: 0.4667~0.8730 | 0.5775 ± 0.1915<br>범위: 0.3651~0.8730 |
| C_baseline_wrist_positions_11 | 0.6459 ± 0.0905<br>범위: 0.5636~0.7500 | 0.6070 ± 0.0860<br>범위: 0.5000~0.7333 | 0.6827 ± 0.2205<br>범위: 0.3333~0.8730 | 0.5394 ± 0.0793<br>범위: 0.4667~0.6667 | 0.5632 ± 0.0824<br>범위: 0.4667~0.6667 | 0.5721 ± 0.0956<br>범위: 0.5000~0.7333 | 0.6070 ± 0.0860<br>범위: 0.5000~0.7333 |
| D_baseline_post_peak_speeds_7 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.7027 ± 0.0781<br>범위: 0.5636~0.7500 | 0.7807 ± 0.1645<br>범위: 0.5636~1.0000 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6366 ± 0.1343<br>범위: 0.5636~0.8730 | 0.6239 ± 0.1455<br>범위: 0.5000~0.8730 |
| E_baseline_finger_completion_10 | 0.5951 ± 0.1565<br>범위: 0.3651~0.7500 | 0.6080 ± 0.1813<br>범위: 0.3651~0.8730 | 0.6643 ± 0.1865<br>범위: 0.4667~0.8730 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6172 ± 0.1532<br>범위: 0.4667~0.8730 | 0.6283 ± 0.1503<br>범위: 0.4667~0.8730 |

## failure_recall

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.8167 ± 0.2911<br>범위: 0.3333~1.0000 | 0.8833 ± 0.1624<br>범위: 0.6667~1.0000 |
| B_baseline_opening_speeds_7 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3584<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.3891<br>범위: 0.2500~1.0000 | 0.7667 ± 0.3249<br>범위: 0.3333~1.0000 |
| C_baseline_wrist_positions_11 | 0.5333 ± 0.2739<br>범위: 0.3333~1.0000 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.5333 ± 0.3613<br>범위: 0.0000~1.0000 | 0.5167 ± 0.1900<br>범위: 0.3333~0.7500 | 0.5833 ± 0.2887<br>범위: 0.3333~1.0000 | 0.6333 ± 0.2472<br>범위: 0.3333~1.0000 | 0.8167 ± 0.1708<br>범위: 0.6667~1.0000 |
| D_baseline_post_peak_speeds_7 | 0.6167 ± 0.2739<br>범위: 0.2500~1.0000 | 0.6167 ± 0.2739<br>범위: 0.2500~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.8667 ± 0.2981<br>범위: 0.3333~1.0000 | 0.9333 ± 0.1491<br>범위: 0.6667~1.0000 |
| E_baseline_finger_completion_10 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.8167 ± 0.2911<br>범위: 0.3333~1.0000 | 0.8833 ± 0.1624<br>범위: 0.6667~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_baseline_5 | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae` |
| B_baseline_opening_speeds_7 | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `opening_wrist_speed`, `opening_arm_speed` |
| C_baseline_wrist_positions_11 | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `opening_start_wrist_position__wr_y`, `opening_start_wrist_position__wr_p`, `opening_start_wrist_position__wr_r`, `opening_complete_wrist_position__wr_y`, `opening_complete_wrist_position__wr_p`, `opening_complete_wrist_position__wr_r` |
| D_baseline_post_peak_speeds_7 | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_peak_wrist_speed`, `post_opening_peak_arm_speed` |
| E_baseline_finger_completion_10 | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `opening_complete_finger_progress__hand_index`, `opening_complete_finger_progress__hand_middle`, `opening_complete_finger_progress__hand_pinky`, `opening_complete_finger_progress__hand_ring`, `opening_complete_finger_progress__hand_thumb_p` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_arm_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `opening_wrist_speed` | 개방 시작~완료 동안 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `opening_arm_speed` | 개방 시작~완료 동안 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `opening_start_wrist_position__wr_y` | 개방 시작 시각의 wr_y 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: rad. |
| `opening_start_wrist_position__wr_p` | 개방 시작 시각의 wr_p 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: rad. |
| `opening_start_wrist_position__wr_r` | 개방 시작 시각의 wr_r 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: rad. |
| `opening_complete_wrist_position__wr_y` | 개방 완료 시각의 wr_y 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: rad. |
| `opening_complete_wrist_position__wr_p` | 개방 완료 시각의 wr_p 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: rad. |
| `opening_complete_wrist_position__wr_r` | 개방 완료 시각의 wr_r 손목 관절 위치. 부호 유지, 위치는 선형 보간. 단위: rad. |
| `post_opening_peak_wrist_speed` | 개방 완료 후 0.2초와 겹치는 기록 구간에서 손목 모든 관절의 최대 절댓값 속력. 샘플 간 차분 근사, 단위: rad/s. |
| `post_opening_peak_arm_speed` | 개방 완료 후 0.2초와 겹치는 기록 구간에서 팔 모든 관절의 최대 절댓값 속력. 샘플 간 차분 근사, 단위: rad/s. |
| `opening_complete_finger_progress__hand_index` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_index의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_middle` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_middle의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_pinky` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_pinky의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_ring` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_ring의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_thumb_p` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_thumb_p의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |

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
| `post_opening_peak_window_seconds` | `0.2` |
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
  "requested_parameters": {
    "C": 1.0
  },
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

### rbf_svm

모델: `rbf_svm` / 구현: `SVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "C": 1.0,
    "gamma": "scale",
    "class_weight": null
  },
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

### decision_tree_depth2_leaf2

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 2,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 2,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### decision_tree_depth2_leaf4

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 2,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 2,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### decision_tree_depth3_leaf2

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 3,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### decision_tree_depth3_leaf4

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 3,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

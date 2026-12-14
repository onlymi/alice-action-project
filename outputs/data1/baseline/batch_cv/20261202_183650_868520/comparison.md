# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | rbf_svm | decision_tree | extra_trees | nu_svm_rbf | knn_3 | logistic_regression_l2 |
|---|---|---|---|---|---|---|
| A_speeds_tracking_phase_motion_10 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6750 ± 0.2271<br>범위: 0.3750~0.8750 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.8500 ± 0.1046<br>범위: 0.7500~1.0000 | 0.7500 ± 0.1531<br>범위: 0.6250~1.0000 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | 0.7750 ± 0.1630<br>범위: 0.6250~1.0000 | 0.7000 ± 0.1896<br>범위: 0.5000~0.8750 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.7750 ± 0.1630<br>범위: 0.6250~1.0000 | 0.8500 ± 0.1046<br>범위: 0.7500~1.0000 | 0.7000 ± 0.1896<br>범위: 0.5000~1.0000 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.7000 ± 0.2592<br>범위: 0.3750~1.0000 | 0.8500 ± 0.1046<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.7250 ± 0.1630<br>범위: 0.6250~1.0000 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6750 ± 0.2271<br>범위: 0.3750~0.8750 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.8000 ± 0.1677<br>범위: 0.6250~1.0000 | 0.7250 ± 0.1630<br>범위: 0.6250~1.0000 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.6750 ± 0.2271<br>범위: 0.3750~0.8750 | 0.8500 ± 0.1046<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1118<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.7250 ± 0.1630<br>범위: 0.6250~1.0000 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | 0.8000 ± 0.1896<br>범위: 0.6250~1.0000 | 0.6750 ± 0.2271<br>범위: 0.3750~0.8750 | 0.8750 ± 0.1250<br>범위: 0.7500~1.0000 | 0.8250 ± 0.1677<br>범위: 0.6250~1.0000 | 0.8500 ± 0.1630<br>범위: 0.6250~1.0000 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | 0.7750 ± 0.1630<br>범위: 0.6250~1.0000 | 0.6750 ± 0.2271<br>범위: 0.3750~0.8750 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.7750 ± 0.1630<br>범위: 0.6250~1.0000 |

## balanced_accuracy

| 특징 묶음 | rbf_svm | decision_tree | extra_trees | nu_svm_rbf | knn_3 | logistic_regression_l2 |
|---|---|---|---|---|---|---|
| A_speeds_tracking_phase_motion_10 | 0.8017 ± 0.1479<br>범위: 0.6250~1.0000 | 0.6817 ± 0.2372<br>범위: 0.3750~0.9000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.8517 ± 0.1109<br>범위: 0.7333~1.0000 | 0.7483 ± 0.1690<br>범위: 0.5667~1.0000 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | 0.7767 ± 0.1681<br>범위: 0.6250~1.0000 | 0.7067 ± 0.2006<br>범위: 0.5000~0.9000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.7683 ± 0.1820<br>범위: 0.5667~1.0000 | 0.8517 ± 0.1109<br>범위: 0.7333~1.0000 | 0.6983 ± 0.2021<br>범위: 0.5000~1.0000 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | 0.8017 ± 0.1479<br>범위: 0.6250~1.0000 | 0.7017 ± 0.2630<br>범위: 0.3750~1.0000 | 0.8517 ± 0.1109<br>범위: 0.7333~1.0000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.8267 ± 0.1476<br>범위: 0.6250~1.0000 | 0.7150 ± 0.1726<br>범위: 0.5667~1.0000 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | 0.7933 ± 0.1652<br>범위: 0.5667~1.0000 | 0.6817 ± 0.2372<br>범위: 0.3750~0.9000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.7933 ± 0.1874<br>범위: 0.5667~1.0000 | 0.7233 ± 0.1777<br>범위: 0.5667~1.0000 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.6817 ± 0.2372<br>범위: 0.3750~0.9000 | 0.8517 ± 0.1109<br>범위: 0.7333~1.0000 | 0.8267 ± 0.1182<br>범위: 0.7333~1.0000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.7233 ± 0.1777<br>범위: 0.5667~1.0000 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | 0.7883 ± 0.2043<br>범위: 0.5667~1.0000 | 0.6817 ± 0.2372<br>범위: 0.3750~0.9000 | 0.8717 ± 0.1293<br>범위: 0.7333~1.0000 | 0.8217 ± 0.1697<br>범위: 0.6250~1.0000 | 0.8467 ± 0.1657<br>범위: 0.6250~1.0000 | 0.8017 ± 0.1479<br>범위: 0.6250~1.0000 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | 0.7767 ± 0.1681<br>범위: 0.6250~1.0000 | 0.6817 ± 0.2372<br>범위: 0.3750~0.9000 | 0.8017 ± 0.1479<br>범위: 0.6250~1.0000 | 0.8267 ± 0.1476<br>범위: 0.6250~1.0000 | 0.7933 ± 0.1652<br>범위: 0.5667~1.0000 | 0.7767 ± 0.1681<br>범위: 0.6250~1.0000 |

## macro_f1

| 특징 묶음 | rbf_svm | decision_tree | extra_trees | nu_svm_rbf | knn_3 | logistic_regression_l2 |
|---|---|---|---|---|---|---|
| A_speeds_tracking_phase_motion_10 | 0.7840 ± 0.1634<br>범위: 0.5636~1.0000 | 0.6622 ± 0.2348<br>범위: 0.3651~0.8730 | 0.8179 ± 0.1174<br>범위: 0.7333~1.0000 | 0.8213 ± 0.1146<br>범위: 0.7333~1.0000 | 0.8425 ± 0.1124<br>범위: 0.7333~1.0000 | 0.7365 ± 0.1684<br>범위: 0.5636~1.0000 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | 0.7578 ± 0.1799<br>범위: 0.5636~1.0000 | 0.6892 ± 0.1967<br>범위: 0.4667~0.8730 | 0.8179 ± 0.1174<br>범위: 0.7333~1.0000 | 0.7611 ± 0.1795<br>범위: 0.5636~1.0000 | 0.8425 ± 0.1124<br>범위: 0.7333~1.0000 | 0.6799 ± 0.2062<br>범위: 0.4667~1.0000 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | 0.7840 ± 0.1634<br>범위: 0.5636~1.0000 | 0.6876 ± 0.2678<br>범위: 0.3651~1.0000 | 0.8425 ± 0.1124<br>범위: 0.7333~1.0000 | 0.8213 ± 0.1146<br>범위: 0.7333~1.0000 | 0.8197 ± 0.1466<br>범위: 0.6190~1.0000 | 0.7103 ± 0.1758<br>범위: 0.5636~1.0000 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | 0.7840 ± 0.1634<br>범위: 0.5636~1.0000 | 0.6622 ± 0.2348<br>범위: 0.3651~0.8730 | 0.8179 ± 0.1174<br>범위: 0.7333~1.0000 | 0.8213 ± 0.1146<br>범위: 0.7333~1.0000 | 0.7857 ± 0.1859<br>범위: 0.5636~1.0000 | 0.7103 ± 0.1758<br>범위: 0.5636~1.0000 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | 0.8213 ± 0.1146<br>범위: 0.7333~1.0000 | 0.6622 ± 0.2348<br>범위: 0.3651~0.8730 | 0.8425 ± 0.1124<br>범위: 0.7333~1.0000 | 0.8213 ± 0.1146<br>범위: 0.7333~1.0000 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.7103 ± 0.1758<br>범위: 0.5636~1.0000 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | 0.7865 ± 0.2063<br>범위: 0.5636~1.0000 | 0.6622 ± 0.2348<br>범위: 0.3651~0.8730 | 0.8679 ± 0.1334<br>범위: 0.7333~1.0000 | 0.8205 ± 0.1715<br>범위: 0.6190~1.0000 | 0.8451 ± 0.1676<br>범위: 0.6190~1.0000 | 0.7951 ± 0.1457<br>범위: 0.6190~1.0000 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | 0.7578 ± 0.1799<br>범위: 0.5636~1.0000 | 0.6622 ± 0.2348<br>범위: 0.3651~0.8730 | 0.7917 ± 0.1472<br>범위: 0.6190~1.0000 | 0.8197 ± 0.1466<br>범위: 0.6190~1.0000 | 0.7840 ± 0.1634<br>범위: 0.5636~1.0000 | 0.7578 ± 0.1799<br>범위: 0.5636~1.0000 |

## failure_recall

| 특징 묶음 | rbf_svm | decision_tree | extra_trees | nu_svm_rbf | knn_3 | logistic_regression_l2 |
|---|---|---|---|---|---|---|
| A_speeds_tracking_phase_motion_10 | 0.7333 ± 0.3084<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.7833 ± 0.2173<br>범위: 0.5000~1.0000 | 0.8333 ± 0.1559<br>범위: 0.6667~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.7833 ± 0.2173<br>범위: 0.5000~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | 0.7333 ± 0.3084<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.8333 ± 0.1559<br>범위: 0.6667~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.7833 ± 0.2173<br>범위: 0.5000~1.0000 | 0.8333 ± 0.1559<br>범위: 0.6667~1.0000 | 0.7667 ± 0.3249<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | 0.8333 ± 0.1559<br>범위: 0.6667~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.8333 ± 0.1559<br>범위: 0.6667~1.0000 | 0.7667 ± 0.3249<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.7833 ± 0.2173<br>범위: 0.5000~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.7833 ± 0.2173<br>범위: 0.5000~1.0000 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.7333 ± 0.2528<br>범위: 0.5000~1.0000 | 0.7833 ± 0.2173<br>범위: 0.5000~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_speeds_tracking_phase_motion_10 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean` |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean`, `opening_start_palm_tilt_rad` |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean`, `opening_palm_tilt_change_rad` |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean`, `opening_palm_vertical_velocity_mean` |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean`, `post_opening_palm_horizontal_displacement_m` |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean`, `opening_finger_midpoint_spread_s` |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean`, `palm_motion_onset_detected`, `palm_motion_onset_relative_to_opening_complete_s` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `pre_opening_arm_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `approach_tracking_error_std` | 접근 단계 팔 7관절 action-state L2 오차의 표준편차, rad |
| `grasp_lift_thumb_finger_gap_mean` | 잡기·들기에서 (엄지 2관절 절댓값 평균) − (네 손가락 절댓값 평균)의 샘플 평균. 차이의 부호 유지, 엄지 평균이 작으면 음수, rad |
| `lift_hand_closure_slope` | 들기 단계 여섯 손가락 관절 절댓값 평균의 시간 회귀 기울기, rad/s |
| `post_release_palm_angular_speed_max` | 닫힘 기반 release 후 손바닥 회전 각속력 최대, rad/s |
| `transport_palm_y_velocity_mean` | carry_right 단계 몸통 기준 손바닥 Y 속도의 평균, m/s |
| `opening_start_palm_tilt_rad` | 개방 시작 시 손바닥 로컬 +x 축과 torso_link +Z축 사이 각도. 0~π rad, 물병 기울기가 아님. |
| `opening_palm_tilt_change_rad` | 손바닥 기준 축의 몸통 수직축에 대한 기울기 완료값−시작값. 부호 유지, rad. |
| `opening_palm_vertical_velocity_mean` | 개방 완료 손바닥 Z−시작 Z를 개방 시간으로 나눈 평균 수직 속도. 양수 상승, 음수 하강, m/s. |
| `post_opening_palm_horizontal_displacement_m` | 개방 완료 후 1.0초의 손바닥 XY 끝점 순변위 크기. 누적 이동거리 아님, m. |
| `opening_finger_midpoint_spread_s` | 검출용 손가락별 진행도 0.5 최초 상승 통과 시각의 최대−최소. 시작 직전 샘플~공통 완료, 선형 보간, 재통과 무시, 초. |
| `palm_motion_onset_detected` | 관찰 구간에서 정지 후 유지 조건을 만족하는 손바닥 재이동 시작이 검출되면 1, 미검출이면 0. 상대 시각과 함께 사용, 무차원. |
| `palm_motion_onset_relative_to_opening_complete_s` | 개방 전후 관찰 구간에서 정지를 관측한 뒤 손바닥 공간 속력이 0.02m/s를 0.1초 이상 초과한 최초 구간 시작−개방 완료. 미검출 시 0으로 채움. 검출 여부와 함께 사용하며 음수면 완료 전 이동, 초. |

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
| `post_release_window_seconds` | `0.4` |
| `pre_opening_low_wrist_height_threshold_m` | `-0.23` |
| `pre_opening_low_wrist_min_horizontal_speed_m_s` | `0.03` |
| `post_opening_peak_window_seconds` | `0.7` |
| `post_opening_wrist_angle_change_window_seconds` | `0.25` |
| `palm_tilt_axis` | `"x"` |
| `palm_motion_speed_threshold_m_s` | `0.02` |
| `palm_motion_hold_seconds` | `0.1` |
| `post_velocity_group` | `"arm"` |
| `still_speed_threshold` | `0.01` |
| `stage_column` | `"stage"` |
| `stage_names` | `["approach", "grasp", "lift", "release"]` |
| `closed_positions` | `{"hand_index": 1.5432607, "hand_middle": 1.5707963, "hand_pinky": 1.5707963, "hand_ring": 1.5707963, "hand_thumb_p": 0.9540282}` |
| `open_positions` | `{"hand_index": 9.362675e-08, "hand_middle": 0.0, "hand_pinky": 0.0, "hand_ring": 0.0, "hand_thumb_p": 0.0}` |

개방 진행도 = (현재 위치 − 닫힘 기준) / (열림 기준 − 닫힘 기준). 모든 손가락의 진행도가 시작 기준 이하인 닫힘을 관측한 뒤 첫 개방을 찾습니다. 하나 이상이 시작 기준을 초과하면 시작, 모든 손가락이 완료 기준 이상으로 유지 시간을 만족하면 완료입니다. 완료 시각은 유지 구간의 시작 샘플이며 시각을 보간하지 않습니다.

단위는 설정에 기록된 값입니다. position_unit 표기 자체가 수집 데이터의 물리 단위를 검증하지는 않습니다.

## 모델별 하이퍼파라미터 (실제 적용값)

모든 조합은 StandardScaler와 분류기를 Fold의 Train에서만 학습합니다. requested_parameters는 명시한 값, resolved_parameters는 기본값을 포함한 전체 적용값입니다.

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

### extra_trees

모델: `extra_trees` / 구현: `ExtraTreesClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "bootstrap": false,
    "ccp_alpha": 0.0,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": null,
    "max_features": "sqrt",
    "max_leaf_nodes": null,
    "max_samples": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 1,
    "min_samples_split": 2,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "n_estimators": 100,
    "n_jobs": null,
    "oob_score": false,
    "random_state": 42,
    "verbose": 0,
    "warm_start": false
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

### logistic_regression_l2

모델: `logistic_regression` / 구현: `LogisticRegression` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "C": 1.0,
    "solver": "lbfgs",
    "l1_ratio": 0.0,
    "max_iter": 5000,
    "class_weight": null
  },
  "resolved_parameters": {
    "C": 1.0,
    "class_weight": null,
    "dual": false,
    "fit_intercept": true,
    "intercept_scaling": 1,
    "l1_ratio": 0.0,
    "max_iter": 5000,
    "n_jobs": null,
    "penalty": "deprecated",
    "random_state": null,
    "solver": "lbfgs",
    "tol": 0.0001,
    "verbose": 0,
    "warm_start": false
  }
}
```

## Train 전용 증강 설정

증강이 활성화되면 각 Fold Train 원본에만 적용합니다. Valid는 원본으로 유지합니다.

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

## 그룹별 실제 증강 설정

그룹별 enabled가 위 공통 enabled보다 우선합니다. 나머지 증강 파라미터는 공통값을 사용합니다.

### A_speeds_tracking_phase_motion_10

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### B_speeds_tracking_phase_motion_plus_start_palm_tilt_11

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### C_speeds_tracking_phase_motion_plus_palm_tilt_change_11

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

## 기준 대비 에피소드별 OOF 변화

기준 CSV는 `/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/5_features/rbf_svm/cv_20261126_025515_716535/oof_predictions.csv`입니다.

| 특징 그룹 | 모델 | 새로 탐지한 실패 | 새로 놓친 실패 | 새 성공 오경보 | 해소된 성공 오경보 |
|---|---|---:|---:|---:|---:|
| A_speeds_tracking_phase_motion_10 | rbf_svm | 2 | 2 | 1 | 0 |
| A_speeds_tracking_phase_motion_10 | decision_tree | 2 | 3 | 6 | 1 |
| A_speeds_tracking_phase_motion_10 | extra_trees | 3 | 2 | 1 | 0 |
| A_speeds_tracking_phase_motion_10 | nu_svm_rbf | 3 | 1 | 2 | 0 |
| A_speeds_tracking_phase_motion_10 | knn_3 | 2 | 0 | 1 | 0 |
| A_speeds_tracking_phase_motion_10 | logistic_regression_l2 | 3 | 3 | 3 | 0 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | rbf_svm | 1 | 2 | 1 | 0 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | decision_tree | 2 | 3 | 5 | 1 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | extra_trees | 3 | 2 | 1 | 0 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | nu_svm_rbf | 2 | 2 | 2 | 0 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | knn_3 | 2 | 0 | 1 | 0 |
| B_speeds_tracking_phase_motion_plus_start_palm_tilt_11 | logistic_regression_l2 | 1 | 3 | 3 | 0 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | rbf_svm | 2 | 2 | 1 | 0 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | decision_tree | 2 | 3 | 5 | 1 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | extra_trees | 3 | 1 | 1 | 0 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | nu_svm_rbf | 3 | 1 | 2 | 0 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | knn_3 | 2 | 0 | 2 | 0 |
| C_speeds_tracking_phase_motion_plus_palm_tilt_change_11 | logistic_regression_l2 | 3 | 4 | 3 | 0 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | rbf_svm | 2 | 2 | 1 | 0 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | decision_tree | 2 | 3 | 5 | 0 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | extra_trees | 3 | 2 | 1 | 0 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | nu_svm_rbf | 3 | 1 | 2 | 0 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | knn_3 | 2 | 1 | 2 | 0 |
| D_speeds_tracking_phase_motion_plus_palm_vertical_velocity_11 | logistic_regression_l2 | 3 | 4 | 3 | 0 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | rbf_svm | 3 | 1 | 2 | 0 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | decision_tree | 2 | 3 | 6 | 1 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | extra_trees | 3 | 1 | 1 | 0 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | nu_svm_rbf | 3 | 1 | 2 | 0 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | knn_3 | 1 | 0 | 1 | 0 |
| E_speeds_tracking_phase_motion_plus_post_palm_horizontal_displacement_11 | logistic_regression_l2 | 3 | 4 | 3 | 0 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | rbf_svm | 2 | 2 | 2 | 1 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | decision_tree | 2 | 3 | 6 | 1 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | extra_trees | 3 | 1 | 1 | 1 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | nu_svm_rbf | 3 | 2 | 2 | 1 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | knn_3 | 2 | 0 | 2 | 1 |
| F_speeds_tracking_phase_motion_plus_finger_midpoint_spread_11 | logistic_regression_l2 | 3 | 2 | 3 | 1 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | rbf_svm | 2 | 3 | 1 | 0 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | decision_tree | 2 | 3 | 6 | 1 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | extra_trees | 3 | 3 | 1 | 0 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | nu_svm_rbf | 3 | 2 | 1 | 0 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | knn_3 | 1 | 1 | 1 | 0 |
| G_speeds_tracking_phase_motion_plus_palm_motion_onset_delay_12 | logistic_regression_l2 | 3 | 4 | 1 | 0 |


## batch-cv 전체 실행 시간

- 상태: success
- 시작 시각: 2026-12-02T18:36:50+09:00
- 종료 시각: 2026-12-02T18:44:01+09:00
- 전체 소요 시간: 430.28초 (7.17분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

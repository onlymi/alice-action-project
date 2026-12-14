# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | logistic_l2 | linear_svm | rbf_svm |
|---|---|---|---|
| G1_grasp_orientation | 0.7143 ± 0.1010<br>범위: 0.5714~0.8571 | 0.7143 ± 0.1010<br>범위: 0.5714~0.8571 | 0.7429 ± 0.1863<br>범위: 0.5714~1.0000 |
| G2_rotational_motion | 0.6857 ± 0.1565<br>범위: 0.4286~0.8571 | 0.6857 ± 0.1565<br>범위: 0.4286~0.8571 | 0.7429 ± 0.1863<br>범위: 0.5714~1.0000 |
| G3_rotation_release | 0.6571 ± 0.2167<br>범위: 0.4286~1.0000 | 0.6571 ± 0.2167<br>범위: 0.4286~1.0000 | 0.7714 ± 0.1629<br>범위: 0.5714~1.0000 |

## balanced_accuracy

| 특징 묶음 | logistic_l2 | linear_svm | rbf_svm |
|---|---|---|---|
| G1_grasp_orientation | 0.6883 ± 0.1545<br>범위: 0.5000~0.9000 | 0.6883 ± 0.1545<br>범위: 0.5000~0.9000 | 0.7000 ± 0.2232<br>범위: 0.5000~1.0000 |
| G2_rotational_motion | 0.6933 ± 0.1465<br>범위: 0.5000~0.9000 | 0.6933 ± 0.1465<br>범위: 0.5000~0.9000 | 0.7083 ± 0.2185<br>범위: 0.5000~1.0000 |
| G3_rotation_release | 0.6833 ± 0.1951<br>범위: 0.5000~1.0000 | 0.6833 ± 0.1951<br>범위: 0.5000~1.0000 | 0.7683 ± 0.1702<br>범위: 0.6250~1.0000 |

## macro_f1

| 특징 묶음 | logistic_l2 | linear_svm | rbf_svm |
|---|---|---|---|
| G1_grasp_orientation | 0.6498 ± 0.1622<br>범위: 0.4167~0.8444 | 0.6498 ± 0.1622<br>범위: 0.4167~0.8444 | 0.6757 ± 0.2431<br>범위: 0.4167~1.0000 |
| G2_rotational_motion | 0.6306 ± 0.2011<br>범위: 0.3000~0.8444 | 0.6306 ± 0.2011<br>범위: 0.3000~0.8444 | 0.6681 ± 0.2477<br>범위: 0.4167~1.0000 |
| G3_rotation_release | 0.6110 ± 0.2536<br>범위: 0.3000~1.0000 | 0.6110 ± 0.2536<br>범위: 0.3000~1.0000 | 0.7356 ± 0.1853<br>범위: 0.5333~1.0000 |

## failure_recall

| 특징 묶음 | logistic_l2 | linear_svm | rbf_svm |
|---|---|---|---|
| G1_grasp_orientation | 0.7100 ± 0.2133<br>범위: 0.5000~1.0000 | 0.7100 ± 0.2133<br>범위: 0.5000~1.0000 | 0.8000 ± 0.2092<br>범위: 0.5000~1.0000 |
| G2_rotational_motion | 0.6200 ± 0.3899<br>범위: 0.0000~1.0000 | 0.6200 ± 0.3899<br>범위: 0.0000~1.0000 | 0.7500 ± 0.3062<br>범위: 0.2500~1.0000 |
| G3_rotation_release | 0.6000 ± 0.4243<br>범위: 0.0000~1.0000 | 0.6000 ± 0.4243<br>범위: 0.0000~1.0000 | 0.7700 ± 0.3074<br>범위: 0.2500~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| G1_grasp_orientation | `release_object_tilt_deg`, `grasp_max_hand_closure` |
| G2_rotational_motion | `release_object_tilt_deg`, `axial_roll_transfer` |
| G3_rotation_release | `release_object_tilt_deg`, `axial_roll_transfer`, `opening_finger_progress_dispersion_mean`, `post_release_palm_angular_speed_max` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `release_object_tilt_deg` | state 손바닥 FK의 파지 시작 대비 개방 시작 상대 회전으로 계산한 가상 수직축 기울기, 도. 물체 자세의 직접 측정이 아님. |
| `grasp_max_hand_closure` | 실제 초 기반 단계(정규화 손 닫힘 사용). 검지·중지·약지·소지·엄지 회전·엄지 굽힘 절댓값 평균의 파지 시작부터 개방 시작 전까지 최댓값, rad |
| `axial_roll_transfer` | state 손바닥 FK의 파지~개방 구간에서 가상 수직축에 투영한 공간 회전량 절댓값의 누적, rad. |
| `opening_finger_progress_dispersion_mean` | 공통 개방 구간에서 설정된 손가락 진행도들의 모집단 표준편차(ddof=0)를 시각별 계산 후 실제 시간으로 사다리꼴 적분/개방 시간. 경계 진행도 선형 보간, 클리핑 없음, 무차원. |
| `post_release_palm_angular_speed_max` | 실제 초 기반 단계(정규화 손 닫힘 사용). 선택한 공통 개방 완료 후 설정 구간의 손바닥 최단 회전 각속력 최대, rad/s |

## 특징 계산 기준 (실제 적용값)

아래 값은 실행 시작 시 저장한 공통 설정입니다. 선택한 특징에 관련된 항목만 계산에 사용합니다.

| 설정 | 값 |
|---|---|
| `hand` | `"auto"` |
| `source` | `"state"` |
| `timestamp_column` | `"timestamp"` |
| `timestamp_scale_to_seconds` | `1.0` |
| `column_mapping` | `{"state.l_sh_p": "observation.state.l_sh_p", "state.l_sh_r": "observation.state.l_sh_r", "state.l_sh_y": "observation.state.l_sh_y", "state.l_el_p": "observation.state.l_el_p", "state.l_wr_y": "observation.state.l_wr_y", "state.l_wr_p": "observation.state.l_wr_p", "state.l_wr_r": "observation.state.l_wr_r", "state.l_hand_index": "observation.state.left_index", "state.l_hand_middle": "observation.state.left_middle", "state.l_hand_ring": "observation.state.left_ring", "state.l_hand_pinky": "observation.state.left_pinky", "state.l_hand_thumb_p": "observation.state.left_thumb", "state.l_hand_thumb_y": "observation.state.left_thumb_aux", "state.r_sh_p": "observation.state.r_sh_p", "state.r_sh_r": "observation.state.r_sh_r", "state.r_sh_y": "observation.state.r_sh_y", "state.r_el_p": "observation.state.r_el_p", "state.r_wr_y": "observation.state.r_wr_y", "state.r_wr_p": "observation.state.r_wr_p", "state.r_wr_r": "observation.state.r_wr_r", "state.r_hand_index": "observation.state.right_index", "state.r_hand_middle": "observation.state.right_middle", "state.r_hand_ring": "observation.state.right_ring", "state.r_hand_pinky": "observation.state.right_pinky", "state.r_hand_thumb_p": "observation.state.right_thumb", "state.r_hand_thumb_y": "observation.state.right_thumb_aux", "action.l_sh_p": "action.l_sh_p", "action.l_sh_r": "action.l_sh_r", "action.l_sh_y": "action.l_sh_y", "action.l_el_p": "action.l_el_p", "action.l_wr_y": "action.l_wr_y", "action.l_wr_p": "action.l_wr_p", "action.l_wr_r": "action.l_wr_r", "action.l_hand_index": "action.left_index", "action.l_hand_middle": "action.left_middle", "action.l_hand_ring": "action.left_ring", "action.l_hand_pinky": "action.left_pinky", "action.l_hand_thumb_p": "action.left_thumb", "action.l_hand_thumb_y": "action.left_thumb_aux", "action.r_sh_p": "action.r_sh_p", "action.r_sh_r": "action.r_sh_r", "action.r_sh_y": "action.r_sh_y", "action.r_el_p": "action.r_el_p", "action.r_wr_y": "action.r_wr_y", "action.r_wr_p": "action.r_wr_p", "action.r_wr_r": "action.r_wr_r", "action.r_hand_index": "action.right_index", "action.r_hand_middle": "action.right_middle", "action.r_hand_ring": "action.right_ring", "action.r_hand_pinky": "action.right_pinky", "action.r_hand_thumb_p": "action.right_thumb", "action.r_hand_thumb_y": "action.right_thumb_aux"}` |
| `statistics_joint_suffixes` | `["sh_p", "sh_r", "sh_y", "el_p", "wr_y", "wr_p", "wr_r"]` |
| `position_unit` | `"rad"` |
| `finger_joint_suffixes` | `["hand_index", "hand_middle", "hand_ring", "hand_pinky"]` |
| `wrist_joint_suffixes` | `["wr_y", "wr_p", "wr_r"]` |
| `arm_joint_suffixes` | `["sh_p", "sh_r", "sh_y", "el_p"]` |
| `validate_urdf_limits` | `false` |
| `finger_mapping_confirmed` | `false` |
| `joint_limit_tolerance_rad` | `1e-06` |
| `opening_calibration` | `"manual"` |
| `closed_at_upper` | `{"hand_index": true, "hand_middle": true, "hand_ring": true, "hand_pinky": true, "hand_thumb_p": false}` |
| `opening_reference_mode` | `"episode_tail"` |
| `opening_reference_tail_seconds` | `0.5` |
| `opening_reference_closed_quantile` | `0.9` |
| `opening_reference_fallback_suffixes` | `[]` |
| `opening_event_selection` | `"last"` |
| `phase_segmentation_mode` | `"time_based"` |
| `phase_smoothing_seconds` | `0.2` |
| `phase_grasp_hold_seconds` | `0.2` |
| `phase_transition_hold_seconds` | `0.1` |
| `opening_start_ratio` | `0.1` |
| `opening_complete_ratio` | `0.9` |
| `opening_hold_seconds` | `0.1` |
| `pre_opening_window_seconds` | `2.0` |
| `post_opening_window_seconds` | `1.0` |
| `post_release_window_seconds` | `0.4` |
| `pre_opening_low_wrist_height_threshold_m` | `-0.22` |
| `pre_opening_low_wrist_min_horizontal_speed_m_s` | `0.01` |
| `post_opening_peak_window_seconds` | `0.2` |
| `post_opening_wrist_angle_change_window_seconds` | `0.25` |
| `palm_tilt_axis` | `"z"` |
| `palm_motion_speed_threshold_m_s` | `0.01` |
| `palm_motion_hold_seconds` | `0.2` |
| `palm_path_min_travel_m` | `0.001` |
| `post_velocity_group` | `"wrist"` |
| `still_speed_threshold` | `0.01` |
| `stage_column` | `"stage"` |
| `stage_names` | `["approach", "grasp", "lift", "release"]` |
| `closed_positions` | `{"hand_index": 0.5532833, "hand_middle": 0.6063667, "hand_ring": 0.5992, "hand_pinky": 1.09635, "hand_thumb_p": -0.0043667}` |
| `open_positions` | `{"hand_index": 0.0321, "hand_middle": 0.0081667, "hand_ring": 0.0055, "hand_pinky": -0.0001, "hand_thumb_p": 0.0001667}` |

개방 진행도 = (현재 위치 − 닫힘 기준) / (열림 기준 − 닫힘 기준). 모든 손가락의 진행도가 시작 기준 이하인 닫힘을 관측한 뒤 마지막 완료 개방을 선택합니다. 하나 이상이 시작 기준을 초과하면 시작, 모든 손가락이 완료 기준 이상으로 유지 시간을 만족하면 완료입니다. 완료 시각은 유지 구간의 시작 샘플이며 시각을 보간하지 않습니다.

단위는 설정에 기록된 값입니다. position_unit 표기 자체가 수집 데이터의 물리 단위를 검증하지는 않습니다.

## 모델별 하이퍼파라미터 (실제 적용값)

모든 조합은 StandardScaler와 분류기를 Fold의 Train에서만 학습합니다. requested_parameters는 명시한 값, resolved_parameters는 기본값을 포함한 전체 적용값입니다.


개방 보정은 각 에피소드의 닫힘 방향 분위수와 종료 전 고정 구간 중앙값을 사용합니다. 검출 손가락의 방향은 closed_at_upper를 따르며 실제 끝점은 개별 실행의 opening_reference_positions.csv에 기록합니다. 완전 열림이 아닌 종료 자세 기준이며, 종료 자세가 열림을 나타내는지 영상 대조가 필요합니다.

### logistic_l2

모델: `logistic_regression` / 구현: `LogisticRegression` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "penalty": "l2",
    "C": 0.01,
    "solver": "lbfgs",
    "max_iter": 2000,
    "class_weight": "balanced"
  },
  "resolved_parameters": {
    "C": 0.01,
    "class_weight": "balanced",
    "dual": false,
    "fit_intercept": true,
    "intercept_scaling": 1,
    "l1_ratio": 0.0,
    "max_iter": 2000,
    "n_jobs": null,
    "penalty": "l2",
    "random_state": null,
    "solver": "lbfgs",
    "tol": 0.0001,
    "verbose": 0,
    "warm_start": false
  }
}
```

### linear_svm

모델: `linear_svm` / 구현: `LinearSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "C": 0.1,
    "class_weight": "balanced"
  },
  "resolved_parameters": {
    "C": 0.1,
    "class_weight": "balanced",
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
    "class_weight": "balanced"
  },
  "resolved_parameters": {
    "C": 1.0,
    "break_ties": false,
    "cache_size": 200,
    "class_weight": "balanced",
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

## Train 전용 증강 설정

증강이 활성화되면 각 Fold Train 원본에만 적용합니다. Valid는 원본으로 유지합니다.

```json
{
  "enabled": false,
  "save_timeseries": true,
  "include_fingers": false,
  "copies_per_original": 3,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "smooth",
  "warp_segments_range": [
    1,
    1
  ],
  "warp_rows_range": [
    1,
    3
  ],
  "max_gap_seconds": null
}
```

## 그룹별 실제 증강 설정

그룹별 enabled가 위 공통 enabled보다 우선합니다. 나머지 증강 파라미터는 공통값을 사용합니다.

### G1_grasp_orientation

```json
{
  "enabled": false,
  "save_timeseries": true,
  "include_fingers": false,
  "copies_per_original": 3,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "smooth",
  "warp_segments_range": [
    1,
    1
  ],
  "warp_rows_range": [
    1,
    3
  ],
  "max_gap_seconds": null
}
```

### G2_rotational_motion

```json
{
  "enabled": false,
  "save_timeseries": true,
  "include_fingers": false,
  "copies_per_original": 3,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "smooth",
  "warp_segments_range": [
    1,
    1
  ],
  "warp_rows_range": [
    1,
    3
  ],
  "max_gap_seconds": null
}
```

### G3_rotation_release

```json
{
  "enabled": false,
  "save_timeseries": true,
  "include_fingers": false,
  "copies_per_original": 3,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "smooth",
  "warp_segments_range": [
    1,
    1
  ],
  "warp_rows_range": [
    1,
    3
  ],
  "max_gap_seconds": null
}
```


## batch-cv 전체 실행 시간

- 상태: success
- 시작 시각: 2026-12-14T06:48:58+09:00
- 종료 시각: 2026-12-14T06:49:32+09:00
- 전체 소요 시간: 33.25초 (0.55분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

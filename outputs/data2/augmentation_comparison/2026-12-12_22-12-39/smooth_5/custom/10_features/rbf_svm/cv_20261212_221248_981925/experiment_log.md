# rbf_svm 분류 실험 로그

- 시작 시각: 2026-12-12T22:12:48+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: rbf_svm
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 10
- 특징: pre_opening_arm_speed, pre_opening_mean_finger_speed, tracking_error_mae, post_opening_wrist_speed, post_opening_arm_speed, approach_tracking_error_std, grasp_lift_thumb_finger_gap_mean, lift_hand_closure_slope, post_release_palm_angular_speed_max, transport_palm_y_velocity_mean
- 증강 설정: {"enabled": true, "save_timeseries": false, "include_fingers": false, "copies_per_original": 5, "amplitude_rad": 0.005, "knot_spacing_seconds": 0.5, "seed": 42, "method": "smooth", "warp_segments_range": [1, 1], "warp_rows_range": [1, 3], "max_gap_seconds": null}

## 실행 출력

```text
데이터셋: data2 / 분할: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/splits_data2 / 출력: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data2/augmentation_comparison/2026-12-12_22-12-39/smooth_5
모델: rbf_svm
모델 메타데이터:
{
  "name": "rbf_svm",
  "description": "RBF 커널 C-SVM (SVC)",
  "requested_parameters": {},
  "estimator_class": "SVC",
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
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 10

증강 설정:
{
  "enabled": true,
  "save_timeseries": false,
  "include_fingers": false,
  "copies_per_original": 5,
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
적용 범위: 각 Fold Train만 증강, 원본 유지 / Valid 원본 유지
변형: 선택한 손의 손목·팔에 부드러운 잡음, action/state 동일 적용 / timestamp 유지
손가락 유지: 개방 검출 시점 유지
원본당 증강 5개 / 위치 잡음 상한 ±0.005 rad / 기준점 간격 0.5초 / seed=42
사용하는 손: right

사용한 특징:
- pre_opening_arm_speed
- pre_opening_mean_finger_speed
- tracking_error_mae
- post_opening_wrist_speed
- post_opening_arm_speed
- approach_tracking_error_std
- grasp_lift_thumb_finger_gap_mean
- lift_hand_closure_slope
- post_release_palm_angular_speed_max
- transport_palm_y_velocity_mean

설정:
{
  "hand": "right",
  "source": "state",
  "timestamp_column": "timestamp",
  "timestamp_scale_to_seconds": 1.0,
  "column_mapping": {
    "state.l_sh_p": "observation.state.l_sh_p",
    "state.l_sh_r": "observation.state.l_sh_r",
    "state.l_sh_y": "observation.state.l_sh_y",
    "state.l_el_p": "observation.state.l_el_p",
    "state.l_wr_y": "observation.state.l_wr_y",
    "state.l_wr_p": "observation.state.l_wr_p",
    "state.l_wr_r": "observation.state.l_wr_r",
    "state.l_hand_index": "observation.state.left_index",
    "state.l_hand_middle": "observation.state.left_middle",
    "state.l_hand_ring": "observation.state.left_ring",
    "state.l_hand_pinky": "observation.state.left_pinky",
    "state.l_hand_thumb_p": "observation.state.left_thumb",
    "state.l_hand_thumb_y": "observation.state.left_thumb_aux",
    "state.r_sh_p": "observation.state.r_sh_p",
    "state.r_sh_r": "observation.state.r_sh_r",
    "state.r_sh_y": "observation.state.r_sh_y",
    "state.r_el_p": "observation.state.r_el_p",
    "state.r_wr_y": "observation.state.r_wr_y",
    "state.r_wr_p": "observation.state.r_wr_p",
    "state.r_wr_r": "observation.state.r_wr_r",
    "state.r_hand_index": "observation.state.right_index",
    "state.r_hand_middle": "observation.state.right_middle",
    "state.r_hand_ring": "observation.state.right_ring",
    "state.r_hand_pinky": "observation.state.right_pinky",
    "state.r_hand_thumb_p": "observation.state.right_thumb",
    "state.r_hand_thumb_y": "observation.state.right_thumb_aux",
    "action.l_sh_p": "action.l_sh_p",
    "action.l_sh_r": "action.l_sh_r",
    "action.l_sh_y": "action.l_sh_y",
    "action.l_el_p": "action.l_el_p",
    "action.l_wr_y": "action.l_wr_y",
    "action.l_wr_p": "action.l_wr_p",
    "action.l_wr_r": "action.l_wr_r",
    "action.l_hand_index": "action.left_index",
    "action.l_hand_middle": "action.left_middle",
    "action.l_hand_ring": "action.left_ring",
    "action.l_hand_pinky": "action.left_pinky",
    "action.l_hand_thumb_p": "action.left_thumb",
    "action.l_hand_thumb_y": "action.left_thumb_aux",
    "action.r_sh_p": "action.r_sh_p",
    "action.r_sh_r": "action.r_sh_r",
    "action.r_sh_y": "action.r_sh_y",
    "action.r_el_p": "action.r_el_p",
    "action.r_wr_y": "action.r_wr_y",
    "action.r_wr_p": "action.r_wr_p",
    "action.r_wr_r": "action.r_wr_r",
    "action.r_hand_index": "action.right_index",
    "action.r_hand_middle": "action.right_middle",
    "action.r_hand_ring": "action.right_ring",
    "action.r_hand_pinky": "action.right_pinky",
    "action.r_hand_thumb_p": "action.right_thumb",
    "action.r_hand_thumb_y": "action.right_thumb_aux"
  },
  "statistics_joint_suffixes": [
    "sh_p",
    "sh_r",
    "sh_y",
    "el_p",
    "wr_y",
    "wr_p",
    "wr_r"
  ],
  "position_unit": "rad",
  "finger_joint_suffixes": [
    "hand_index",
    "hand_middle",
    "hand_ring",
    "hand_pinky"
  ],
  "wrist_joint_suffixes": [
    "wr_y",
    "wr_p",
    "wr_r"
  ],
  "arm_joint_suffixes": [
    "sh_p",
    "sh_r",
    "sh_y",
    "el_p"
  ],
  "validate_urdf_limits": false,
  "finger_mapping_confirmed": false,
  "joint_limit_tolerance_rad": 1e-06,
  "opening_calibration": "manual",
  "closed_at_upper": {
    "hand_index": true,
    "hand_middle": true,
    "hand_ring": true,
    "hand_pinky": true,
    "hand_thumb_p": false
  },
  "opening_reference_mode": "episode_tail",
  "opening_reference_tail_seconds": 0.5,
  "opening_reference_closed_quantile": 0.9,
  "opening_event_selection": "last",
  "phase_segmentation_mode": "time_based",
  "phase_smoothing_seconds": 0.2,
  "phase_grasp_hold_seconds": 0.2,
  "phase_transition_hold_seconds": 0.1,
  "opening_start_ratio": 0.1,
  "opening_complete_ratio": 0.9,
  "opening_hold_seconds": 0.1,
  "pre_opening_window_seconds": 2.0,
  "post_opening_window_seconds": 1.0,
  "post_release_window_seconds": 0.4,
  "pre_opening_low_wrist_height_threshold_m": -0.22,
  "pre_opening_low_wrist_min_horizontal_speed_m_s": 0.01,
  "post_opening_peak_window_seconds": 0.2,
  "post_opening_wrist_angle_change_window_seconds": 0.25,
  "palm_tilt_axis": "z",
  "palm_motion_speed_threshold_m_s": 0.01,
  "palm_motion_hold_seconds": 0.2,
  "palm_path_min_travel_m": 0.001,
  "post_velocity_group": "wrist",
  "still_speed_threshold": 0.01,
  "stage_column": "stage",
  "stage_names": [
    "approach",
    "grasp",
    "lift",
    "release"
  ],
  "closed_positions": {
    "hand_index": 0.5532833,
    "hand_middle": 0.6063667,
    "hand_ring": 0.5992,
    "hand_pinky": 1.09635,
    "hand_thumb_p": -0.0043667
  },
  "open_positions": {
    "hand_index": 0.0321,
    "hand_middle": 0.0081667,
    "hand_ring": 0.0055,
    "hand_pinky": -0.0001,
    "hand_thumb_p": 0.0001667
  }
}

========================================
Fold 1
Train: (28, 10)
Valid: (7, 10)
Train 증강: 원본 28 + 증강 140 = 168
Train accuracy: 1.0000

[Fold 1 Valid]
accuracy: 0.4286
balanced_accuracy: 0.4583
macro_f1: 0.4167
failure_recall: 0.2500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 3]
 [1 2]]

========================================
Fold 2
Train: (28, 10)
Valid: (7, 10)
Train 증강: 원본 28 + 증강 140 = 168
Train accuracy: 1.0000

[Fold 2 Valid]
accuracy: 0.4286
balanced_accuracy: 0.4167
macro_f1: 0.4167
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [2 1]]

========================================
Fold 3
Train: (28, 10)
Valid: (7, 10)
Train 증강: 원본 28 + 증강 140 = 168
Train accuracy: 1.0000

[Fold 3 Valid]
accuracy: 0.4286
balanced_accuracy: 0.3750
macro_f1: 0.3000
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [3 0]]

========================================
Fold 4
Train: (28, 10)
Valid: (7, 10)
Train 증강: 원본 28 + 증강 140 = 168
Train accuracy: 1.0000

[Fold 4 Valid]
accuracy: 0.7143
balanced_accuracy: 0.5000
macro_f1: 0.4167
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[5 0]
 [2 0]]

========================================
Fold 5
Train: (28, 10)
Valid: (7, 10)
Train 증강: 원본 28 + 증강 140 = 168
Train accuracy: 0.9643

[Fold 5 Valid]
accuracy: 0.7143
balanced_accuracy: 0.8000
macro_f1: 0.7083
failure_recall: 0.6000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 2]
 [0 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.5429 ± 0.1565
balanced_accuracy: 0.5100 ± 0.1687
macro_f1: 0.4517 ± 0.1521
failure_recall: 0.6200 ± 0.2797

[Development 전체 OOF]
accuracy: 0.5429
balanced_accuracy: 0.5105
macro_f1: 0.5105
failure_recall: 0.6364
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[14  8]
 [ 8  5]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data2/augmentation_comparison/2026-12-12_22-12-39/smooth_5/custom/10_features/rbf_svm/cv_20261212_221248_981925

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-12-12T22:13:20+09:00
- 실행 시간: 31.31초

데이터셋: data2 / 분할: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/splits_data2 / 출력: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data2/classification_comparison
모델: logistic_regression
모델 메타데이터:
{
  "name": "logistic_regression",
  "description": "Logistic Regression",
  "requested_parameters": {
    "penalty": "l2",
    "C": 0.01,
    "solver": "lbfgs",
    "max_iter": 2000,
    "class_weight": "balanced"
  },
  "estimator_class": "LogisticRegression",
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
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 4

증강 설정:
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
증강: 비활성 (원본만 학습)
사용하는 손: auto

사용한 특징:
- release_object_tilt_deg
- axial_roll_transfer
- opening_finger_progress_dispersion_mean
- post_release_palm_angular_speed_max

설정:
{
  "hand": "auto",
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
  "opening_reference_fallback_suffixes": [],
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
Train: (28, 4)
Valid: (7, 4)
/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/.venv/lib/python3.14/site-packages/sklearn/linear_model/_logistic.py:1381: FutureWarning: 'penalty' was deprecated in version 1.8 and will be removed in 1.10. To avoid this warning, leave 'penalty' set to its default value and use 'l1_ratio' or 'C' instead. Use l1_ratio=0 instead of penalty='l2', l1_ratio=1 instead of penalty='l1', l1_ratio set to a float between 0 and 1 instead of penalty='elasticnet', and C=np.inf instead of penalty=None.
  warnings.warn(
Train accuracy: 0.8214

[Fold 1 Valid]
accuracy: 0.4286
balanced_accuracy: 0.5000
macro_f1: 0.3000
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 4]
 [0 3]]

========================================
Fold 2
Train: (28, 4)
Valid: (7, 4)
/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/.venv/lib/python3.14/site-packages/sklearn/linear_model/_logistic.py:1381: FutureWarning: 'penalty' was deprecated in version 1.8 and will be removed in 1.10. To avoid this warning, leave 'penalty' set to its default value and use 'l1_ratio' or 'C' instead. Use l1_ratio=0 instead of penalty='l2', l1_ratio=1 instead of penalty='l1', l1_ratio set to a float between 0 and 1 instead of penalty='elasticnet', and C=np.inf instead of penalty=None.
  warnings.warn(
Train accuracy: 0.7500

[Fold 2 Valid]
accuracy: 0.7143
balanced_accuracy: 0.6667
macro_f1: 0.6500
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[4 0]
 [2 1]]

========================================
Fold 3
Train: (28, 4)
Valid: (7, 4)
/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/.venv/lib/python3.14/site-packages/sklearn/linear_model/_logistic.py:1381: FutureWarning: 'penalty' was deprecated in version 1.8 and will be removed in 1.10. To avoid this warning, leave 'penalty' set to its default value and use 'l1_ratio' or 'C' instead. Use l1_ratio=0 instead of penalty='l2', l1_ratio=1 instead of penalty='l1', l1_ratio set to a float between 0 and 1 instead of penalty='elasticnet', and C=np.inf instead of penalty=None.
  warnings.warn(
Train accuracy: 0.6786

[Fold 3 Valid]
accuracy: 1.0000
balanced_accuracy: 1.0000
macro_f1: 1.0000
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[4 0]
 [0 3]]

========================================
Fold 4
Train: (28, 4)
Valid: (7, 4)
/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/.venv/lib/python3.14/site-packages/sklearn/linear_model/_logistic.py:1381: FutureWarning: 'penalty' was deprecated in version 1.8 and will be removed in 1.10. To avoid this warning, leave 'penalty' set to its default value and use 'l1_ratio' or 'C' instead. Use l1_ratio=0 instead of penalty='l2', l1_ratio=1 instead of penalty='l1', l1_ratio set to a float between 0 and 1 instead of penalty='elasticnet', and C=np.inf instead of penalty=None.
  warnings.warn(
Train accuracy: 0.8214

[Fold 4 Valid]
accuracy: 0.5714
balanced_accuracy: 0.5500
macro_f1: 0.5333
failure_recall: 0.6000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 2]
 [1 1]]

========================================
Fold 5
Train: (28, 4)
Valid: (7, 4)
/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/.venv/lib/python3.14/site-packages/sklearn/linear_model/_logistic.py:1381: FutureWarning: 'penalty' was deprecated in version 1.8 and will be removed in 1.10. To avoid this warning, leave 'penalty' set to its default value and use 'l1_ratio' or 'C' instead. Use l1_ratio=0 instead of penalty='l2', l1_ratio=1 instead of penalty='l1', l1_ratio set to a float between 0 and 1 instead of penalty='elasticnet', and C=np.inf instead of penalty=None.
  warnings.warn(
Train accuracy: 0.7500

[Fold 5 Valid]
accuracy: 0.5714
balanced_accuracy: 0.7000
macro_f1: 0.5714
failure_recall: 0.4000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 3]
 [0 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6571 ± 0.2167
balanced_accuracy: 0.6833 ± 0.1951
macro_f1: 0.6110 ± 0.2536
failure_recall: 0.6000 ± 0.4243

[Development 전체 OOF]
accuracy: 0.6571
balanced_accuracy: 0.6801
macro_f1: 0.6546
failure_recall: 0.5909
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[13  9]
 [ 3 10]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data2/classification_comparison/batch_cv/20261214_064858_917250/G3_rotation_release/logistic_l2

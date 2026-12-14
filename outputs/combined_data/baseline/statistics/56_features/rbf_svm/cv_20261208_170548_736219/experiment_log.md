# rbf_svm 분류 실험 로그

- 시작 시각: 2026-12-08T17:05:48+09:00
- 실행 모드: `cv`
- 특징 모드: `statistics`
- 특징 버전: `statistics_v1`
- 모델: rbf_svm
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 56
- 특징: mean__state.l_sh_p, mean__state.l_sh_r, mean__state.l_sh_y, mean__state.l_el_p, mean__state.l_wr_y, mean__state.l_wr_p, mean__state.l_wr_r, mean__state.r_sh_p, mean__state.r_sh_r, mean__state.r_sh_y, mean__state.r_el_p, mean__state.r_wr_y, mean__state.r_wr_p, mean__state.r_wr_r, std__state.l_sh_p, std__state.l_sh_r, std__state.l_sh_y, std__state.l_el_p, std__state.l_wr_y, std__state.l_wr_p, std__state.l_wr_r, std__state.r_sh_p, std__state.r_sh_r, std__state.r_sh_y, std__state.r_el_p, std__state.r_wr_y, std__state.r_wr_p, std__state.r_wr_r, min__state.l_sh_p, min__state.l_sh_r, min__state.l_sh_y, min__state.l_el_p, min__state.l_wr_y, min__state.l_wr_p, min__state.l_wr_r, min__state.r_sh_p, min__state.r_sh_r, min__state.r_sh_y, min__state.r_el_p, min__state.r_wr_y, min__state.r_wr_p, min__state.r_wr_r, max__state.l_sh_p, max__state.l_sh_r, max__state.l_sh_y, max__state.l_el_p, max__state.l_wr_y, max__state.l_wr_p, max__state.l_wr_r, max__state.r_sh_p, max__state.r_sh_r, max__state.r_sh_y, max__state.r_el_p, max__state.r_wr_y, max__state.r_wr_p, max__state.r_wr_r
- 증강 설정: {"enabled": false, "save_timeseries": true, "include_fingers": true, "copies_per_original": 1, "amplitude_rad": 0.005, "knot_spacing_seconds": 0.5, "seed": 42, "method": "smooth"}

## 실행 출력

```text
데이터셋: combined / 분할: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/combined_splits / 출력: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/combined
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
특징 버전: statistics_v1
특징 모드: statistics
입력 종류: state
특징 수: 56

증강 설정:
{
  "enabled": false,
  "save_timeseries": true,
  "include_fingers": true,
  "copies_per_original": 1,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "smooth"
}
증강: 비활성 (원본만 학습)
사용 범위: 좌우 관절 전체 26개

사용한 특징:
- mean__state.l_sh_p
- mean__state.l_sh_r
- mean__state.l_sh_y
- mean__state.l_el_p
- mean__state.l_wr_y
- mean__state.l_wr_p
- mean__state.l_wr_r
- mean__state.r_sh_p
- mean__state.r_sh_r
- mean__state.r_sh_y
- mean__state.r_el_p
- mean__state.r_wr_y
- mean__state.r_wr_p
- mean__state.r_wr_r
- std__state.l_sh_p
- std__state.l_sh_r
- std__state.l_sh_y
- std__state.l_el_p
- std__state.l_wr_y
- std__state.l_wr_p
- std__state.l_wr_r
- std__state.r_sh_p
- std__state.r_sh_r
- std__state.r_sh_y
- std__state.r_el_p
- std__state.r_wr_y
- std__state.r_wr_p
- std__state.r_wr_r
- min__state.l_sh_p
- min__state.l_sh_r
- min__state.l_sh_y
- min__state.l_el_p
- min__state.l_wr_y
- min__state.l_wr_p
- min__state.l_wr_r
- min__state.r_sh_p
- min__state.r_sh_r
- min__state.r_sh_y
- min__state.r_el_p
- min__state.r_wr_y
- min__state.r_wr_p
- min__state.r_wr_r
- max__state.l_sh_p
- max__state.l_sh_r
- max__state.l_sh_y
- max__state.l_el_p
- max__state.l_wr_y
- max__state.l_wr_p
- max__state.l_wr_r
- max__state.r_sh_p
- max__state.r_sh_r
- max__state.r_sh_y
- max__state.r_el_p
- max__state.r_wr_y
- max__state.r_wr_p
- max__state.r_wr_r

설정:
{
  "hand": "left",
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
    "hand_pinky",
    "hand_ring",
    "hand_thumb_p"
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
    "hand_pinky": true,
    "hand_ring": true,
    "hand_thumb_y": true,
    "hand_thumb_p": true
  },
  "opening_reference_mode": "fixed",
  "opening_reference_tail_seconds": null,
  "opening_reference_closed_quantile": null,
  "opening_event_selection": "first",
  "phase_segmentation_mode": "legacy_samples",
  "phase_smoothing_seconds": null,
  "phase_grasp_hold_seconds": null,
  "phase_transition_hold_seconds": null,
  "opening_start_ratio": 0.1,
  "opening_complete_ratio": 0.9,
  "opening_hold_seconds": 0.1,
  "pre_opening_window_seconds": 2.0,
  "post_opening_window_seconds": 1.0,
  "post_release_window_seconds": 0.4,
  "pre_opening_low_wrist_height_threshold_m": null,
  "pre_opening_low_wrist_min_horizontal_speed_m_s": null,
  "post_opening_peak_window_seconds": null,
  "post_opening_wrist_angle_change_window_seconds": 0.25,
  "palm_tilt_axis": null,
  "palm_motion_speed_threshold_m_s": null,
  "palm_motion_hold_seconds": null,
  "palm_path_min_travel_m": null,
  "post_velocity_group": "wrist",
  "still_speed_threshold": null,
  "stage_column": null,
  "stage_names": [],
  "closed_positions": {
    "hand_index": 1.5432607,
    "hand_middle": 1.5707963,
    "hand_pinky": 1.5707963,
    "hand_ring": 1.5707963,
    "hand_thumb_p": 0.9540282
  },
  "open_positions": {
    "hand_index": 9.362675e-08,
    "hand_middle": 0.0,
    "hand_pinky": 0.0,
    "hand_ring": 0.0,
    "hand_thumb_p": 0.0
  }
}

========================================
Fold 1
Train: (60, 56)
Valid: (15, 56)
Train accuracy: 0.7333

[Fold 1 Valid]
accuracy: 0.5333
balanced_accuracy: 0.5357
macro_f1: 0.5333
failure_recall: 0.5714
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[4 3]
 [4 4]]

========================================
Fold 2
Train: (60, 56)
Valid: (15, 56)
Train accuracy: 0.6500

[Fold 2 Valid]
accuracy: 0.7333
balanced_accuracy: 0.7500
macro_f1: 0.7222
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[7 0]
 [4 4]]

========================================
Fold 3
Train: (60, 56)
Valid: (15, 56)
Train accuracy: 0.7500

[Fold 3 Valid]
accuracy: 0.7333
balanced_accuracy: 0.7500
macro_f1: 0.7222
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[7 0]
 [4 4]]

========================================
Fold 4
Train: (60, 56)
Valid: (15, 56)
Train accuracy: 0.7333

[Fold 4 Valid]
accuracy: 0.6000
balanced_accuracy: 0.5833
macro_f1: 0.5833
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[6 3]
 [3 3]]

========================================
Fold 5
Train: (60, 56)
Valid: (15, 56)
Train accuracy: 0.7333

[Fold 5 Valid]
accuracy: 0.7333
balanced_accuracy: 0.7222
macro_f1: 0.7222
failure_recall: 0.7778
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[7 2]
 [2 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6667 ± 0.0943
balanced_accuracy: 0.6683 ± 0.1013
macro_f1: 0.6567 ± 0.0915
failure_recall: 0.8032 ± 0.1939

[Development 전체 OOF]
accuracy: 0.6667
balanced_accuracy: 0.6613
macro_f1: 0.6579
failure_recall: 0.7949
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[31  8]
 [17 19]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/combined/statistics/56_features/rbf_svm/cv_20261208_170548_736219

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-12-08T17:05:49+09:00
- 실행 시간: 0.76초

# extra_trees 분류 실험 로그

- 시작 시각: 2026-12-02T20:07:58+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: extra_trees
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 11
- 특징: pre_opening_arm_speed, pre_opening_mean_finger_speed, tracking_error_mae, post_opening_wrist_speed, post_opening_arm_speed, approach_tracking_error_std, grasp_lift_thumb_finger_gap_mean, lift_hand_closure_slope, post_release_palm_angular_speed_max, transport_palm_y_velocity_mean, opening_finger_midpoint_spread_s
- 증강 설정: {"enabled": true, "save_timeseries": false, "include_fingers": true, "copies_per_original": 3, "amplitude_rad": 0.001, "knot_spacing_seconds": 0.5, "seed": 42, "method": "jittering"}

## 실행 출력

```text
모델: extra_trees
모델 메타데이터:
{
  "name": "extra_trees",
  "description": "Extra Trees",
  "requested_parameters": {},
  "estimator_class": "ExtraTreesClassifier",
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
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 11

증강 설정:
{
  "enabled": true,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.001,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "jittering"
}
적용 범위: 각 Fold Train만 증강, 원본 유지 / Valid 원본 유지
변형: 선택한 손의 손목·팔·설정된 손가락에 프레임별 독립 균등 잡음 (Jittering), action/state 동일 적용 / timestamp 유지
손가락 변형 후 개방 시작·완료를 다시 검출합니다. 관찰 구간 변경으로 추종 오차 특징도 달라질 수 있습니다.
원본당 증강 3개 / 위치 잡음 상한 ±0.001 rad / 프레임마다 독립 표본, knot_spacing_seconds 미사용 / seed=42
사용하는 손: left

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
- opening_finger_midpoint_spread_s

설정:
{
  "hand": "left",
  "source": "state",
  "timestamp_column": "timestamp",
  "timestamp_scale_to_seconds": 1.0,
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
  "opening_start_ratio": 0.1,
  "opening_complete_ratio": 0.9,
  "opening_hold_seconds": 0.1,
  "pre_opening_window_seconds": 2.0,
  "post_opening_window_seconds": 1.0,
  "post_release_window_seconds": 0.4,
  "pre_opening_low_wrist_height_threshold_m": -0.23,
  "pre_opening_low_wrist_min_horizontal_speed_m_s": 0.03,
  "post_opening_peak_window_seconds": 0.7,
  "post_opening_wrist_angle_change_window_seconds": 0.25,
  "palm_tilt_axis": "x",
  "palm_motion_speed_threshold_m_s": 0.02,
  "palm_motion_hold_seconds": 0.1,
  "palm_path_min_travel_m": 0.0001,
  "post_velocity_group": "arm",
  "still_speed_threshold": 0.01,
  "stage_column": "stage",
  "stage_names": [
    "approach",
    "grasp",
    "lift",
    "release"
  ],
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
Train: (32, 11)
Valid: (8, 11)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 1 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7333
macro_f1: 0.7333
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [1 4]]

========================================
Fold 2
Train: (32, 11)
Valid: (8, 11)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 2 Valid]
accuracy: 1.0000
balanced_accuracy: 1.0000
macro_f1: 1.0000
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [0 5]]

========================================
Fold 3
Train: (32, 11)
Valid: (8, 11)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 3 Valid]
accuracy: 1.0000
balanced_accuracy: 1.0000
macro_f1: 1.0000
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [0 5]]

========================================
Fold 4
Train: (32, 11)
Valid: (8, 11)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 4 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7500
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [1 3]]

========================================
Fold 5
Train: (32, 11)
Valid: (8, 11)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 5 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7333
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [0 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.8500 ± 0.1369
balanced_accuracy: 0.8467 ± 0.1401
macro_f1: 0.8433 ± 0.1432
failure_recall: 0.7833 ± 0.2173

[Development 전체 OOF]
accuracy: 0.8500
balanced_accuracy: 0.8389
macro_f1: 0.8438
failure_recall: 0.7647
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[13  4]
 [ 2 21]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/11_features/extra_trees/cv_20261202_200758_734397

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-12-02T20:08:31+09:00
- 실행 시간: 32.61초

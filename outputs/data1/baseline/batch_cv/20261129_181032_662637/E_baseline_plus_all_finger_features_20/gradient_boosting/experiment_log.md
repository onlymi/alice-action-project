모델: gradient_boosting
모델 메타데이터:
{
  "name": "gradient_boosting",
  "description": "Gradient Boosting",
  "requested_parameters": {},
  "estimator_class": "GradientBoostingClassifier",
  "resolved_parameters": {
    "ccp_alpha": 0.0,
    "criterion": "deprecated",
    "init": null,
    "learning_rate": 0.1,
    "loss": "log_loss",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 1,
    "min_samples_split": 2,
    "min_weight_fraction_leaf": 0.0,
    "n_estimators": 100,
    "n_iter_no_change": null,
    "random_state": 42,
    "subsample": 1.0,
    "tol": 0.0001,
    "validation_fraction": 0.1,
    "verbose": 0,
    "warm_start": false
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 20

증강 설정:
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
증강: 비활성 (원본만 학습)
사용하는 손: left

사용한 특징:
- pre_opening_arm_speed
- pre_opening_mean_finger_speed
- tracking_error_mae
- post_opening_wrist_speed
- post_opening_arm_speed
- opening_complete_finger_progress__hand_index
- opening_complete_finger_progress__hand_middle
- opening_complete_finger_progress__hand_pinky
- opening_complete_finger_progress__hand_ring
- opening_complete_finger_progress__hand_thumb_p
- opening_mean_finger_progress_rate__hand_index
- opening_mean_finger_progress_rate__hand_middle
- opening_mean_finger_progress_rate__hand_pinky
- opening_mean_finger_progress_rate__hand_ring
- opening_mean_finger_progress_rate__hand_thumb_p
- pre_opening_mean_finger_speed__hand_index
- pre_opening_mean_finger_speed__hand_middle
- pre_opening_mean_finger_speed__hand_pinky
- pre_opening_mean_finger_speed__hand_ring
- pre_opening_mean_finger_speed__hand_thumb_p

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
  "post_opening_peak_window_seconds": 0.7,
  "post_velocity_group": "arm",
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
Train: (32, 20)
Valid: (8, 20)
Train accuracy: 1.0000

[Fold 1 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5667
macro_f1: 0.5636
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [1 4]]

========================================
Fold 2
Train: (32, 20)
Valid: (8, 20)
Train accuracy: 1.0000

[Fold 2 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6333
macro_f1: 0.6190
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [2 3]]

========================================
Fold 3
Train: (32, 20)
Valid: (8, 20)
Train accuracy: 1.0000

[Fold 3 Valid]
accuracy: 0.6250
balanced_accuracy: 0.7000
macro_f1: 0.6190
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [3 2]]

========================================
Fold 4
Train: (32, 20)
Valid: (8, 20)
Train accuracy: 1.0000

[Fold 4 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.5000
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [2 2]]

========================================
Fold 5
Train: (32, 20)
Valid: (8, 20)
Train accuracy: 1.0000

[Fold 5 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.4667
failure_recall: 0.2500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 3]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.5750 ± 0.0685
balanced_accuracy: 0.5800 ± 0.0869
macro_f1: 0.5537 ± 0.0691
failure_recall: 0.5500 ± 0.2981

[Development 전체 OOF]
accuracy: 0.5750
balanced_accuracy: 0.5691
macro_f1: 0.5683
failure_recall: 0.5294
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 9  8]
 [ 9 14]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261129_181032_662637/E_baseline_plus_all_finger_features_20/gradient_boosting

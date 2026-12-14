모델: knn
모델 메타데이터:
{
  "name": "knn",
  "description": "KNN 최근접 이웃 분류",
  "requested_parameters": {
    "n_neighbors": 5
  },
  "estimator_class": "KNeighborsClassifier",
  "resolved_parameters": {
    "algorithm": "auto",
    "leaf_size": 30,
    "metric": "minkowski",
    "metric_params": null,
    "n_jobs": null,
    "n_neighbors": 5,
    "p": 2,
    "weights": "uniform"
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 4
사용하는 손: left

사용한 특징:
- pre_opening_mean_finger_position__hand_index
- pre_opening_mean_finger_position__hand_middle
- pre_opening_mean_finger_position__hand_pinky
- pre_opening_mean_finger_position__hand_ring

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
Train: (32, 4)
Valid: (8, 4)
Train accuracy: 0.6562

[Fold 1 Valid]
accuracy: 0.5000
balanced_accuracy: 0.4000
macro_f1: 0.3333
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [1 4]]

========================================
Fold 2
Train: (32, 4)
Valid: (8, 4)
Train accuracy: 0.6875

[Fold 2 Valid]
accuracy: 0.5000
balanced_accuracy: 0.4000
macro_f1: 0.3333
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [1 4]]

========================================
Fold 3
Train: (32, 4)
Valid: (8, 4)
Train accuracy: 0.6250

[Fold 3 Valid]
accuracy: 0.2500
balanced_accuracy: 0.2000
macro_f1: 0.2000
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [3 2]]

========================================
Fold 4
Train: (32, 4)
Valid: (8, 4)
Train accuracy: 0.6562

[Fold 4 Valid]
accuracy: 0.3750
balanced_accuracy: 0.3750
macro_f1: 0.2727
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 4]
 [1 3]]

========================================
Fold 5
Train: (32, 4)
Valid: (8, 4)
Train accuracy: 0.7188

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.4500 ± 0.1425
balanced_accuracy: 0.4000 ± 0.1510
macro_f1: 0.3517 ± 0.1592
failure_recall: 0.1000 ± 0.2236

[Development 전체 OOF]
accuracy: 0.4500
balanced_accuracy: 0.4066
macro_f1: 0.3732
failure_recall: 0.1176
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 2 15]
 [ 7 16]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261126_021020_795019/A_pre_finger_positions_4/knn_5

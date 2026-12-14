모델: kmeans
모델 메타데이터:
{
  "name": "kmeans",
  "description": "K-means 군집 + Train 다수 라벨 분류",
  "requested_parameters": {},
  "estimator_class": "KMeansClassifier",
  "resolved_parameters": {
    "max_iter": 300,
    "n_clusters": 2,
    "n_init": 10,
    "random_state": 42,
    "tol": 0.0001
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
- state__pre_opening_arm_speed
- state__pre_opening_mean_finger_speed
- tracking_error_mae
- state__post_opening_wrist_speed
- state__post_opening_arm_speed
- state__opening_mean_finger_progress_rate__hand_index
- state__opening_mean_finger_progress_rate__hand_middle
- state__opening_mean_finger_progress_rate__hand_pinky
- state__opening_mean_finger_progress_rate__hand_ring
- state__opening_mean_finger_progress_rate__hand_thumb_p
- state__post_opening_wrist_angle_change__wr_r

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
  "pre_opening_low_wrist_height_threshold_m": -0.23,
  "pre_opening_low_wrist_min_horizontal_speed_m_s": 0.03,
  "post_opening_peak_window_seconds": 0.7,
  "post_opening_wrist_angle_change_window_seconds": 0.25,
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
Train accuracy: 0.5625
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261201_182235_172685/C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_1/kmeans_clusters.png

[Fold 1 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5000
macro_f1: 0.3846
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [0 5]]

========================================
Fold 2
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.5625
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261201_182235_172685/C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_2/kmeans_clusters.png

[Fold 2 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5000
macro_f1: 0.3846
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [0 5]]

========================================
Fold 3
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.5938
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261201_182235_172685/C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_3/kmeans_clusters.png

[Fold 3 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5333
macro_f1: 0.5000
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [3 2]]

========================================
Fold 4
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.5938
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261201_182235_172685/C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_4/kmeans_clusters.png

[Fold 4 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.3333
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 4]
 [0 4]]

========================================
Fold 5
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.5938
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261201_182235_172685/C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_5/kmeans_clusters.png

[Fold 5 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.3333
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 4]
 [0 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.5500 ± 0.0685
balanced_accuracy: 0.5067 ± 0.0149
macro_f1: 0.3872 ± 0.0681
failure_recall: 0.1333 ± 0.2981

[Development 전체 OOF]
accuracy: 0.5500
balanced_accuracy: 0.4936
macro_f1: 0.4357
failure_recall: 0.1176
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 2 15]
 [ 3 20]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261201_182235_172685/C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans

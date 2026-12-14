모델: linear_svm
모델 메타데이터:
{
  "name": "linear_svm",
  "description": "Linear SVM (LinearSVC)",
  "requested_parameters": {
    "C": 1.0
  },
  "estimator_class": "LinearSVC",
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
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 9

증강 설정:
{
  "enabled": true,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
적용 범위: 각 Fold Train만 증강, 원본 유지 / Valid 원본 유지
변형: 선택한 손의 손목·팔·설정된 손가락에 부드러운 잡음, action/state 동일 적용 / timestamp 유지
손가락 변형 후 개방 시작·완료를 다시 검출합니다. 관찰 구간 변경으로 추종 오차 특징도 달라질 수 있습니다.
원본당 증강 3개 / 위치 잡음 상한 ±0.05 rad / 기준점 간격 0.5초 / seed=42
사용하는 손: left

사용한 특징:
- post_opening_wrist_speed
- post_opening_arm_speed
- pre_opening_arm_speed
- pre_opening_mean_finger_speed
- tracking_error_mae
- opening_wrist_speed
- opening_arm_speed
- post_opening_peak_wrist_speed
- post_opening_peak_arm_speed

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
Train: (32, 9)
Valid: (8, 9)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.8750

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
Train: (32, 9)
Valid: (8, 9)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.7188

[Fold 2 Valid]
accuracy: 0.8750
balanced_accuracy: 0.9000
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [1 4]]

========================================
Fold 3
Train: (32, 9)
Valid: (8, 9)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.6875

[Fold 3 Valid]
accuracy: 0.7500
balanced_accuracy: 0.8000
macro_f1: 0.7500
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [2 3]]

========================================
Fold 4
Train: (32, 9)
Valid: (8, 9)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.8125

[Fold 4 Valid]
accuracy: 0.2500
balanced_accuracy: 0.2500
macro_f1: 0.2000
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [4 0]]

========================================
Fold 5
Train: (32, 9)
Valid: (8, 9)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.6875

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [2 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6250 ± 0.2339
balanced_accuracy: 0.6283 ± 0.2501
macro_f1: 0.6011 ± 0.2543
failure_recall: 0.7167 ± 0.2981

[Development 전체 OOF]
accuracy: 0.6250
balanced_accuracy: 0.6355
macro_f1: 0.6248
failure_recall: 0.7059
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[12  5]
 [10 13]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/batch_cv/20261126_153730_068098/D_candidate_9_aug/linear_svm

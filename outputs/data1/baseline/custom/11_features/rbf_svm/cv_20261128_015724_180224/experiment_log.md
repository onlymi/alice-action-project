# rbf_svm 분류 실험 로그

- 시작 시각: 2026-11-28T01:57:24+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: rbf_svm
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 11
- 특징: pre_opening_arm_speed, pre_opening_mean_finger_speed, pre_opening_mean_finger_speed__hand_thumb_p, pre_opening_mean_abs_acceleration__arm, pre_opening_mean_abs_acceleration__finger, pre_opening_mean_abs_acceleration__hand_thumb_p, opening_wrist_speed_iqr, opening_arm_speed_iqr, tracking_error_mae, post_opening_wrist_speed, post_opening_arm_speed
- 증강 설정: {"enabled": false, "save_timeseries": false, "include_fingers": true, "copies_per_original": 3, "amplitude_rad": 0.05, "knot_spacing_seconds": 0.5, "seed": 42}

## 실행 출력

```text
모델: rbf_svm
모델 메타데이터:
{
  "name": "rbf_svm",
  "description": "RBF 커널 C-SVM (SVC)",
  "requested_parameters": {
    "C": 1.0,
    "class_weight": null
  },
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
- pre_opening_arm_speed
- pre_opening_mean_finger_speed
- pre_opening_mean_finger_speed__hand_thumb_p
- pre_opening_mean_abs_acceleration__arm
- pre_opening_mean_abs_acceleration__finger
- pre_opening_mean_abs_acceleration__hand_thumb_p
- opening_wrist_speed_iqr
- opening_arm_speed_iqr
- tracking_error_mae
- post_opening_wrist_speed
- post_opening_arm_speed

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
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.9375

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
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.9375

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
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.9062

[Fold 3 Valid]
accuracy: 0.8750
balanced_accuracy: 0.9000
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [1 4]]

========================================
Fold 4
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.9375

[Fold 4 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7333
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [0 4]]

========================================
Fold 5
Train: (32, 11)
Valid: (8, 11)
Train accuracy: 0.9062

[Fold 5 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7333
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [0 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.7750 ± 0.1046
balanced_accuracy: 0.7733 ± 0.1377
macro_f1: 0.7553 ± 0.1279
failure_recall: 0.6667 ± 0.3118

[Development 전체 OOF]
accuracy: 0.7750
balanced_accuracy: 0.7583
macro_f1: 0.7630
failure_recall: 0.6471
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[11  6]
 [ 3 20]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/11_features/rbf_svm/cv_20261128_015724_180224

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-11-28T01:57:27+09:00
- 실행 시간: 3.76초

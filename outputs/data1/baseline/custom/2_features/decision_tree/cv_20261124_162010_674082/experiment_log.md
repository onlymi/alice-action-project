# decision_tree 분류 실험 로그

- 시작 시각: 2026-11-24T16:20:10+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: decision_tree
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 2
- 특징: post_opening_wrist_speed, post_opening_arm_speed
- 증강: 없음

## 실행 출력

```text
모델: decision_tree
모델 메타데이터:
{
  "name": "decision_tree",
  "description": "결정트리 (DecisionTreeClassifier)",
  "requested_parameters": {},
  "estimator_class": "DecisionTreeClassifier",
  "resolved_parameters": {
    "ccp_alpha": 0.0,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 2,
    "min_samples_split": 2,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 2
사용하는 손: left

사용한 특징:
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
  "pre_opening_window_seconds": 0.5,
  "post_opening_window_seconds": 0.5,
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
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.7812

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
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.7812

[Fold 2 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5333
macro_f1: 0.5000
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [3 2]]

========================================
Fold 3
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.7500

[Fold 3 Valid]
accuracy: 0.8750
balanced_accuracy: 0.8333
macro_f1: 0.8545
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [0 5]]

========================================
Fold 4
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.7812

[Fold 4 Valid]
accuracy: 0.3750
balanced_accuracy: 0.3750
macro_f1: 0.3651
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [3 1]]

========================================
Fold 5
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.7812

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.5636
failure_recall: 0.2500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 3]
 [0 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6250 ± 0.1976
balanced_accuracy: 0.6200 ± 0.1774
macro_f1: 0.6033 ± 0.1930
failure_recall: 0.5500 ± 0.1826

[Development 전체 OOF]
accuracy: 0.6250
balanced_accuracy: 0.6125
macro_f1: 0.6132
failure_recall: 0.5294
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 9  8]
 [ 7 16]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/decision_tree/cv_20261124_162010_674082

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-11-24T16:20:12+09:00
- 실행 시간: 1.46초

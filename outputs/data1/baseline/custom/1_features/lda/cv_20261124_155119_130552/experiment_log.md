# LDA 기준 실험 로그

- 시작 시각: 2026-11-24T15:51:19+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: LDA
- Solver: `lsqr`
- Shrinkage: `auto`
- 정규화: `StandardScaler`
- 특징 수: 1
- 특징: finger_completion_spread_s
- 증강: 없음

## 실행 출력

```text
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 1
사용하는 손: left

사용한 특징:
- finger_completion_spread_s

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
Train: (32, 1)
Valid: (8, 1)
Train accuracy: 0.5000

[Fold 1 Valid]
accuracy: 0.7500
balanced_accuracy: 0.6667
macro_f1: 0.6667
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [0 5]]

========================================
Fold 2
Train: (32, 1)
Valid: (8, 1)
Train accuracy: 0.5625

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
Train: (32, 1)
Valid: (8, 1)
Train accuracy: 0.5938

[Fold 3 Valid]
accuracy: 0.3750
balanced_accuracy: 0.3000
macro_f1: 0.2727
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [2 3]]

========================================
Fold 4
Train: (32, 1)
Valid: (8, 1)
Train accuracy: 0.5938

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
Train: (32, 1)
Valid: (8, 1)
Train accuracy: 0.5938

[Fold 5 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.3333
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 4]
 [0 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.5250 ± 0.1369
balanced_accuracy: 0.4733 ± 0.1362
macro_f1: 0.3879 ± 0.1580
failure_recall: 0.0667 ± 0.1491

[Development 전체 OOF]
accuracy: 0.5250
balanced_accuracy: 0.4642
macro_f1: 0.3866
failure_recall: 0.0588
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 1 16]
 [ 3 20]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/1_features/cv_20261124_155119_130552

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-11-24T15:51:19+09:00
- 실행 시간: 0.64초

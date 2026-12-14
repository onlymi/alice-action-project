# kmeans 분류 실험 로그

- 시작 시각: 2026-11-25T03:50:22+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: kmeans
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 2
- 특징: post_opening_wrist_speed, post_opening_arm_speed
- 증강: 없음

## 실행 출력

```text
모델: kmeans
모델 메타데이터:
{
  "name": "kmeans",
  "description": "K-means 군집 + Train 다수 라벨 분류",
  "requested_parameters": {
    "n_clusters": 3
  },
  "estimator_class": "KMeansClassifier",
  "resolved_parameters": {
    "max_iter": 300,
    "n_clusters": 3,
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
  "pre_opening_window_seconds": 2.0,
  "post_opening_window_seconds": 1.0,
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
Train accuracy: 0.6562
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/kmeans/cv_20261125_035022_460082/fold_1/kmeans_clusters.png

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
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.6250
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/kmeans/cv_20261125_035022_460082/fold_2/kmeans_clusters.png

[Fold 2 Valid]
accuracy: 0.7500
balanced_accuracy: 0.6667
macro_f1: 0.6667
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [0 5]]

========================================
Fold 3
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.6875
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/kmeans/cv_20261125_035022_460082/fold_3/kmeans_clusters.png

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
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.6875
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/kmeans/cv_20261125_035022_460082/fold_4/kmeans_clusters.png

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
Train: (32, 2)
Valid: (8, 2)
Train accuracy: 0.6875
K-means 시각화 저장: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/kmeans/cv_20261125_035022_460082/fold_5/kmeans_clusters.png

[Fold 5 Valid]
accuracy: 0.1250
balanced_accuracy: 0.1250
macro_f1: 0.1111
failure_recall: 0.2500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 3]
 [4 0]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.5500 ± 0.2592
balanced_accuracy: 0.5183 ± 0.2533
macro_f1: 0.4491 ± 0.2597
failure_recall: 0.3167 ± 0.4099

[Development 전체 OOF]
accuracy: 0.5500
balanced_accuracy: 0.5166
macro_f1: 0.5055
failure_recall: 0.2941
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 5 12]
 [ 6 17]]

검증 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/2_features/kmeans/cv_20261125_035022_460082

```

## 실행 상태

- 상태: 성공
- 종료 시각: 2026-11-25T03:50:26+09:00
- 실행 시간: 4.07초

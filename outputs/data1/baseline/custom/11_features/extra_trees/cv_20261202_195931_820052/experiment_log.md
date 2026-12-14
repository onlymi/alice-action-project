# extra_trees 분류 실험 로그

- 시작 시각: 2026-12-02T19:59:31+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: extra_trees
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 11
- 특징: pre_opening_arm_speed, pre_opening_mean_finger_speed, tracking_error_mae, post_opening_wrist_speed, post_opening_arm_speed, approach_tracking_error_std, grasp_lift_thumb_finger_gap_mean, lift_hand_closure_slope, post_release_palm_angular_speed_max, transport_palm_y_velocity_mean, opening_finger_midpoint_spread_s
- 증강 설정: {"enabled": true, "save_timeseries": false, "include_fingers": true, "copies_per_original": 1, "amplitude_rad": 0.3, "knot_spacing_seconds": 0.5, "seed": 42}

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
  "copies_per_original": 1,
  "amplitude_rad": 0.3,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
적용 범위: 각 Fold Train만 증강, 원본 유지 / Valid 원본 유지
변형: 선택한 손의 손목·팔·설정된 손가락에 부드러운 잡음, action/state 동일 적용 / timestamp 유지
손가락 변형 후 개방 시작·완료를 다시 검출합니다. 관찰 구간 변경으로 추종 오차 특징도 달라질 수 있습니다.
원본당 증강 1개 / 위치 잡음 상한 ±0.3 rad / 기준점 간격 0.5초 / seed=42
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
Traceback (most recent call last):
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/extractor.py", line 173, in _extract_single_source
    joint_speeds = mean_absolute_velocity(
        group_episode.timestamps,
    ...<2 lines>...
        window_end,
    )
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/kinematics.py", line 126, in mean_absolute_velocity
    raise ValueError(
    ...<2 lines>...
    )
ValueError: 요청한 관찰 구간 전체가 에피소드 안에 있어야 합니다.

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/cli.py", line 185, in main
    runner.run_cv(output_dir)
    ~~~~~~~~~~~~~^^^^^^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/runner.py", line 680, in run_cv
    X_fit, y_fit = augment_train(train, X_train, y_train, FEATURE_CONFIG,
                   ~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                ACTIVE_FEATURE_NAMES, augmentation, fold, fold_output_dir)
                                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/augmentation/training.py", line 19, in augment_train
    values = extract_episode_features(path, feature_config, feature_names=feature_names)
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/extractor.py", line 46, in extract_episode_features
    values = _extract_single_source(
        path, config, base_names, opening_source=opening_source, velocity_source=velocity_source,
    )
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/extractor.py", line 283, in _extract_single_source
    raise ValueError(f"{path.name}: {exc}") from exc
ValueError: 0003_label0_episode_000004_aug001.csv: 요청한 관찰 구간 전체가 에피소드 안에 있어야 합니다.

```

## 실행 상태

- 상태: 실패
- 종료 시각: 2026-12-02T19:59:33+09:00
- 실행 시간: 1.69초

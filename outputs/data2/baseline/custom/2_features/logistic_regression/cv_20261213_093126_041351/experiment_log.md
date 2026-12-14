# logistic_regression 분류 실험 로그

- 시작 시각: 2026-12-13T09:31:26+09:00
- 실행 모드: `cv`
- 특징 모드: `custom`
- 특징 버전: `motion_v3`
- 모델: logistic_regression
- 모델 설정: `model_config.json`
- 정규화: `StandardScaler`
- 특징 수: 2
- 특징: grasp_max_hand_closure, opening_start_palm_tilt_rad
- 증강 설정: {"enabled": false, "save_timeseries": true, "include_fingers": false, "copies_per_original": 3, "amplitude_rad": 0.005, "knot_spacing_seconds": 0.5, "seed": 42, "method": "smooth", "warp_segments_range": [1, 1], "warp_rows_range": [1, 3], "max_gap_seconds": null}

## 실행 출력

```text
데이터셋: data2 / 분할: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/splits_data2 / 출력: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data2/baseline
모델: logistic_regression
모델 메타데이터:
{
  "name": "logistic_regression",
  "description": "Logistic Regression",
  "requested_parameters": {
    "l1_ratio": 0.0
  },
  "estimator_class": "LogisticRegression",
  "resolved_parameters": {
    "C": 1.0,
    "class_weight": null,
    "dual": false,
    "fit_intercept": true,
    "intercept_scaling": 1,
    "l1_ratio": 0.0,
    "max_iter": 1000,
    "n_jobs": null,
    "penalty": "deprecated",
    "random_state": null,
    "solver": "lbfgs",
    "tol": 0.0001,
    "verbose": 0,
    "warm_start": false
  },
  "preprocessing": "StandardScaler",
  "sklearn_version": "1.9.1"
}
특징 버전: motion_v3
특징 모드: custom
입력 종류: state
특징 수: 2

증강 설정:
{
  "enabled": false,
  "save_timeseries": true,
  "include_fingers": false,
  "copies_per_original": 3,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42,
  "method": "smooth",
  "warp_segments_range": [
    1,
    1
  ],
  "warp_rows_range": [
    1,
    3
  ],
  "max_gap_seconds": null
}
증강: 비활성 (원본만 학습)
사용하는 손: right

사용한 특징:
- grasp_max_hand_closure
- opening_start_palm_tilt_rad

설정:
{
  "hand": "right",
  "source": "state",
  "timestamp_column": "timestamp",
  "timestamp_scale_to_seconds": 1.0,
  "column_mapping": {
    "state.l_sh_p": "observation.state.l_sh_p",
    "state.l_sh_r": "observation.state.l_sh_r",
    "state.l_sh_y": "observation.state.l_sh_y",
    "state.l_el_p": "observation.state.l_el_p",
    "state.l_wr_y": "observation.state.l_wr_y",
    "state.l_wr_p": "observation.state.l_wr_p",
    "state.l_wr_r": "observation.state.l_wr_r",
    "state.l_hand_index": "observation.state.left_index",
    "state.l_hand_middle": "observation.state.left_middle",
    "state.l_hand_ring": "observation.state.left_ring",
    "state.l_hand_pinky": "observation.state.left_pinky",
    "state.l_hand_thumb_p": "observation.state.left_thumb",
    "state.l_hand_thumb_y": "observation.state.left_thumb_aux",
    "state.r_sh_p": "observation.state.r_sh_p",
    "state.r_sh_r": "observation.state.r_sh_r",
    "state.r_sh_y": "observation.state.r_sh_y",
    "state.r_el_p": "observation.state.r_el_p",
    "state.r_wr_y": "observation.state.r_wr_y",
    "state.r_wr_p": "observation.state.r_wr_p",
    "state.r_wr_r": "observation.state.r_wr_r",
    "state.r_hand_index": "observation.state.right_index",
    "state.r_hand_middle": "observation.state.right_middle",
    "state.r_hand_ring": "observation.state.right_ring",
    "state.r_hand_pinky": "observation.state.right_pinky",
    "state.r_hand_thumb_p": "observation.state.right_thumb",
    "state.r_hand_thumb_y": "observation.state.right_thumb_aux",
    "action.l_sh_p": "action.l_sh_p",
    "action.l_sh_r": "action.l_sh_r",
    "action.l_sh_y": "action.l_sh_y",
    "action.l_el_p": "action.l_el_p",
    "action.l_wr_y": "action.l_wr_y",
    "action.l_wr_p": "action.l_wr_p",
    "action.l_wr_r": "action.l_wr_r",
    "action.l_hand_index": "action.left_index",
    "action.l_hand_middle": "action.left_middle",
    "action.l_hand_ring": "action.left_ring",
    "action.l_hand_pinky": "action.left_pinky",
    "action.l_hand_thumb_p": "action.left_thumb",
    "action.l_hand_thumb_y": "action.left_thumb_aux",
    "action.r_sh_p": "action.r_sh_p",
    "action.r_sh_r": "action.r_sh_r",
    "action.r_sh_y": "action.r_sh_y",
    "action.r_el_p": "action.r_el_p",
    "action.r_wr_y": "action.r_wr_y",
    "action.r_wr_p": "action.r_wr_p",
    "action.r_wr_r": "action.r_wr_r",
    "action.r_hand_index": "action.right_index",
    "action.r_hand_middle": "action.right_middle",
    "action.r_hand_ring": "action.right_ring",
    "action.r_hand_pinky": "action.right_pinky",
    "action.r_hand_thumb_p": "action.right_thumb",
    "action.r_hand_thumb_y": "action.right_thumb_aux"
  },
  "statistics_joint_suffixes": [
    "sh_p",
    "sh_r",
    "sh_y",
    "el_p",
    "wr_y",
    "wr_p",
    "wr_r"
  ],
  "position_unit": "rad",
  "finger_joint_suffixes": [
    "hand_index",
    "hand_middle",
    "hand_ring",
    "hand_pinky",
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
    "hand_ring": true,
    "hand_pinky": true,
    "hand_thumb_p": false
  },
  "opening_reference_mode": "episode_tail",
  "opening_reference_tail_seconds": 0.5,
  "opening_reference_closed_quantile": 0.9,
  "opening_event_selection": "last",
  "phase_segmentation_mode": "time_based",
  "phase_smoothing_seconds": 0.2,
  "phase_grasp_hold_seconds": 0.2,
  "phase_transition_hold_seconds": 0.1,
  "opening_start_ratio": 0.1,
  "opening_complete_ratio": 0.9,
  "opening_hold_seconds": 0.1,
  "pre_opening_window_seconds": 2.0,
  "post_opening_window_seconds": 1.0,
  "post_release_window_seconds": 0.4,
  "pre_opening_low_wrist_height_threshold_m": -0.22,
  "pre_opening_low_wrist_min_horizontal_speed_m_s": 0.01,
  "post_opening_peak_window_seconds": 0.2,
  "post_opening_wrist_angle_change_window_seconds": 0.25,
  "palm_tilt_axis": "z",
  "palm_motion_speed_threshold_m_s": 0.01,
  "palm_motion_hold_seconds": 0.2,
  "palm_path_min_travel_m": 0.001,
  "post_velocity_group": "wrist",
  "still_speed_threshold": 0.01,
  "stage_column": "stage",
  "stage_names": [
    "approach",
    "grasp",
    "lift",
    "release"
  ],
  "closed_positions": {
    "hand_index": 0.5532833,
    "hand_middle": 0.6063667,
    "hand_ring": 0.5992,
    "hand_pinky": 1.09635,
    "hand_thumb_p": -0.0043667
  },
  "open_positions": {
    "hand_index": 0.0321,
    "hand_middle": 0.0081667,
    "hand_ring": 0.0055,
    "hand_pinky": -0.0001,
    "hand_thumb_p": 0.0001667
  }
}
Traceback (most recent call last):
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/extractor.py", line 131, in _extract_single_source
    opening_config = resolve_opening_config(opening_config, finger_positions, opening_episode.timestamps)
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/opening/events.py", line 46, in resolve_opening_config
    raise ValueError(f"{suffix}: 종료 자세와 닫힘 기준을 구별할 관측 범위가 부족합니다.")
ValueError: hand_thumb_p: 종료 자세와 닫힘 기준을 구별할 관측 범위가 부족합니다.

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/cli.py", line 189, in main
    runner.run_cv(output_dir)
    ~~~~~~~~~~~~~^^^^^^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/runner.py", line 495, in run_cv
    execute_cv(sys.modules[__name__], output_dir)
    ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/cv/runner.py", line 106, in run_cv
    X_train, y_train = baseline.load_dataset(train)
                       ~~~~~~~~~~~~~~~~~~~~~^^^^^^^
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/training/runner.py", line 293, in load_dataset
    features = extract_episode_features(
        path,
        FEATURE_CONFIG,
        feature_names=ACTIVE_FEATURE_NAMES,
    )
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/extractor.py", line 50, in extract_episode_features
    values = _extract_single_source(
        path, config, base_names, opening_source=opening_source, velocity_source=velocity_source,
    )
  File "/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/src/features/extractor.py", line 199, in _extract_single_source
    raise ValueError(f"{path.name}: {exc}") from exc
ValueError: episode_000011.csv: hand_thumb_p: 종료 자세와 닫힘 기준을 구별할 관측 범위가 부족합니다.

```

## 실행 상태

- 상태: 실패
- 종료 시각: 2026-12-13T09:31:26+09:00
- 실행 시간: 0.27초

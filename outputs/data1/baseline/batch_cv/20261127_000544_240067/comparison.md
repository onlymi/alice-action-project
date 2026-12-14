# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 |
| B_baseline_heights_7_no_aug | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7000 ± 0.1677<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 |
| C_baseline_spatial_speeds_7_no_aug | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 |
| D_baseline_thumb_progress_6_no_aug | 0.6750 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7750 ± 0.1046<br>범위: 0.6250~0.8750 | 0.8000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1896<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1896<br>범위: 0.5000~0.8750 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.7150 ± 0.1146<br>범위: 0.5667~0.8333 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.6367 ± 0.1464<br>범위: 0.5000~0.8333 | 0.6700 ± 0.1356<br>범위: 0.5000~0.8333 | 0.6250 ± 0.1605<br>범위: 0.5000~0.9000 | 0.6717 ± 0.1467<br>범위: 0.5000~0.9000 |
| B_baseline_heights_7_no_aug | 0.6817 ± 0.1762<br>범위: 0.4000~0.8333 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.6767 ± 0.1977<br>범위: 0.4000~0.9000 | 0.6500 ± 0.1106<br>범위: 0.5000~0.7500 | 0.6700 ± 0.1356<br>범위: 0.5000~0.8333 | 0.6250 ± 0.0954<br>범위: 0.5000~0.7333 | 0.6517 ± 0.1595<br>범위: 0.5000~0.9000 |
| C_baseline_spatial_speeds_7_no_aug | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.6417 ± 0.0972<br>범위: 0.5333~0.7500 | 0.7350 ± 0.1392<br>범위: 0.5667~0.9000 | 0.6700 ± 0.1356<br>범위: 0.5000~0.8333 | 0.6700 ± 0.1356<br>범위: 0.5000~0.8333 | 0.6250 ± 0.0954<br>범위: 0.5000~0.7333 | 0.6183 ± 0.1014<br>범위: 0.5000~0.7333 |
| D_baseline_thumb_progress_6_no_aug | 0.6567 ± 0.0739<br>범위: 0.5667~0.7333 | 0.7783 ± 0.1325<br>범위: 0.5667~0.9000 | 0.7983 ± 0.1437<br>범위: 0.5667~0.9000 | 0.6883 ± 0.1856<br>범위: 0.5000~0.9000 | 0.6883 ± 0.1856<br>범위: 0.5000~0.9000 | 0.7333 ± 0.1487<br>범위: 0.5667~0.9000 | 0.7333 ± 0.1487<br>범위: 0.5667~0.9000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.7041 ± 0.1146<br>범위: 0.5636~0.8545 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.6303 ± 0.1576<br>범위: 0.5000~0.8545 | 0.6541 ± 0.1411<br>범위: 0.5000~0.8545 | 0.5934 ± 0.1618<br>범위: 0.4667~0.8730 | 0.6283 ± 0.1503<br>범위: 0.4667~0.8730 |
| B_baseline_heights_7_no_aug | 0.6581 ± 0.1998<br>범위: 0.3333~0.8545 | 0.6721 ± 0.0993<br>범위: 0.5636~0.7500 | 0.6376 ± 0.2269<br>범위: 0.3333~0.8730 | 0.6299 ± 0.1034<br>범위: 0.5000~0.7333 | 0.6541 ± 0.1411<br>범위: 0.5000~0.8545 | 0.5893 ± 0.0975<br>범위: 0.4667~0.7333 | 0.6045 ± 0.1612<br>범위: 0.4667~0.8730 |
| C_baseline_spatial_speeds_7_no_aug | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.6188 ± 0.1077<br>범위: 0.5000~0.7333 | 0.7176 ± 0.1505<br>범위: 0.5636~0.8730 | 0.6541 ± 0.1411<br>범위: 0.5000~0.8545 | 0.6541 ± 0.1411<br>범위: 0.5000~0.8545 | 0.5893 ± 0.0975<br>범위: 0.4667~0.7333 | 0.5765 ± 0.1055<br>범위: 0.4667~0.7333 |
| D_baseline_thumb_progress_6_no_aug | 0.6537 ± 0.0762<br>범위: 0.5636~0.7333 | 0.7586 ± 0.1274<br>범위: 0.5636~0.8730 | 0.7832 ± 0.1368<br>범위: 0.5636~0.8730 | 0.6553 ± 0.2018<br>범위: 0.4667~0.8730 | 0.6553 ± 0.2018<br>범위: 0.4667~0.8730 | 0.6985 ± 0.1609<br>범위: 0.5636~0.8730 | 0.6985 ± 0.1609<br>범위: 0.5636~0.8730 |

## failure_recall

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7500 ± 0.2764<br>범위: 0.3333~1.0000 | 0.8833 ± 0.1624<br>범위: 0.6667~1.0000 |
| B_baseline_heights_7_no_aug | 0.5833 ± 0.3727<br>범위: 0.0000~1.0000 | 0.6000 ± 0.3084<br>범위: 0.2500~1.0000 | 0.4333 ± 0.3970<br>범위: 0.0000~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7500 ± 0.2764<br>범위: 0.3333~1.0000 | 0.8833 ± 0.1624<br>범위: 0.6667~1.0000 |
| C_baseline_spatial_speeds_7_no_aug | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.4833 ± 0.1900<br>범위: 0.2500~0.6667 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7500 ± 0.2764<br>범위: 0.3333~1.0000 | 0.8167 ± 0.1708<br>범위: 0.6667~1.0000 |
| D_baseline_thumb_progress_6_no_aug | 0.5833 ± 0.1667<br>범위: 0.3333~0.7500 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.8167 ± 0.2911<br>범위: 0.3333~1.0000 | 0.8167 ± 0.2911<br>범위: 0.3333~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_baseline_5_no_aug | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed` |
| B_baseline_heights_7_no_aug | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `opening_start_elbow_height_m`, `opening_start_wrist_height_m` |
| C_baseline_spatial_speeds_7_no_aug | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `opening_elbow_linear_speed_m_s`, `opening_wrist_linear_speed_m_s` |
| D_baseline_thumb_progress_6_no_aug | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `opening_mean_finger_progress_rate__hand_thumb_p` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `pre_opening_arm_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `opening_start_elbow_height_m` | 개방 시작 시 팔꿈치(el_p 관절 원점)의 URDF FK 위치. torso_link 기준 Z 성분, 단위 m. 바닥·상자 기준 아님; 몸통 움직임 미반영. |
| `opening_start_wrist_height_m` | 개방 시작 시 손목(wr_y 관절 원점)의 URDF FK 위치. torso_link 기준 Z 성분, 단위 m. 바닥·상자 기준 아님; 몸통 움직임 미반영. |
| `opening_elbow_linear_speed_m_s` | 개방 시작~완료 동안 torso_link 기준 팔꿈치 FK 위치의 구간별 유클리드 이동거리 합/시간. 경계 선형 보간, 단위 m/s. 샘플 간 공간 궤적을 직선 근사. |
| `opening_wrist_linear_speed_m_s` | 개방 시작~완료 동안 torso_link 기준 손목 FK 위치의 구간별 유클리드 이동거리 합/시간. 경계 선형 보간, 단위 m/s. 샘플 간 공간 궤적을 직선 근사. |
| `opening_mean_finger_progress_rate__hand_thumb_p` | hand_thumb_p: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |

## 특징 계산 기준 (실제 적용값)

아래 값은 실행 시작 시 저장한 공통 설정입니다. 선택한 특징에 관련된 항목만 계산에 사용합니다.

| 설정 | 값 |
|---|---|
| `hand` | `"left"` |
| `source` | `"state"` |
| `timestamp_column` | `"timestamp"` |
| `timestamp_scale_to_seconds` | `1.0` |
| `position_unit` | `"rad"` |
| `finger_joint_suffixes` | `["hand_index", "hand_middle", "hand_pinky", "hand_ring", "hand_thumb_p"]` |
| `wrist_joint_suffixes` | `["wr_y", "wr_p", "wr_r"]` |
| `arm_joint_suffixes` | `["sh_p", "sh_r", "sh_y", "el_p"]` |
| `validate_urdf_limits` | `false` |
| `finger_mapping_confirmed` | `false` |
| `joint_limit_tolerance_rad` | `1e-06` |
| `opening_calibration` | `"manual"` |
| `closed_at_upper` | `{"hand_index": true, "hand_middle": true, "hand_pinky": true, "hand_ring": true, "hand_thumb_y": true, "hand_thumb_p": true}` |
| `opening_start_ratio` | `0.1` |
| `opening_complete_ratio` | `0.9` |
| `opening_hold_seconds` | `0.1` |
| `pre_opening_window_seconds` | `2.0` |
| `post_opening_window_seconds` | `1.0` |
| `post_opening_peak_window_seconds` | `0.7` |
| `post_velocity_group` | `"arm"` |
| `still_speed_threshold` | `null` |
| `stage_column` | `null` |
| `stage_names` | `[]` |
| `closed_positions` | `{"hand_index": 1.5432607, "hand_middle": 1.5707963, "hand_pinky": 1.5707963, "hand_ring": 1.5707963, "hand_thumb_p": 0.9540282}` |
| `open_positions` | `{"hand_index": 9.362675e-08, "hand_middle": 0.0, "hand_pinky": 0.0, "hand_ring": 0.0, "hand_thumb_p": 0.0}` |

개방 진행도 = (현재 위치 − 닫힘 기준) / (열림 기준 − 닫힘 기준). 모든 손가락의 진행도가 시작 기준 이하인 닫힘을 관측한 뒤 첫 개방을 찾습니다. 하나 이상이 시작 기준을 초과하면 시작, 모든 손가락이 완료 기준 이상으로 유지 시간을 만족하면 완료입니다. 완료 시각은 유지 구간의 시작 샘플이며 시각을 보간하지 않습니다.

단위는 설정에 기록된 값입니다. position_unit 표기 자체가 수집 데이터의 물리 단위를 검증하지는 않습니다.

## 모델별 하이퍼파라미터 (실제 적용값)

모든 조합은 StandardScaler와 분류기를 Fold의 Train에서만 학습합니다. requested_parameters는 명시한 값, resolved_parameters는 기본값을 포함한 전체 적용값입니다.

### lda

모델: `lda` / 구현: `LinearDiscriminantAnalysis` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "covariance_estimator": null,
    "n_components": null,
    "priors": null,
    "shrinkage": "auto",
    "solver": "lsqr",
    "store_covariance": false,
    "tol": 0.0001
  }
}
```

### linear_svm

모델: `linear_svm` / 구현: `LinearSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "C": 1.0
  },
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
  }
}
```

### rbf_svm

모델: `rbf_svm` / 구현: `SVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "C": 1.0,
    "gamma": "scale",
    "class_weight": null
  },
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
  }
}
```

### decision_tree_depth2_leaf2

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 2,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 2,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### decision_tree_depth2_leaf4

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 2,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 2,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### decision_tree_depth3_leaf2

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 3,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 2,
    "min_samples_split": 4,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

### decision_tree_depth3_leaf4

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "criterion": "gini",
    "max_depth": 3,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "ccp_alpha": 0.01,
    "class_weight": null,
    "random_state": 42
  },
  "resolved_parameters": {
    "ccp_alpha": 0.01,
    "class_weight": null,
    "criterion": "gini",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 4,
    "min_samples_split": 8,
    "min_weight_fraction_leaf": 0.0,
    "monotonic_cst": null,
    "random_state": 42,
    "splitter": "best"
  }
}
```

## Train 전용 증강 설정

증강이 활성화되면 각 Fold Train 원본에만 적용합니다. Valid는 원본으로 유지합니다.

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

## 그룹별 실제 증강 설정

그룹별 enabled가 위 공통 enabled보다 우선합니다. 나머지 증강 파라미터는 공통값을 사용합니다.

### A_baseline_5_no_aug

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### B_baseline_heights_7_no_aug

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### C_baseline_spatial_speeds_7_no_aug

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### D_baseline_thumb_progress_6_no_aug

```json
{
  "enabled": false,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```


## batch-cv 전체 실행 시간

- 상태: success
- 시작 시각: 2026-11-27T00:05:44+09:00
- 종료 시각: 2026-11-27T00:08:22+09:00
- 전체 소요 시간: 158.67초 (2.64분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

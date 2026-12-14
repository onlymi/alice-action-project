# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 |
| B_baseline_5_aug | 0.6750 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7500 ± 0.0884<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 |
| C_candidate_9_no_aug | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5250 ± 0.2562<br>범위: 0.1250~0.7500 | 0.7500 ± 0.1768<br>범위: 0.6250~1.0000 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.5500 ± 0.1425<br>범위: 0.3750~0.7500 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 |
| D_candidate_9_aug | 0.6000 ± 0.2236<br>범위: 0.3750~0.8750 | 0.6250 ± 0.2339<br>범위: 0.2500~0.8750 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.5750 ± 0.2437<br>범위: 0.2500~0.8750 | 0.6000 ± 0.2054<br>범위: 0.3750~0.8750 | 0.6250 ± 0.1976<br>범위: 0.3750~0.8750 | 0.6250 ± 0.1976<br>범위: 0.3750~0.8750 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.7150 ± 0.1146<br>범위: 0.5667~0.8333 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6500 ± 0.1374<br>범위: 0.5000~0.8333 | 0.6583 ± 0.1539<br>범위: 0.5000~0.9000 | 0.6517 ± 0.1595<br>범위: 0.5000~0.9000 |
| B_baseline_5_aug | 0.6833 ± 0.1300<br>범위: 0.5667~0.9000 | 0.7033 ± 0.1405<br>범위: 0.5667~0.9000 | 0.7783 ± 0.1325<br>범위: 0.5667~0.9000 | 0.7150 ± 0.1283<br>범위: 0.5667~0.9000 | 0.7150 ± 0.1283<br>범위: 0.5667~0.9000 | 0.7400 ± 0.1182<br>범위: 0.5667~0.9000 | 0.7150 ± 0.1283<br>범위: 0.5667~0.9000 |
| C_candidate_9_no_aug | 0.6650 ± 0.1458<br>범위: 0.5000~0.8333 | 0.5117 ± 0.2713<br>범위: 0.1250~0.8000 | 0.7433 ± 0.1934<br>범위: 0.5667~1.0000 | 0.5267 ± 0.0983<br>범위: 0.4667~0.7000 | 0.5567 ± 0.1623<br>범위: 0.3667~0.7500 | 0.5850 ± 0.0980<br>범위: 0.4667~0.7000 | 0.5717 ± 0.0942<br>범위: 0.4667~0.7000 |
| D_candidate_9_aug | 0.6033 ± 0.2410<br>범위: 0.3750~0.9000 | 0.6283 ± 0.2501<br>범위: 0.2500~0.9000 | 0.7233 ± 0.1630<br>범위: 0.5667~0.9000 | 0.5667 ± 0.2574<br>범위: 0.2500~0.9000 | 0.5917 ± 0.2227<br>범위: 0.3750~0.9000 | 0.6250 ± 0.2115<br>범위: 0.3750~0.9000 | 0.6250 ± 0.2115<br>범위: 0.3750~0.9000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.7041 ± 0.1146<br>범위: 0.5636~0.8545 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6236 ± 0.1650<br>범위: 0.4667~0.8545 | 0.6172 ± 0.1532<br>범위: 0.4667~0.8730 | 0.6045 ± 0.1612<br>범위: 0.4667~0.8730 |
| B_baseline_5_aug | 0.6588 ± 0.1222<br>범위: 0.5636~0.8730 | 0.6849 ± 0.1255<br>범위: 0.5636~0.8730 | 0.7586 ± 0.1274<br>범위: 0.5636~0.8730 | 0.6934 ± 0.1315<br>범위: 0.5636~0.8730 | 0.6934 ± 0.1315<br>범위: 0.5636~0.8730 | 0.7273 ± 0.1097<br>범위: 0.5636~0.8730 | 0.6934 ± 0.1315<br>범위: 0.5636~0.8730 |
| C_candidate_9_no_aug | 0.6574 ± 0.1436<br>범위: 0.5000~0.8545 | 0.4856 ± 0.2715<br>범위: 0.1111~0.7500 | 0.7239 ± 0.2005<br>범위: 0.5636~1.0000 | 0.5038 ± 0.0660<br>범위: 0.4667~0.6190 | 0.5368 ± 0.1424<br>범위: 0.3651~0.7333 | 0.5470 ± 0.0768<br>범위: 0.4667~0.6190 | 0.5359 ± 0.0672<br>범위: 0.4667~0.6190 |
| D_candidate_9_aug | 0.5834 ± 0.2277<br>범위: 0.3651~0.8730 | 0.6011 ± 0.2543<br>범위: 0.2000~0.8730 | 0.7096 ± 0.1509<br>범위: 0.5636~0.8730 | 0.5513 ± 0.2649<br>범위: 0.2000~0.8730 | 0.5658 ± 0.2418<br>범위: 0.2727~0.8730 | 0.5963 ± 0.2357<br>범위: 0.2727~0.8730 | 0.5963 ± 0.2357<br>범위: 0.2727~0.8730 |

## failure_recall

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|
| A_baseline_5_no_aug | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.8167 ± 0.2911<br>범위: 0.3333~1.0000 | 0.8833 ± 0.1624<br>범위: 0.6667~1.0000 |
| B_baseline_5_aug | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6500 ± 0.3555<br>범위: 0.2500~1.0000 | 0.6500 ± 0.3555<br>범위: 0.2500~1.0000 | 0.7000 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6500 ± 0.3555<br>범위: 0.2500~1.0000 |
| C_candidate_9_no_aug | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.4833 ± 0.3837<br>범위: 0.0000~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.4833 ± 0.3028<br>범위: 0.2500~1.0000 | 0.5333 ± 0.2739<br>범위: 0.3333~1.0000 | 0.6500 ± 0.3555<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3354<br>범위: 0.3333~1.0000 |
| D_candidate_9_aug | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.5833 ± 0.2887<br>범위: 0.3333~1.0000 | 0.6333 ± 0.2923<br>범위: 0.3333~1.0000 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_baseline_5_no_aug | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae` |
| B_baseline_5_aug | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae` |
| C_candidate_9_no_aug | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `opening_wrist_speed`, `opening_arm_speed`, `post_opening_peak_wrist_speed`, `post_opening_peak_arm_speed` |
| D_candidate_9_aug | `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `opening_wrist_speed`, `opening_arm_speed`, `post_opening_peak_wrist_speed`, `post_opening_peak_arm_speed` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_arm_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `opening_wrist_speed` | 개방 시작~완료 동안 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `opening_arm_speed` | 개방 시작~완료 동안 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_peak_wrist_speed` | 개방 완료 후 0.7초와 겹치는 기록 구간에서 손목 모든 관절의 최대 절댓값 속력. 샘플 간 차분 근사, 단위: rad/s. |
| `post_opening_peak_arm_speed` | 개방 완료 후 0.7초와 겹치는 기록 구간에서 팔 모든 관절의 최대 절댓값 속력. 샘플 간 차분 근사, 단위: rad/s. |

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
  "enabled": true,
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

### B_baseline_5_aug

```json
{
  "enabled": true,
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.05,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

### C_candidate_9_no_aug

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

### D_candidate_9_aug

```json
{
  "enabled": true,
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
- 시작 시각: 2026-11-26T15:37:30+09:00
- 종료 시각: 2026-11-26T15:41:36+09:00
- 전체 소요 시간: 246.47초 (4.11분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | knn_3 | knn_5 | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|---|---|
| A_thumb_initial_duration_1_no_aug | 0.6500 ± 0.1369<br>범위: 0.5000~0.7500 | 0.6500 ± 0.1369<br>범위: 0.5000~0.7500 | 0.6000 ± 0.1369<br>범위: 0.5000~0.7500 | 0.4500 ± 0.1896<br>범위: 0.2500~0.7500 | 0.4250 ± 0.0685<br>범위: 0.3750~0.5000 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 |
| B_thumb_max_reversal_1_no_aug | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5250 ± 0.1046<br>범위: 0.3750~0.6250 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5250 ± 0.1046<br>범위: 0.3750~0.6250 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.4250 ± 0.1118<br>범위: 0.2500~0.5000 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.4250 ± 0.1118<br>범위: 0.2500~0.5000 |
| C_thumb_completion_delay_1_no_aug | 0.5250 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5250 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.4250 ± 0.2271<br>범위: 0.1250~0.6250 | 0.4500 ± 0.1677<br>범위: 0.2500~0.6250 | 0.5250 ± 0.1630<br>범위: 0.3750~0.7500 | 0.5000 ± 0.1250<br>범위: 0.3750~0.6250 | 0.5250 ± 0.1630<br>범위: 0.3750~0.7500 | 0.5000 ± 0.1250<br>범위: 0.3750~0.6250 |
| D_thumb_timing_reversal_3_no_aug | 0.5250 ± 0.2404<br>범위: 0.1250~0.7500 | 0.5000 ± 0.2165<br>범위: 0.1250~0.6250 | 0.5500 ± 0.1425<br>범위: 0.3750~0.7500 | 0.4500 ± 0.1118<br>범위: 0.3750~0.6250 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.6000 ± 0.1630<br>범위: 0.3750~0.7500 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5500 ± 0.2092<br>범위: 0.2500~0.7500 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | knn_3 | knn_5 | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|---|---|
| A_thumb_initial_duration_1_no_aug | 0.6100 ± 0.1535<br>범위: 0.4000~0.7500 | 0.6100 ± 0.1535<br>범위: 0.4000~0.7500 | 0.5600 ± 0.1362<br>범위: 0.4000~0.7333 | 0.4767 ± 0.1964<br>범위: 0.2000~0.7500 | 0.4467 ± 0.0869<br>범위: 0.3000~0.5000 | 0.6350 ± 0.1407<br>범위: 0.4000~0.7500 | 0.6350 ± 0.1407<br>범위: 0.4000~0.7500 | 0.6350 ± 0.1407<br>범위: 0.4000~0.7500 | 0.6350 ± 0.1407<br>범위: 0.4000~0.7500 |
| B_thumb_max_reversal_1_no_aug | 0.5000 ± 0.0000<br>범위: 0.5000~0.5000 | 0.5000 ± 0.0000<br>범위: 0.5000~0.5000 | 0.4600 ± 0.0894<br>범위: 0.3000~0.5000 | 0.5317 ± 0.0791<br>범위: 0.4333~0.6250 | 0.5717 ± 0.0666<br>범위: 0.5000~0.6333 | 0.5317 ± 0.0791<br>범위: 0.4333~0.6250 | 0.4867 ± 0.0960<br>범위: 0.3333~0.6000 | 0.5317 ± 0.0791<br>범위: 0.4333~0.6250 | 0.4867 ± 0.0960<br>범위: 0.3333~0.6000 |
| C_thumb_completion_delay_1_no_aug | 0.4733 ± 0.0596<br>범위: 0.3667~0.5000 | 0.4733 ± 0.0596<br>범위: 0.3667~0.5000 | 0.5267 ± 0.0435<br>범위: 0.5000~0.6000 | 0.3967 ± 0.2227<br>범위: 0.1250~0.6250 | 0.4483 ± 0.1652<br>범위: 0.2500~0.6250 | 0.5717 ± 0.1416<br>범위: 0.3750~0.7500 | 0.5333 ± 0.1203<br>범위: 0.3750~0.6333 | 0.5717 ± 0.1416<br>범위: 0.3750~0.7500 | 0.5333 ± 0.1203<br>범위: 0.3750~0.6333 |
| D_thumb_timing_reversal_3_no_aug | 0.5100 ± 0.2471<br>범위: 0.1000~0.7500 | 0.4850 ± 0.2218<br>범위: 0.1000~0.6333 | 0.5383 ± 0.1467<br>범위: 0.3000~0.6667 | 0.4450 ± 0.1252<br>범위: 0.3000~0.6250 | 0.5500 ± 0.1091<br>범위: 0.4000~0.6333 | 0.5000 ± 0.1132<br>범위: 0.3750~0.6250 | 0.5600 ± 0.1624<br>범위: 0.3750~0.7333 | 0.5000 ± 0.1132<br>범위: 0.3750~0.6250 | 0.5100 ± 0.1964<br>범위: 0.2500~0.7333 |

## macro_f1

| 특징 묶음 | lda | linear_svm | rbf_svm | knn_3 | knn_5 | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|---|---|
| A_thumb_initial_duration_1_no_aug | 0.5600 ± 0.2087<br>범위: 0.3333~0.7333 | 0.5600 ± 0.2087<br>범위: 0.3333~0.7333 | 0.5067 ± 0.1862<br>범위: 0.3333~0.7333 | 0.4076 ± 0.2078<br>범위: 0.2000~0.7333 | 0.3688 ± 0.0970<br>범위: 0.2727~0.4667 | 0.6061 ± 0.1675<br>범위: 0.3333~0.7333 | 0.6061 ± 0.1675<br>범위: 0.3333~0.7333 | 0.6061 ± 0.1675<br>범위: 0.3333~0.7333 | 0.6061 ± 0.1675<br>범위: 0.3333~0.7333 |
| B_thumb_max_reversal_1_no_aug | 0.3641 ± 0.0281<br>범위: 0.3333~0.3846 | 0.3641 ± 0.0281<br>범위: 0.3333~0.3846 | 0.3417 ± 0.0463<br>범위: 0.2727~0.3846 | 0.4336 ± 0.1151<br>범위: 0.2727~0.5636 | 0.4844 ± 0.1321<br>범위: 0.2727~0.6190 | 0.4114 ± 0.1357<br>범위: 0.2727~0.6190 | 0.3212 ± 0.0981<br>범위: 0.2000~0.4667 | 0.4114 ± 0.1357<br>범위: 0.2727~0.6190 | 0.3212 ± 0.0981<br>범위: 0.2000~0.4667 |
| C_thumb_completion_delay_1_no_aug | 0.3602 ± 0.0258<br>범위: 0.3333~0.3846 | 0.3602 ± 0.0258<br>범위: 0.3333~0.3846 | 0.4369 ± 0.0747<br>범위: 0.3333~0.5000 | 0.3921 ± 0.2249<br>범위: 0.1111~0.6190 | 0.3856 ± 0.1911<br>범위: 0.2000~0.6190 | 0.4914 ± 0.1866<br>범위: 0.2727~0.7333 | 0.4870 ± 0.1275<br>범위: 0.3651~0.6190 | 0.4914 ± 0.1866<br>범위: 0.2727~0.7333 | 0.4870 ± 0.1275<br>범위: 0.3651~0.6190 |
| D_thumb_timing_reversal_3_no_aug | 0.4721 ± 0.2489<br>범위: 0.1111~0.7333 | 0.4492 ± 0.2228<br>범위: 0.1111~0.6190 | 0.4606 ± 0.1617<br>범위: 0.2727~0.6667 | 0.4066 ± 0.1114<br>범위: 0.2727~0.5636 | 0.5203 ± 0.1217<br>범위: 0.3333~0.6190 | 0.4003 ± 0.1152<br>범위: 0.2727~0.5636 | 0.5324 ± 0.1782<br>범위: 0.3333~0.7333 | 0.4003 ± 0.1152<br>범위: 0.2727~0.5636 | 0.4900 ± 0.2080<br>범위: 0.2500~0.7333 |

## failure_recall

| 특징 묶음 | lda | linear_svm | rbf_svm | knn_3 | knn_5 | decision_tree_depth2_leaf2 | decision_tree_depth2_leaf4 | decision_tree_depth3_leaf2 | decision_tree_depth3_leaf4 |
|---|---|---|---|---|---|---|---|---|---|
| A_thumb_initial_duration_1_no_aug | 0.3000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.3000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.2500 ± 0.2764<br>범위: 0.0000~0.6667 | 0.6833 ± 0.4099<br>범위: 0.0000~1.0000 | 0.5333 ± 0.4023<br>범위: 0.0000~1.0000 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 |
| B_thumb_max_reversal_1_no_aug | 0.0000 ± 0.0000<br>범위: 0.0000~0.0000 | 0.0000 ± 0.0000<br>범위: 0.0000~0.0000 | 0.0000 ± 0.0000<br>범위: 0.0000~0.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.6333 ± 0.4150<br>범위: 0.0000~1.0000 | 0.5333 ± 0.5055<br>범위: 0.0000~1.0000 | 0.6333 ± 0.4150<br>범위: 0.0000~1.0000 | 0.5333 ± 0.5055<br>범위: 0.0000~1.0000 |
| C_thumb_completion_delay_1_no_aug | 0.0667 ± 0.1491<br>범위: 0.0000~0.3333 | 0.0667 ± 0.1491<br>범위: 0.0000~0.3333 | 0.4333 ± 0.4346<br>범위: 0.0000~1.0000 | 0.2833 ± 0.1826<br>범위: 0.0000~0.5000 | 0.4667 ± 0.3613<br>범위: 0.0000~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 | 0.8333 ± 0.2357<br>범위: 0.5000~1.0000 | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 |
| D_thumb_timing_reversal_3_no_aug | 0.3000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.3000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.3167 ± 0.4099<br>범위: 0.0000~1.0000 | 0.4000 ± 0.3084<br>범위: 0.0000~0.7500 | 0.4000 ± 0.3084<br>범위: 0.0000~0.7500 | 0.5500 ± 0.4472<br>범위: 0.0000~1.0000 | 0.3500 ± 0.2528<br>범위: 0.0000~0.6667 | 0.5500 ± 0.4472<br>범위: 0.0000~1.0000 | 0.3000 ± 0.2401<br>범위: 0.0000~0.6667 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_thumb_initial_duration_1_no_aug | `thumb_initial_opening_duration_s` |
| B_thumb_max_reversal_1_no_aug | `thumb_opening_max_reversal` |
| C_thumb_completion_delay_1_no_aug | `thumb_completion_delay_s` |
| D_thumb_timing_reversal_3_no_aug | `thumb_initial_opening_duration_s`, `thumb_opening_max_reversal`, `thumb_completion_delay_s` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `thumb_initial_opening_duration_s` | 공통 개방 시작~완료 안에서 엄지 굽힘(hand_thumb_p)이 처음 시작 기준(0.1)을 초과한 샘플부터 처음 완료 기준(0.9) 이상인 샘플까지 시간. 유지 조건 없이 첫 도달, 보간 없음, 같은 샘플이면 0초. |
| `thumb_opening_max_reversal` | 공통 개방 시작~완료의 엄지 굽힘 진행도에서 max(이전까지 최고 진행도−현재 진행도). 누적 감소량 합이 아닌 최대 되돌림, 무차원, 진행도 클리핑 없음. |
| `thumb_completion_delay_s` | 공통 개방 시작 이후 엄지 굽힘의 최초 완료 유지 구간 시작 시각 − 다른 검출 손가락 최초 완료 유지 구간 시작 시각의 산술 평균. 기준 0.9, 유지 0.1초, 양수는 엄지가 늦음. 이후 되닫혀도 최초 유지 완료를 사용, 단위 초. |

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

### knn_3

모델: `knn` / 구현: `KNeighborsClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "n_neighbors": 3,
    "weights": "uniform"
  },
  "resolved_parameters": {
    "algorithm": "auto",
    "leaf_size": 30,
    "metric": "minkowski",
    "metric_params": null,
    "n_jobs": null,
    "n_neighbors": 3,
    "p": 2,
    "weights": "uniform"
  }
}
```

### knn_5

모델: `knn` / 구현: `KNeighborsClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "n_neighbors": 5,
    "weights": "uniform"
  },
  "resolved_parameters": {
    "algorithm": "auto",
    "leaf_size": 30,
    "metric": "minkowski",
    "metric_params": null,
    "n_jobs": null,
    "n_neighbors": 5,
    "p": 2,
    "weights": "uniform"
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

### A_thumb_initial_duration_1_no_aug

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

### B_thumb_max_reversal_1_no_aug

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

### C_thumb_completion_delay_1_no_aug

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

### D_thumb_timing_reversal_3_no_aug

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
- 시작 시각: 2026-11-27T00:50:37+09:00
- 종료 시각: 2026-11-27T00:50:57+09:00
- 전체 소요 시간: 20.21초 (0.34분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

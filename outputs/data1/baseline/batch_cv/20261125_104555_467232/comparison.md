# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5750 ± 0.2878<br>범위: 0.2500~1.0000 | 0.5500 ± 0.0685<br>범위: 0.5000~0.6250 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6000 ± 0.1369<br>범위: 0.5000~0.7500 | 0.4750 ± 0.0559<br>범위: 0.3750~0.5000 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 |
| B_wrist | 0.6250 ± 0.0000<br>범위: 0.6250~0.6250 | 0.6250 ± 0.0000<br>범위: 0.6250~0.6250 | 0.6250 ± 0.1531<br>범위: 0.3750~0.7500 | 0.5750 ± 0.1118<br>범위: 0.3750~0.6250 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.6000 ± 0.0559<br>범위: 0.5000~0.6250 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1118<br>범위: 0.6250~0.8750 |
| C_wrist_arm | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.5500 ± 0.2592<br>범위: 0.1250~0.7500 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.6250 ± 0.1976<br>범위: 0.3750~0.8750 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 |
| D_time_wrist_arm | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1768<br>범위: 0.5000~0.8750 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6750 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.5750 ± 0.1896<br>범위: 0.3750~0.8750 | 0.5750 ± 0.1896<br>범위: 0.3750~0.8750 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.6650 ± 0.1458<br>범위: 0.5000~0.8333 | 0.6650 ± 0.1458<br>범위: 0.5000~0.8333 | 0.5667 ± 0.2819<br>범위: 0.2667~1.0000 | 0.5383 ± 0.0611<br>범위: 0.4667~0.6250 | 0.6517 ± 0.1329<br>범위: 0.5000~0.8333 | 0.5867 ± 0.1346<br>범위: 0.4667~0.7333 | 0.4600 ± 0.0925<br>범위: 0.3000~0.5333 | 0.6167 ± 0.0956<br>범위: 0.4667~0.7333 |
| B_wrist | 0.6300 ± 0.0474<br>범위: 0.5667~0.7000 | 0.6300 ± 0.0474<br>범위: 0.5667~0.7000 | 0.5867 ± 0.1516<br>범위: 0.4333~0.7500 | 0.5767 ± 0.1175<br>범위: 0.3667~0.6333 | 0.6900 ± 0.1319<br>범위: 0.5667~0.9000 | 0.5917 ± 0.0583<br>범위: 0.5000~0.6333 | 0.6433 ± 0.0967<br>범위: 0.5333~0.8000 | 0.6700 ± 0.1313<br>범위: 0.5667~0.9000 |
| C_wrist_arm | 0.6450 ± 0.1218<br>범위: 0.5000~0.8000 | 0.6450 ± 0.1679<br>범위: 0.4667~0.8333 | 0.5450 ± 0.2643<br>범위: 0.1250~0.8000 | 0.6900 ± 0.1186<br>범위: 0.6250~0.9000 | 0.7100 ± 0.1469<br>범위: 0.5667~0.9000 | 0.6200 ± 0.1774<br>범위: 0.3750~0.8333 | 0.6000 ± 0.1247<br>범위: 0.5000~0.8000 | 0.6450 ± 0.1523<br>범위: 0.5000~0.9000 |
| D_time_wrist_arm | 0.6783 ± 0.1666<br>범위: 0.5000~0.9000 | 0.6333 ± 0.2014<br>범위: 0.4667~0.9000 | 0.6183 ± 0.1119<br>범위: 0.5000~0.8000 | 0.6700 ± 0.0944<br>범위: 0.5667~0.8000 | 0.7100 ± 0.1469<br>범위: 0.5667~0.9000 | 0.5667 ± 0.1749<br>범위: 0.3750~0.8333 | 0.5750 ± 0.2040<br>범위: 0.3750~0.9000 | 0.6900 ± 0.1319<br>범위: 0.5667~0.9000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.6397 ± 0.1580<br>범위: 0.4667~0.8545 | 0.6397 ± 0.1580<br>범위: 0.4667~0.8545 | 0.5300 ± 0.3032<br>범위: 0.2500~1.0000 | 0.5299 ± 0.0610<br>범위: 0.4667~0.6190 | 0.6364 ± 0.1552<br>범위: 0.4667~0.8545 | 0.5733 ± 0.1461<br>범위: 0.4667~0.7333 | 0.4345 ± 0.0916<br>범위: 0.2727~0.5000 | 0.6003 ± 0.0970<br>범위: 0.4667~0.7333 |
| B_wrist | 0.5858 ± 0.0303<br>범위: 0.5636~0.6190 | 0.5858 ± 0.0303<br>범위: 0.5636~0.6190 | 0.5202 ± 0.1947<br>범위: 0.3651~0.7333 | 0.5461 ± 0.1049<br>범위: 0.3651~0.6190 | 0.6595 ± 0.1402<br>범위: 0.5636~0.8730 | 0.5664 ± 0.0623<br>범위: 0.4667~0.6190 | 0.5993 ± 0.0942<br>범위: 0.5000~0.7500 | 0.6366 ± 0.1343<br>범위: 0.5636~0.8730 |
| C_wrist_arm | 0.6155 ± 0.1220<br>범위: 0.4667~0.7500 | 0.6203 ± 0.1747<br>범위: 0.4667~0.8545 | 0.4983 ± 0.2739<br>범위: 0.1111~0.7500 | 0.6572 ± 0.1281<br>범위: 0.5636~0.8730 | 0.6837 ± 0.1645<br>범위: 0.5636~0.8730 | 0.6033 ± 0.1930<br>범위: 0.3651~0.8545 | 0.5732 ± 0.1185<br>범위: 0.4667~0.7500 | 0.6172 ± 0.1532<br>범위: 0.4667~0.8730 |
| D_time_wrist_arm | 0.6434 ± 0.1644<br>범위: 0.4667~0.8730 | 0.6046 ± 0.1938<br>범위: 0.4667~0.8730 | 0.5621 ± 0.1157<br>범위: 0.4667~0.7500 | 0.6348 ± 0.0977<br>범위: 0.5636~0.7500 | 0.6837 ± 0.1645<br>범위: 0.5636~0.8730 | 0.5500 ± 0.1848<br>범위: 0.3651~0.8545 | 0.5581 ± 0.1980<br>범위: 0.3651~0.8730 | 0.6595 ± 0.1402<br>범위: 0.5636~0.8730 |

## failure_recall

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3354<br>범위: 0.3333~1.0000 | 0.4667 ± 0.1394<br>범위: 0.3333~0.6667 | 0.4333 ± 0.2157<br>범위: 0.2500~0.6667 | 0.4333 ± 0.2157<br>범위: 0.2500~0.6667 | 0.3000 ± 0.2401<br>범위: 0.0000~0.6667 | 0.4833 ± 0.1900<br>범위: 0.2500~0.6667 |
| B_wrist | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.3333 ± 0.3118<br>범위: 0.0000~0.6667 | 0.4333 ± 0.2157<br>범위: 0.2500~0.6667 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.4333 ± 0.2157<br>범위: 0.2500~0.6667 | 0.5667 ± 0.3195<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 |
| C_wrist_arm | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.6500 ± 0.3555<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5500 ± 0.1826<br>범위: 0.2500~0.6667 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 |
| D_time_wrist_arm | 0.5667 ± 0.3970<br>범위: 0.2500~1.0000 | 0.5667 ± 0.3970<br>범위: 0.2500~1.0000 | 0.5667 ± 0.3970<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.4833 ± 0.1900<br>범위: 0.2500~0.6667 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_arm | `post_opening_arm_speed` |
| B_wrist | `post_opening_wrist_speed` |
| C_wrist_arm | `post_opening_wrist_speed`, `post_opening_arm_speed` |
| D_time_wrist_arm | `opening_duration_s`, `post_opening_wrist_speed`, `post_opening_arm_speed` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `post_opening_arm_speed` | 개방 완료 후 0.5초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_wrist_speed` | 개방 완료 후 0.5초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `opening_duration_s` | 개방 완료 시각 − 시작 시각. 단위: 초. |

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
| `pre_opening_window_seconds` | `0.5` |
| `post_opening_window_seconds` | `0.5` |
| `post_velocity_group` | `"wrist_and_arm"` |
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
  "requested_parameters": {},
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

### nu_svm_linear

모델: `nu_svm` / 구현: `NuSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "kernel": "linear"
  },
  "resolved_parameters": {
    "break_ties": false,
    "cache_size": 200,
    "class_weight": null,
    "coef0": 0.0,
    "decision_function_shape": "ovr",
    "degree": 3,
    "gamma": "scale",
    "kernel": "linear",
    "max_iter": -1,
    "nu": 0.5,
    "probability": "deprecated",
    "random_state": 42,
    "shrinking": true,
    "tol": 0.001,
    "verbose": false
  }
}
```

### nu_svm_rbf

모델: `nu_svm` / 구현: `NuSVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "kernel": "rbf"
  },
  "resolved_parameters": {
    "break_ties": false,
    "cache_size": 200,
    "class_weight": null,
    "coef0": 0.0,
    "decision_function_shape": "ovr",
    "degree": 3,
    "gamma": "scale",
    "kernel": "rbf",
    "max_iter": -1,
    "nu": 0.5,
    "probability": "deprecated",
    "random_state": 42,
    "shrinking": true,
    "tol": 0.001,
    "verbose": false
  }
}
```

### rbf_svm

모델: `rbf_svm` / 구현: `SVC` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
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

### decision_tree

모델: `decision_tree` / 구현: `DecisionTreeClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "ccp_alpha": 0.01,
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
  }
}
```

### knn_3

모델: `knn` / 구현: `KNeighborsClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {
    "n_neighbors": 3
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
    "n_neighbors": 5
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

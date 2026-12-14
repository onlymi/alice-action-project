# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.6250 ± 0.1250<br>범위: 0.5000~0.7500 | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.4750 ± 0.1046<br>범위: 0.3750~0.6250 | 0.5750 ± 0.1425<br>범위: 0.3750~0.7500 | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.5500 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5000 ± 0.0884<br>범위: 0.3750~0.6250 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 |
| B_wrist | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.4250 ± 0.1118<br>범위: 0.2500~0.5000 | 0.4500 ± 0.0685<br>범위: 0.3750~0.5000 | 0.6750 ± 0.1118<br>범위: 0.6250~0.8750 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.5750 ± 0.1118<br>범위: 0.3750~0.6250 | 0.6000 ± 0.0559<br>범위: 0.5000~0.6250 |
| C_wrist_arm | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.7500 ± 0.0000<br>범위: 0.7500~0.7500 | 0.5750 ± 0.1118<br>범위: 0.3750~0.6250 | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5250 ± 0.2404<br>범위: 0.2500~0.8750 | 0.5750 ± 0.2092<br>범위: 0.3750~0.8750 | 0.6750 ± 0.1118<br>범위: 0.6250~0.8750 |
| D_jointArm | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.4250 ± 0.2437<br>범위: 0.1250~0.7500 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 |
| E_preJointArm_postWrist_postArm | 0.7750 ± 0.1630<br>범위: 0.5000~0.8750 | 0.7750 ± 0.1630<br>범위: 0.5000~0.8750 | 0.5250 ± 0.1854<br>범위: 0.2500~0.7500 | 0.6500 ± 0.1369<br>범위: 0.5000~0.8750 | 0.7500 ± 0.1531<br>범위: 0.5000~0.8750 | 0.6000 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.7500 ± 0.1531<br>범위: 0.5000~0.8750 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.5933 ± 0.0863<br>범위: 0.5000~0.6667 | 0.6183 ± 0.0688<br>범위: 0.5000~0.6667 | 0.5133 ± 0.0298<br>범위: 0.5000~0.5667 | 0.5583 ± 0.1333<br>범위: 0.3750~0.7500 | 0.6050 ± 0.1033<br>범위: 0.5000~0.7333 | 0.5200 ± 0.0869<br>범위: 0.4000~0.6333 | 0.4883 ± 0.0992<br>범위: 0.3750~0.6000 | 0.5133 ± 0.0767<br>범위: 0.4000~0.6000 |
| B_wrist | 0.6500 ± 0.1247<br>범위: 0.5000~0.8000 | 0.6500 ± 0.1247<br>범위: 0.5000~0.8000 | 0.4150 ± 0.1496<br>범위: 0.2000~0.6000 | 0.4483 ± 0.0746<br>범위: 0.3667~0.5333 | 0.6700 ± 0.1313<br>범위: 0.5667~0.9000 | 0.6383 ± 0.1740<br>범위: 0.4667~0.9000 | 0.5800 ± 0.1240<br>범위: 0.3750~0.7000 | 0.6100 ± 0.0638<br>범위: 0.5333~0.7000 |
| C_wrist_arm | 0.6700 ± 0.1057<br>범위: 0.5000~0.7500 | 0.6700 ± 0.1057<br>범위: 0.5000~0.7500 | 0.7400 ± 0.0480<br>범위: 0.6667~0.8000 | 0.5633 ± 0.1131<br>범위: 0.3667~0.6333 | 0.6900 ± 0.1588<br>범위: 0.5000~0.9000 | 0.5383 ± 0.2607<br>범위: 0.2500~0.9000 | 0.5667 ± 0.2187<br>범위: 0.3667~0.9000 | 0.6567 ± 0.1391<br>범위: 0.5667~0.9000 |
| D_jointArm | 0.7183 ± 0.1603<br>범위: 0.5000~0.9000 | 0.7183 ± 0.1603<br>범위: 0.5000~0.9000 | 0.4467 ± 0.2456<br>범위: 0.1667~0.8000 | 0.5533 ± 0.0558<br>범위: 0.5000~0.6333 | 0.7183 ± 0.1603<br>범위: 0.5000~0.9000 | 0.7100 ± 0.1714<br>범위: 0.5000~0.9000 | 0.6900 ± 0.1588<br>범위: 0.5000~0.9000 | 0.7183 ± 0.1603<br>범위: 0.5000~0.9000 |
| E_preJointArm_postWrist_postArm | 0.7633 ± 0.1565<br>범위: 0.5000~0.9000 | 0.7633 ± 0.1565<br>범위: 0.5000~0.9000 | 0.4867 ± 0.1742<br>범위: 0.2000~0.6667 | 0.6450 ± 0.1285<br>범위: 0.5000~0.8333 | 0.7300 ± 0.1556<br>범위: 0.5000~0.9000 | 0.6133 ± 0.1850<br>범위: 0.4667~0.9000 | 0.6300 ± 0.1313<br>범위: 0.4667~0.8333 | 0.7567 ± 0.1535<br>범위: 0.5000~0.9000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.5571 ± 0.1425<br>범위: 0.3333~0.6667 | 0.5810 ± 0.1405<br>범위: 0.3333~0.6667 | 0.3552 ± 0.1204<br>범위: 0.2727~0.5636 | 0.5451 ± 0.1328<br>범위: 0.3651~0.7333 | 0.5474 ± 0.1777<br>범위: 0.3333~0.7333 | 0.4632 ± 0.1305<br>범위: 0.3333~0.6190 | 0.4206 ± 0.1164<br>범위: 0.2727~0.5636 | 0.4327 ± 0.0990<br>범위: 0.3333~0.5636 |
| B_wrist | 0.6265 ± 0.1186<br>범위: 0.4667~0.7500 | 0.6265 ± 0.1186<br>범위: 0.4667~0.7500 | 0.3479 ± 0.1183<br>범위: 0.2000~0.4667 | 0.4327 ± 0.0632<br>범위: 0.3651~0.5000 | 0.6366 ± 0.1343<br>범위: 0.5636~0.8730 | 0.5978 ± 0.1671<br>범위: 0.4667~0.8730 | 0.5461 ± 0.1049<br>범위: 0.3651~0.6190 | 0.5731 ± 0.0494<br>범위: 0.5000~0.6190 |
| C_wrist_arm | 0.6571 ± 0.1174<br>범위: 0.4667~0.7333 | 0.6571 ± 0.1174<br>범위: 0.4667~0.7333 | 0.7233 ± 0.0325<br>범위: 0.6667~0.7500 | 0.5461 ± 0.1049<br>범위: 0.3651~0.6190 | 0.6740 ± 0.1595<br>범위: 0.4667~0.8730 | 0.5148 ± 0.2419<br>범위: 0.2500~0.8730 | 0.5461 ± 0.2080<br>범위: 0.3651~0.8730 | 0.6366 ± 0.1343<br>범위: 0.5636~0.8730 |
| D_jointArm | 0.7160 ± 0.1583<br>범위: 0.5000~0.8730 | 0.7160 ± 0.1583<br>범위: 0.5000~0.8730 | 0.4089 ± 0.2434<br>범위: 0.1111~0.7500 | 0.5426 ± 0.0598<br>범위: 0.4667~0.6190 | 0.7160 ± 0.1583<br>범위: 0.5000~0.8730 | 0.7049 ± 0.1684<br>범위: 0.5000~0.8730 | 0.6807 ± 0.1491<br>범위: 0.5000~0.8730 | 0.7160 ± 0.1583<br>범위: 0.5000~0.8730 |
| E_preJointArm_postWrist_postArm | 0.7631 ± 0.1573<br>범위: 0.5000~0.8730 | 0.7631 ± 0.1573<br>범위: 0.5000~0.8730 | 0.4727 ± 0.1734<br>범위: 0.2000~0.6667 | 0.6246 ± 0.1428<br>범위: 0.4667~0.8545 | 0.7188 ± 0.1649<br>범위: 0.4667~0.8730 | 0.5851 ± 0.1727<br>범위: 0.4667~0.8730 | 0.5941 ± 0.1596<br>범위: 0.4667~0.8545 | 0.7355 ± 0.1625<br>범위: 0.4667~0.8730 |

## failure_recall

| 특징 묶음 | lda | linear_svm | nu_svm_linear | nu_svm_rbf | rbf_svm | decision_tree | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|
| A_arm | 0.3667 ± 0.2472<br>범위: 0.0000~0.6667 | 0.3667 ± 0.2472<br>범위: 0.0000~0.6667 | 0.6667 ± 0.4714<br>범위: 0.0000~1.0000 | 0.4167 ± 0.1667<br>범위: 0.2500~0.6667 | 0.3000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.3500 ± 0.3555<br>범위: 0.0000~0.7500 | 0.4167 ± 0.4488<br>범위: 0.0000~1.0000 | 0.4167 ± 0.4488<br>범위: 0.0000~1.0000 |
| B_wrist | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.5000 ± 0.4677<br>범위: 0.0000~1.0000 | 0.3667 ± 0.1728<br>범위: 0.2500~0.6667 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.6667 ± 0.3584<br>범위: 0.2500~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.6000 ± 0.3084<br>범위: 0.2500~1.0000 |
| C_wrist_arm | 0.5500 ± 0.1826<br>범위: 0.2500~0.6667 | 0.5500 ± 0.1826<br>범위: 0.2500~0.6667 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.4667 ± 0.2252<br>범위: 0.2500~0.7500 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.5667 ± 0.3970<br>범위: 0.2500~1.0000 | 0.4833 ± 0.3028<br>범위: 0.2500~1.0000 | 0.4833 ± 0.3028<br>범위: 0.2500~1.0000 |
| D_jointArm | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 | 0.4333 ± 0.3195<br>범위: 0.2500~1.0000 | 0.4167 ± 0.1667<br>범위: 0.2500~0.6667 | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 |
| E_preJointArm_postWrist_postArm | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 | 0.6667 ± 0.2041<br>범위: 0.5000~1.0000 | 0.2333 ± 0.1369<br>범위: 0.0000~0.3333 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_arm | `post_opening_arm_speed` |
| B_wrist | `post_opening_wrist_speed` |
| C_wrist_arm | `post_opening_wrist_speed`, `post_opening_arm_speed` |
| D_jointArm | `pre_opening_joint_speed` |
| E_preJointArm_postWrist_postArm | `pre_opening_joint_speed`, `post_opening_wrist_speed`, `post_opening_arm_speed` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_joint_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |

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

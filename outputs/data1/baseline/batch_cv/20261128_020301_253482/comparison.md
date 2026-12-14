# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper |
|---|---|---|---|---|---|---|
| A_speed_tracking_error_and_acceleration_9 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.7750 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5000 ± 0.0884<br>범위: 0.3750~0.6250 |
| B_speed_and_tracking_error_5 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1677<br>범위: 0.5000~0.8750 | 0.5500 ± 0.1425<br>범위: 0.3750~0.7500 |

## balanced_accuracy

| 특징 묶음 | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper |
|---|---|---|---|---|---|---|
| A_speed_tracking_error_and_acceleration_9 | 0.6867 ± 0.0828<br>범위: 0.5667~0.7500 | 0.7017 ± 0.1638<br>범위: 0.5000~0.8750 | 0.7650 ± 0.1331<br>범위: 0.5667~0.9000 | 0.7150 ± 0.2104<br>범위: 0.4000~0.9000 | 0.6817 ± 0.1491<br>범위: 0.5000~0.8750 | 0.4617 ± 0.0772<br>범위: 0.3750~0.5667 |
| B_speed_and_tracking_error_5 | 0.6867 ± 0.0828<br>범위: 0.5667~0.7500 | 0.7200 ± 0.1256<br>범위: 0.5667~0.8750 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.7433 ± 0.1232<br>범위: 0.6250~0.9000 | 0.6700 ± 0.1827<br>범위: 0.4667~0.9000 | 0.5417 ± 0.1158<br>범위: 0.3750~0.6667 |

## macro_f1

| 특징 묶음 | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper |
|---|---|---|---|---|---|---|
| A_speed_tracking_error_and_acceleration_9 | 0.6765 ± 0.0802<br>범위: 0.5636~0.7333 | 0.7049 ± 0.1684<br>범위: 0.5000~0.8730 | 0.7586 ± 0.1274<br>범위: 0.5636~0.8730 | 0.6897 ± 0.2252<br>범위: 0.3333~0.8730 | 0.6807 ± 0.1491<br>범위: 0.5000~0.8730 | 0.4206 ± 0.1164<br>범위: 0.2727~0.5636 |
| B_speed_and_tracking_error_5 | 0.6765 ± 0.0802<br>범위: 0.5636~0.7333 | 0.7078 ± 0.1208<br>범위: 0.5636~0.8730 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.7398 ± 0.1226<br>범위: 0.6190~0.8730 | 0.6579 ± 0.1827<br>범위: 0.4667~0.8730 | 0.5117 ± 0.1524<br>범위: 0.2727~0.6667 |

## failure_recall

| 특징 묶음 | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper |
|---|---|---|---|---|---|---|
| A_speed_tracking_error_and_acceleration_9 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.5833 ± 0.1667<br>범위: 0.3333~0.7500 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.7000 ± 0.4108<br>범위: 0.0000~1.0000 | 0.5833 ± 0.1667<br>범위: 0.3333~0.7500 | 0.1833 ± 0.1708<br>범위: 0.0000~0.3333 |
| B_speed_and_tracking_error_5 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.1826<br>범위: 0.5000~1.0000 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.4333 ± 0.2789<br>범위: 0.0000~0.6667 |

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_speed_tracking_error_and_acceleration_9 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `pre_opening_mean_finger_speed__hand_thumb_p`, `pre_opening_mean_abs_acceleration__arm`, `pre_opening_mean_abs_acceleration__finger`, `pre_opening_mean_abs_acceleration__hand_thumb_p`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed` |
| B_speed_and_tracking_error_5 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `pre_opening_arm_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_thumb_p` | 개방 시작 직전 2.0초, hand_thumb_p 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_abs_acceleration__arm` | 개방 시작 직전 2.0초에 완전히 포함된 기록 간격의 중점 속도를 차분. arm: 관절별 시간 가중 평균 절댓값 각가속도의 관절 간 평균. 단위: rad/s². |
| `pre_opening_mean_abs_acceleration__finger` | 개방 시작 직전 2.0초에 완전히 포함된 기록 간격의 중점 속도를 차분. finger: 관절별 시간 가중 평균 절댓값 각가속도의 관절 간 평균. 단위: rad/s². |
| `pre_opening_mean_abs_acceleration__hand_thumb_p` | 개방 시작 직전 2.0초에 완전히 포함된 기록 간격의 중점 속도를 차분. hand_thumb_p: 관절별 시간 가중 평균 절댓값 각가속도의 관절 간 평균. 단위: rad/s². |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |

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

### logistic_regression

모델: `logistic_regression` / 구현: `LogisticRegression` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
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
  }
}
```

### random_forest

모델: `random_forest` / 구현: `RandomForestClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "bootstrap": true,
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
  }
}
```

### extra_trees

모델: `extra_trees` / 구현: `ExtraTreesClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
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
  }
}
```

### gaussian_nb

모델: `gaussian_nb` / 구현: `GaussianNB` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "priors": null,
    "var_smoothing": 1e-09
  }
}
```

### gradient_boosting

모델: `gradient_boosting` / 구현: `GradientBoostingClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "ccp_alpha": 0.0,
    "criterion": "deprecated",
    "init": null,
    "learning_rate": 0.1,
    "loss": "log_loss",
    "max_depth": 3,
    "max_features": null,
    "max_leaf_nodes": null,
    "min_impurity_decrease": 0.0,
    "min_samples_leaf": 1,
    "min_samples_split": 2,
    "min_weight_fraction_leaf": 0.0,
    "n_estimators": 100,
    "n_iter_no_change": null,
    "random_state": 42,
    "subsample": 1.0,
    "tol": 0.0001,
    "validation_fraction": 0.1,
    "verbose": 0,
    "warm_start": false
  }
}
```

### ripper

모델: `ripper` / 구현: `RipperClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "alpha": 1.0,
    "dl_allowance": 64,
    "k": 2,
    "max_rule_conds": null,
    "max_rules": null,
    "max_total_conds": null,
    "min_rule_samples": null,
    "min_ruleset_samples": null,
    "n_discretize_bins": 10,
    "pos_class": 0,
    "prune_size": 0.33,
    "random_state": 42,
    "verbosity": 0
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

### A_speed_tracking_error_and_acceleration_9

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

### B_speed_and_tracking_error_5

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
- 시작 시각: 2026-11-28T02:03:01+09:00
- 종료 시각: 2026-11-28T02:03:32+09:00
- 전체 소요 시간: 30.82초 (0.51분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

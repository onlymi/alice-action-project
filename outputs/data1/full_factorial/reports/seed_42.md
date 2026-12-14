# Data1 전체 조합 실험 Seed 42

## 실험 설정과 분할

- Dataset Data1 변환본, Split Seed 42, label Failure=0, Success=1.
- Development 40개 (Failure 17, Success 23), Test 8개 (Failure 4, Success 4), Stratified 5-Fold CV.
- 분할 파일 `data/splits_data1_sim/` 아래 저장. Seed 42는 기존 `data/splits_data1_sim/` manifest를 사용했습니다.
- 분할 원본 파일 목록 48개와 SHA-256은 해당 `metadata.json`에 저장했습니다.
- CV와 Test에는 동일 Seed·조건의 특징 목록, 모델 설정, 증강 설정을 사용했습니다. CV Valid와 Test는 원본 데이터만 사용했습니다.
- 정규화는 StandardScaler를 각 Fold Train 또는 Development에만 적합했습니다.
- Seed별 Test 집합은 서로 2개씩 겹칩니다. Seed 간 요약 통계는 기술통계입니다.
- 기존 특징과 하이퍼파라미터 선택 과정의 평가 편향 가능성을 감안해야 합니다. Nested CV와 하이퍼파라미터 탐색은 수행하지 않았습니다.

### 특징 입력

| 그룹 | 순서대로 입력한 특징 |
|---|---|
| group1 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed` |
| group2 | `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean` |
| group3 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean` |

### 실제 모델 설정

| 모델 | 분류기 설정 | 학습 전처리 | 실제 적용 확인 |
|---|---|---|---|
| logistic_regression_l2 | C=1.0, solver=lbfgs, l1_ratio=0.0, max_iter=5000, class_weight=None, random_state=42 | StandardScaler | scikit-learn 1.9.1 |
| rbf_svm | C=1.0, gamma=scale, kernel=rbf, random_state=42 | StandardScaler | scikit-learn 1.9.1 |

Logistic Regression 설정의 저장된 estimator metadata에서 `penalty=deprecated`로 나타납니다. 실제 학습은 요청한 `l1_ratio=0.0`과 `solver=lbfgs` 조합으로 수행했습니다.

### 증강 설정

| 조건 | 실제 설정 |
|---|---|
| none | 비활성, copies_per_original=0, seed=42, save_timeseries=true |
| jittering | amplitude_rad=0.005, include_fingers=false, seed=42, save_timeseries=true, 복제 수 1/3/5 |
| smooth | amplitude_rad=0.05, knot_spacing_seconds=0.5, include_fingers=false, seed=42, save_timeseries=true, 복제 수 1/3/5 |
| local_time_warp | 기존 local_time_warp 알고리즘, warp_segments_range=[1, 1], warp_rows_range=[1, 3], max_gap_seconds=None, 공동 시간축 및 양손 Action/State 관절 변형, 손가락 포함, seed=42, 복제 수 1/3/5 |

Jittering과 Smooth의 고정 진폭이 서로 달라 방식 자체의 우열을 비교하지 않습니다. Local Time Warp에는 진폭 탐색을 적용하지 않았습니다.

## 조건별 집계

아래 표는 60개 고유 설정입니다. CV 값은 5개 Fold 점수의 평균 ± 표본 표준편차이며, OOF와 Test는 별도 결과입니다.

| 특징 그룹 | 모델 | 증강/복제 수 | CV accuracy 평균±표준편차 | CV balanced accuracy | CV macro-F1 | CV Failure recall | OOF accuracy | OOF Failure recall | Test accuracy | Test Failure recall | CV/Test 완료 |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| group1 | logistic_regression_l2 | none/0 | 0.7000 ± 0.0685 | 0.6867 ± 0.0828 | 0.6765 ± 0.0802 | 0.5333 ± 0.1394 | 0.7000 | 0.5294 | 0.3750 | 0.0000 | 완료 |
| group1 | logistic_regression_l2 | jittering/1 | 0.7000 ± 0.1118 | 0.7183 ± 0.1109 | 0.6816 ± 0.1235 | 0.7167 ± 0.2981 | 0.7000 | 0.7059 | 0.3750 | 0.2500 | 완료 |
| group1 | logistic_regression_l2 | jittering/3 | 0.6250 ± 0.0884 | 0.6517 ± 0.0936 | 0.6114 ± 0.0949 | 0.8333 ± 0.1559 | 0.6250 | 0.8235 | 0.3750 | 0.2500 | 완료 |
| group1 | logistic_regression_l2 | jittering/5 | 0.6000 ± 0.1046 | 0.6317 ± 0.0914 | 0.5810 ± 0.1143 | 0.8333 ± 0.1559 | 0.6000 | 0.8235 | 0.5000 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/1 | 0.7000 ± 0.1118 | 0.7083 ± 0.1280 | 0.6849 ± 0.1255 | 0.7667 ± 0.2726 | 0.7000 | 0.7647 | 0.6250 | 0.2500 | 완료 |
| group1 | logistic_regression_l2 | smooth/3 | 0.6750 ± 0.0685 | 0.6967 ± 0.0747 | 0.6681 ± 0.0674 | 0.8333 ± 0.1559 | 0.6750 | 0.8235 | 0.3750 | 0.2500 | 완료 |
| group1 | logistic_regression_l2 | smooth/5 | 0.6750 ± 0.0685 | 0.6967 ± 0.0747 | 0.6681 ± 0.0674 | 0.8333 ± 0.1559 | 0.6750 | 0.8235 | 0.3750 | 0.2500 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/1 | 0.7000 ± 0.0685 | 0.6867 ± 0.0828 | 0.6765 ± 0.0802 | 0.5333 ± 0.1394 | 0.7000 | 0.5294 | 0.3750 | 0.0000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/3 | 0.6750 ± 0.0685 | 0.6617 ± 0.0776 | 0.6537 ± 0.0762 | 0.5333 ± 0.1394 | 0.6750 | 0.5294 | 0.3750 | 0.0000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/5 | 0.7000 ± 0.0685 | 0.6867 ± 0.0828 | 0.6799 ± 0.0834 | 0.5833 ± 0.1667 | 0.7000 | 0.5882 | 0.3750 | 0.0000 | 완료 |
| group1 | rbf_svm | none/0 | 0.8250 ± 0.1425 | 0.8183 ± 0.1665 | 0.8086 ± 0.1663 | 0.7167 ± 0.2981 | 0.8250 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | jittering/1 | 0.7750 ± 0.1046 | 0.7783 ± 0.1325 | 0.7586 ± 0.1274 | 0.7167 ± 0.2981 | 0.7750 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | jittering/3 | 0.7500 ± 0.0884 | 0.7583 ± 0.1161 | 0.7340 ± 0.1105 | 0.7167 ± 0.2981 | 0.7500 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | jittering/5 | 0.7500 ± 0.0884 | 0.7583 ± 0.1161 | 0.7340 ± 0.1105 | 0.7167 ± 0.2981 | 0.7500 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | smooth/1 | 0.8250 ± 0.1425 | 0.8183 ± 0.1665 | 0.8086 ± 0.1663 | 0.7167 ± 0.2981 | 0.8250 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | smooth/3 | 0.7750 ± 0.1369 | 0.7733 ± 0.1637 | 0.7603 ± 0.1555 | 0.7167 ± 0.2981 | 0.7750 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | smooth/5 | 0.7250 ± 0.1630 | 0.7283 ± 0.1833 | 0.7119 ± 0.1734 | 0.7167 ± 0.2981 | 0.7250 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | local_time_warp/1 | 0.8250 ± 0.1425 | 0.8183 ± 0.1665 | 0.8086 ± 0.1663 | 0.7167 ± 0.2981 | 0.8250 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | local_time_warp/3 | 0.7750 ± 0.1046 | 0.7783 ± 0.1325 | 0.7586 ± 0.1274 | 0.7167 ± 0.2981 | 0.7750 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group1 | rbf_svm | local_time_warp/5 | 0.7250 ± 0.1630 | 0.7333 ± 0.1838 | 0.7053 ± 0.1839 | 0.6667 ± 0.3584 | 0.7250 | 0.6471 | 0.5000 | 0.0000 | 완료 |
| group2 | logistic_regression_l2 | none/0 | 0.8250 ± 0.2092 | 0.8300 ± 0.2110 | 0.8179 ± 0.2221 | 0.8000 ± 0.3260 | 0.8250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | jittering/1 | 0.8500 ± 0.1630 | 0.8550 ± 0.1643 | 0.8484 ± 0.1650 | 0.8500 ± 0.2236 | 0.8500 | 0.8235 | 0.8750 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | jittering/3 | 0.8500 ± 0.1630 | 0.8550 ± 0.1643 | 0.8484 ± 0.1650 | 0.8500 ± 0.2236 | 0.8500 | 0.8235 | 0.8750 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | jittering/5 | 0.8500 ± 0.1630 | 0.8550 ± 0.1643 | 0.8484 ± 0.1650 | 0.8500 ± 0.2236 | 0.8500 | 0.8235 | 0.8750 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | smooth/1 | 0.8500 ± 0.1630 | 0.8550 ± 0.1643 | 0.8373 ± 0.1849 | 0.8000 ± 0.3260 | 0.8500 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | smooth/3 | 0.8250 ± 0.1896 | 0.8300 ± 0.1915 | 0.8111 ± 0.2082 | 0.7500 ± 0.3536 | 0.8250 | 0.7059 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | smooth/5 | 0.8250 ± 0.1896 | 0.8300 ± 0.1915 | 0.8111 ± 0.2082 | 0.7500 ± 0.3536 | 0.8250 | 0.7059 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/1 | 0.8250 ± 0.2092 | 0.8300 ± 0.2110 | 0.8179 ± 0.2221 | 0.8000 ± 0.3260 | 0.8250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/3 | 0.8250 ± 0.1677 | 0.8217 ± 0.1697 | 0.8205 ± 0.1715 | 0.7833 ± 0.2173 | 0.8250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/5 | 0.8250 ± 0.1677 | 0.8217 ± 0.1697 | 0.8205 ± 0.1715 | 0.7833 ± 0.2173 | 0.8250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group2 | rbf_svm | none/0 | 0.7750 ± 0.1630 | 0.7683 ± 0.1820 | 0.7501 ± 0.1918 | 0.6667 ± 0.3584 | 0.7750 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group2 | rbf_svm | jittering/1 | 0.7500 ± 0.1976 | 0.7433 ± 0.2127 | 0.7307 ± 0.2184 | 0.6667 ± 0.3584 | 0.7500 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | jittering/3 | 0.7000 ± 0.1425 | 0.7033 ± 0.1660 | 0.6807 ± 0.1629 | 0.6667 ± 0.3584 | 0.7000 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | jittering/5 | 0.6750 ± 0.1118 | 0.6700 ± 0.1293 | 0.6527 ± 0.1304 | 0.6000 ± 0.3084 | 0.6750 | 0.5882 | 0.7500 | 0.5000 | 완료 |
| group2 | rbf_svm | smooth/1 | 0.7500 ± 0.1250 | 0.7350 ± 0.1392 | 0.7210 ± 0.1511 | 0.6000 ± 0.3084 | 0.7500 | 0.5882 | 1.0000 | 1.0000 | 완료 |
| group2 | rbf_svm | smooth/3 | 0.7750 ± 0.1046 | 0.7817 ± 0.1182 | 0.7586 ± 0.1274 | 0.7333 ± 0.3084 | 0.7750 | 0.7059 | 1.0000 | 1.0000 | 완료 |
| group2 | rbf_svm | smooth/5 | 0.7500 ± 0.0884 | 0.7617 ± 0.1003 | 0.7340 ± 0.1105 | 0.7333 ± 0.3084 | 0.7500 | 0.7059 | 1.0000 | 1.0000 | 완료 |
| group2 | rbf_svm | local_time_warp/1 | 0.7500 ± 0.1976 | 0.7433 ± 0.2127 | 0.7307 ± 0.2184 | 0.6667 ± 0.3584 | 0.7500 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | local_time_warp/3 | 0.7000 ± 0.1677 | 0.6983 ± 0.1893 | 0.6791 ± 0.1853 | 0.6167 ± 0.3613 | 0.7000 | 0.5882 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | local_time_warp/5 | 0.7000 ± 0.1118 | 0.6900 ± 0.1319 | 0.6705 ± 0.1327 | 0.5500 ± 0.2981 | 0.7000 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | none/0 | 0.7500 ± 0.1531 | 0.7483 ± 0.1690 | 0.7365 ± 0.1684 | 0.7167 ± 0.2981 | 0.7500 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | jittering/1 | 0.7250 ± 0.1630 | 0.7233 ± 0.1777 | 0.7103 ± 0.1758 | 0.6667 ± 0.3118 | 0.7250 | 0.6471 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | jittering/3 | 0.7250 ± 0.1630 | 0.7233 ± 0.1777 | 0.7103 ± 0.1758 | 0.6667 ± 0.3118 | 0.7250 | 0.6471 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | jittering/5 | 0.7500 ± 0.1531 | 0.7483 ± 0.1690 | 0.7365 ± 0.1684 | 0.7167 ± 0.2981 | 0.7500 | 0.7059 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | smooth/1 | 0.7250 ± 0.1630 | 0.7233 ± 0.1613 | 0.7070 ± 0.1750 | 0.6167 ± 0.2739 | 0.7250 | 0.5882 | 0.7500 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | smooth/3 | 0.8250 ± 0.1425 | 0.8400 ± 0.1399 | 0.8230 ± 0.1443 | 0.8500 ± 0.2236 | 0.8250 | 0.8235 | 1.0000 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | smooth/5 | 0.7500 ± 0.1768 | 0.7700 ± 0.1708 | 0.7349 ± 0.1907 | 0.7500 ± 0.3536 | 0.7500 | 0.7059 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/1 | 0.7250 ± 0.1630 | 0.7233 ± 0.1777 | 0.7103 ± 0.1758 | 0.6667 ± 0.3118 | 0.7250 | 0.6471 | 0.5000 | 0.2500 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/3 | 0.6750 ± 0.1896 | 0.6650 ± 0.1948 | 0.6537 ± 0.2034 | 0.5500 ± 0.2981 | 0.6750 | 0.5294 | 0.5000 | 0.2500 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/5 | 0.6750 ± 0.1896 | 0.6650 ± 0.1948 | 0.6537 ± 0.2034 | 0.5500 ± 0.2981 | 0.6750 | 0.5294 | 0.5000 | 0.2500 | 완료 |
| group3 | rbf_svm | none/0 | 0.8000 ± 0.1425 | 0.8017 ± 0.1479 | 0.7840 ± 0.1634 | 0.7333 ± 0.3084 | 0.8000 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group3 | rbf_svm | jittering/1 | 0.8000 ± 0.1425 | 0.8017 ± 0.1479 | 0.7951 ± 0.1457 | 0.7833 ± 0.2173 | 0.8000 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group3 | rbf_svm | jittering/3 | 0.8000 ± 0.1118 | 0.8067 ± 0.1230 | 0.7943 ± 0.1151 | 0.7833 ± 0.2173 | 0.8000 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group3 | rbf_svm | jittering/5 | 0.8250 ± 0.0685 | 0.8317 ± 0.0830 | 0.8205 ± 0.0722 | 0.8333 ± 0.1559 | 0.8250 | 0.8235 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | smooth/1 | 0.8500 ± 0.1046 | 0.8517 ± 0.1109 | 0.8459 ± 0.1085 | 0.8333 ± 0.1559 | 0.8500 | 0.8235 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | smooth/3 | 0.8250 ± 0.0685 | 0.8317 ± 0.0830 | 0.8205 ± 0.0722 | 0.8333 ± 0.1559 | 0.8250 | 0.8235 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | smooth/5 | 0.8250 ± 0.0685 | 0.8317 ± 0.0830 | 0.8205 ± 0.0722 | 0.8333 ± 0.1559 | 0.8250 | 0.8235 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | local_time_warp/1 | 0.8000 ± 0.1425 | 0.7933 ± 0.1652 | 0.7873 ± 0.1623 | 0.7667 ± 0.2726 | 0.8000 | 0.7647 | 0.6250 | 0.2500 | 완료 |
| group3 | rbf_svm | local_time_warp/3 | 0.7750 ± 0.1630 | 0.7683 ± 0.1820 | 0.7611 ± 0.1795 | 0.7167 ± 0.2981 | 0.7750 | 0.7059 | 0.6250 | 0.2500 | 완료 |
| group3 | rbf_svm | local_time_warp/5 | 0.7750 ± 0.1630 | 0.7683 ± 0.1820 | 0.7611 ± 0.1795 | 0.7167 ± 0.2981 | 0.7750 | 0.7059 | 0.6250 | 0.2500 | 완료 |

## 조건별 상세 결과

### group1 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/cv/attempt_f7a195fd7ca94d878fe5fea873745bd2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/cv/attempt_f7a195fd7ca94d878fe5fea873745bd2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/test/attempt_b1abb01f33084d6e9a965c258fc6f2c5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/test/attempt_b1abb01f33084d6e9a965c258fc6f2c5/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/cv/attempt_f7a195fd7ca94d878fe5fea873745bd2`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/test/attempt_b1abb01f33084d6e9a965c258fc6f2c5`.
- 실행 방식 CV individual, Test individual.
- 소요 시간 CV 4.76초, Test 1.18초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.0685, balanced accuracy 0.6867±0.0828, macro-F1 0.6765±0.0802, Failure recall 0.5333±0.1394.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6777, macro-F1 0.6800, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6923 | 0.5294 | 0.6000 | 17 |
| Success | 0.7037 | 0.8261 | 0.7600 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.2727, Failure recall 0.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[0, 4], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.0000 | 0.0000 | 0.0000 | 4 |
| Success | 0.4286 | 0.7500 | 0.5455 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/cv/attempt_f7a195fd7ca94d878fe5fea873745bd2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/cv/attempt_f7a195fd7ca94d878fe5fea873745bd2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/none_0/test/attempt_b1abb01f33084d6e9a965c258fc6f2c5/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/cv/attempt_a83f94dc8c014a69b8a4a5df1f181a1e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/cv/attempt_a83f94dc8c014a69b8a4a5df1f181a1e/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/test/attempt_73124ef7a93f46c992cf79f40cf57c07/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/test/attempt_73124ef7a93f46c992cf79f40cf57c07/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/cv/attempt_a83f94dc8c014a69b8a4a5df1f181a1e`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/test/attempt_73124ef7a93f46c992cf79f40cf57c07`.
- 실행 방식 CV individual, Test batch.
- 소요 시간 CV 4.80초, Test 1.02초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.7183±0.1109, macro-F1 0.6816±0.1235, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.7008, macro-F1 0.6970, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6316 | 0.7059 | 0.6667 | 17 |
| Success | 0.7619 | 0.6957 | 0.7273 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.2500 | 0.2857 | 4 |
| Success | 0.4000 | 0.5000 | 0.4444 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/cv/attempt_a83f94dc8c014a69b8a4a5df1f181a1e/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/cv/attempt_a83f94dc8c014a69b8a4a5df1f181a1e/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_1/test/attempt_73124ef7a93f46c992cf79f40cf57c07/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/cv/attempt_ec32d8cfc8e24c2f97c2a81d0e35845f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/cv/attempt_ec32d8cfc8e24c2f97c2a81d0e35845f/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/test/attempt_2a07353a11eb4a639b40836b1b5b171d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/test/attempt_2a07353a11eb4a639b40836b1b5b171d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/cv/attempt_ec32d8cfc8e24c2f97c2a81d0e35845f`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/test/attempt_2a07353a11eb4a639b40836b1b5b171d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.20초, Test 1.06초.
- Fold 평균±표본 표준편차 accuracy 0.6250±0.0884, balanced accuracy 0.6517±0.0936, macro-F1 0.6114±0.0949, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.7500 | 0.2500 | [[3, 1], [3, 1]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.6250, balanced accuracy 0.6509, macro-F1 0.6229, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [12, 11]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5385 | 0.8235 | 0.6512 | 17 |
| Success | 0.7857 | 0.4783 | 0.5946 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.2500 | 0.2857 | 4 |
| Success | 0.4000 | 0.5000 | 0.4444 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/cv/attempt_ec32d8cfc8e24c2f97c2a81d0e35845f/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/cv/attempt_ec32d8cfc8e24c2f97c2a81d0e35845f/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_3/test/attempt_2a07353a11eb4a639b40836b1b5b171d/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/cv/attempt_a6ee2ad29c65499288a9f2c80cdd578e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/cv/attempt_a6ee2ad29c65499288a9f2c80cdd578e/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/test/attempt_f8c66d886d094a2ebc7a4b3479a5b485/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/test/attempt_f8c66d886d094a2ebc7a4b3479a5b485/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/cv/attempt_a6ee2ad29c65499288a9f2c80cdd578e`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/test/attempt_f8c66d886d094a2ebc7a4b3479a5b485`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.95초, Test 1.18초.
- Fold 평균±표본 표준편차 accuracy 0.6000±0.1046, balanced accuracy 0.6317±0.0914, macro-F1 0.5810±0.1143, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.5000 | 0.6000 | 0.4667 | 1.0000 | 0.2000 | [[3, 0], [4, 1]] | — |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.7500 | 0.2500 | [[3, 1], [3, 1]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.6000, balanced accuracy 0.6292, macro-F1 0.5960, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [13, 10]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5185 | 0.8235 | 0.6364 | 17 |
| Success | 0.7692 | 0.4348 | 0.5556 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/cv/attempt_a6ee2ad29c65499288a9f2c80cdd578e/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/cv/attempt_a6ee2ad29c65499288a9f2c80cdd578e/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/jittering_5/test/attempt_f8c66d886d094a2ebc7a4b3479a5b485/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/cv/attempt_75509717c79d4d479d4d3aab80ffceda/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/cv/attempt_75509717c79d4d479d4d3aab80ffceda/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/test/attempt_0c4cfb99ed684b9c8294316ad00c0b5b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/test/attempt_0c4cfb99ed684b9c8294316ad00c0b5b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/cv/attempt_75509717c79d4d479d4d3aab80ffceda`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/test/attempt_0c4cfb99ed684b9c8294316ad00c0b5b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.79초, Test 1.23초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.7083±0.1280, macro-F1 0.6849±0.1255, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.7084, macro-F1 0.6992, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6190 | 0.7647 | 0.6842 | 17 |
| Success | 0.7895 | 0.6522 | 0.7143 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/cv/attempt_75509717c79d4d479d4d3aab80ffceda/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/cv/attempt_75509717c79d4d479d4d3aab80ffceda/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_1/test/attempt_0c4cfb99ed684b9c8294316ad00c0b5b/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/cv/attempt_23ab7f17c6a64183bca660152c3c58bf/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/cv/attempt_23ab7f17c6a64183bca660152c3c58bf/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/test/attempt_21d0527992054dd4ad93b61ebb505a2e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/test/attempt_21d0527992054dd4ad93b61ebb505a2e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/cv/attempt_23ab7f17c6a64183bca660152c3c58bf`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/test/attempt_21d0527992054dd4ad93b61ebb505a2e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.78초, Test 1.16초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.0685, balanced accuracy 0.6967±0.0747, macro-F1 0.6681±0.0674, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6944, macro-F1 0.6748, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [10, 13]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5833 | 0.8235 | 0.6829 | 17 |
| Success | 0.8125 | 0.5652 | 0.6667 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.2500 | 0.2857 | 4 |
| Success | 0.4000 | 0.5000 | 0.4444 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/cv/attempt_23ab7f17c6a64183bca660152c3c58bf/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/cv/attempt_23ab7f17c6a64183bca660152c3c58bf/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_3/test/attempt_21d0527992054dd4ad93b61ebb505a2e/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/cv/attempt_b28057f042234ced8d0b4fc4fe3def54/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/cv/attempt_b28057f042234ced8d0b4fc4fe3def54/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/test/attempt_2062dbddd0b04e99b8b50b9e98d97312/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/test/attempt_2062dbddd0b04e99b8b50b9e98d97312/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/cv/attempt_b28057f042234ced8d0b4fc4fe3def54`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/test/attempt_2062dbddd0b04e99b8b50b9e98d97312`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.26초, Test 1.14초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.0685, balanced accuracy 0.6967±0.0747, macro-F1 0.6681±0.0674, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6944, macro-F1 0.6748, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [10, 13]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5833 | 0.8235 | 0.6829 | 17 |
| Success | 0.8125 | 0.5652 | 0.6667 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.2500 | 0.2857 | 4 |
| Success | 0.4000 | 0.5000 | 0.4444 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/cv/attempt_b28057f042234ced8d0b4fc4fe3def54/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/cv/attempt_b28057f042234ced8d0b4fc4fe3def54/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/smooth_5/test/attempt_2062dbddd0b04e99b8b50b9e98d97312/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c3e7136a38414173b4f865b5966f88b7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c3e7136a38414173b4f865b5966f88b7/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/test/attempt_2ddcade97a2448838a0be6cc2b76a79f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/test/attempt_2ddcade97a2448838a0be6cc2b76a79f/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c3e7136a38414173b4f865b5966f88b7`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/test/attempt_2ddcade97a2448838a0be6cc2b76a79f`.
- 실행 방식 CV individual, Test batch.
- 소요 시간 CV 4.39초, Test 1.13초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.0685, balanced accuracy 0.6867±0.0828, macro-F1 0.6765±0.0802, Failure recall 0.5333±0.1394.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6777, macro-F1 0.6800, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6923 | 0.5294 | 0.6000 | 17 |
| Success | 0.7037 | 0.8261 | 0.7600 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.2727, Failure recall 0.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[0, 4], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.0000 | 0.0000 | 0.0000 | 4 |
| Success | 0.4286 | 0.7500 | 0.5455 | 4 |

동일 특징으로 기록한 증강 행 CV 108개, Test 27개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c3e7136a38414173b4f865b5966f88b7/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c3e7136a38414173b4f865b5966f88b7/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/test/attempt_2ddcade97a2448838a0be6cc2b76a79f/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_2192490f0d234cfdbe9dc3dfb4f6a85c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_2192490f0d234cfdbe9dc3dfb4f6a85c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/test/attempt_46b678396a9e4a3bbacf5b10a12b65e1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/test/attempt_46b678396a9e4a3bbacf5b10a12b65e1/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_2192490f0d234cfdbe9dc3dfb4f6a85c`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/test/attempt_46b678396a9e4a3bbacf5b10a12b65e1`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.61초, Test 1.23초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.0685, balanced accuracy 0.6617±0.0776, macro-F1 0.6537±0.0762, Failure recall 0.5333±0.1394.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.2727, Failure recall 0.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[0, 4], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.0000 | 0.0000 | 0.0000 | 4 |
| Success | 0.4286 | 0.7500 | 0.5455 | 4 |

동일 특징으로 기록한 증강 행 CV 344개, Test 86개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_2192490f0d234cfdbe9dc3dfb4f6a85c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_2192490f0d234cfdbe9dc3dfb4f6a85c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/test/attempt_46b678396a9e4a3bbacf5b10a12b65e1/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_e93cfc1e62b34a7793167fea08248ae0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_e93cfc1e62b34a7793167fea08248ae0/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/test/attempt_cbd9198d30d348cea4fd360a6a7b8e50/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/test/attempt_cbd9198d30d348cea4fd360a6a7b8e50/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_e93cfc1e62b34a7793167fea08248ae0`, Test `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/test/attempt_cbd9198d30d348cea4fd360a6a7b8e50`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.52초, Test 1.37초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.0685, balanced accuracy 0.6867±0.0828, macro-F1 0.6799±0.0834, Failure recall 0.5833±0.1667.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6854, macro-F1 0.6875, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5882 | 0.6250 | 17 |
| Success | 0.7200 | 0.7826 | 0.7500 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.2727, Failure recall 0.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[0, 4], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.0000 | 0.0000 | 0.0000 | 4 |
| Success | 0.4286 | 0.7500 | 0.5455 | 4 |

동일 특징으로 기록한 증강 행 CV 552개, Test 138개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_e93cfc1e62b34a7793167fea08248ae0/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_e93cfc1e62b34a7793167fea08248ae0/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/test/attempt_cbd9198d30d348cea4fd360a6a7b8e50/test_predictions.csv`.

### group1 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/cv/attempt_cbe3a79202994640b2b693a97b104d1d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/cv/attempt_cbe3a79202994640b2b693a97b104d1d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/test/attempt_3d54a158ce024bdf8aabd1b6a7a03a78/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/test/attempt_3d54a158ce024bdf8aabd1b6a7a03a78/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/cv/attempt_cbe3a79202994640b2b693a97b104d1d`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/test/attempt_3d54a158ce024bdf8aabd1b6a7a03a78`.
- 실행 방식 CV individual, Test batch.
- 소요 시간 CV 3.10초, Test 1.12초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1425, balanced accuracy 0.8183±0.1665, macro-F1 0.8086±0.1663, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/cv/attempt_cbe3a79202994640b2b693a97b104d1d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/cv/attempt_cbe3a79202994640b2b693a97b104d1d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/none_0/test/attempt_3d54a158ce024bdf8aabd1b6a7a03a78/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/cv/attempt_46b55b297992476685d220d89e5c177f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/cv/attempt_46b55b297992476685d220d89e5c177f/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/test/attempt_280770dd111446fe94438f07b06b2939/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/test/attempt_280770dd111446fe94438f07b06b2939/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/cv/attempt_46b55b297992476685d220d89e5c177f`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/test/attempt_280770dd111446fe94438f07b06b2939`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.48초, Test 1.12초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7783±0.1325, macro-F1 0.7586±0.1274, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/cv/attempt_46b55b297992476685d220d89e5c177f/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/cv/attempt_46b55b297992476685d220d89e5c177f/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_1/test/attempt_280770dd111446fe94438f07b06b2939/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/cv/attempt_1839ec676e5947a8822b13b15a6b2bde/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/cv/attempt_1839ec676e5947a8822b13b15a6b2bde/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/test/attempt_9a942c980da547379ee8008a328b107e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/test/attempt_9a942c980da547379ee8008a328b107e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/cv/attempt_1839ec676e5947a8822b13b15a6b2bde`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/test/attempt_9a942c980da547379ee8008a328b107e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.07초, Test 1.18초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7583±0.1161, macro-F1 0.7340±0.1105, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/cv/attempt_1839ec676e5947a8822b13b15a6b2bde/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/cv/attempt_1839ec676e5947a8822b13b15a6b2bde/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_3/test/attempt_9a942c980da547379ee8008a328b107e/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/cv/attempt_e8c3c8bae39d4735a5d5510406bd5097/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/cv/attempt_e8c3c8bae39d4735a5d5510406bd5097/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/test/attempt_91fd50bccee449bba0720e3b36257b78/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/test/attempt_91fd50bccee449bba0720e3b36257b78/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/cv/attempt_e8c3c8bae39d4735a5d5510406bd5097`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/test/attempt_91fd50bccee449bba0720e3b36257b78`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.18초, Test 1.18초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7583±0.1161, macro-F1 0.7340±0.1105, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/cv/attempt_e8c3c8bae39d4735a5d5510406bd5097/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/cv/attempt_e8c3c8bae39d4735a5d5510406bd5097/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/jittering_5/test/attempt_91fd50bccee449bba0720e3b36257b78/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/cv/attempt_fafc84dd18ea43a992509bf0cd33a0fb/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/cv/attempt_fafc84dd18ea43a992509bf0cd33a0fb/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/test/attempt_ba22e4209dfd421087516c792a781679/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/test/attempt_ba22e4209dfd421087516c792a781679/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/cv/attempt_fafc84dd18ea43a992509bf0cd33a0fb`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/test/attempt_ba22e4209dfd421087516c792a781679`.
- 실행 방식 CV individual, Test batch.
- 소요 시간 CV 4.70초, Test 1.00초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1425, balanced accuracy 0.8183±0.1665, macro-F1 0.8086±0.1663, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/cv/attempt_fafc84dd18ea43a992509bf0cd33a0fb/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/cv/attempt_fafc84dd18ea43a992509bf0cd33a0fb/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_1/test/attempt_ba22e4209dfd421087516c792a781679/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/cv/attempt_0595bfa297fb47cf895a7b2b2463ff15/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/cv/attempt_0595bfa297fb47cf895a7b2b2463ff15/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/test/attempt_f2b86980248e4a048d415bae57f2cfe9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/test/attempt_f2b86980248e4a048d415bae57f2cfe9/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/cv/attempt_0595bfa297fb47cf895a7b2b2463ff15`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/test/attempt_f2b86980248e4a048d415bae57f2cfe9`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.62초, Test 1.11초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1369, balanced accuracy 0.7733±0.1637, macro-F1 0.7603±0.1555, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/cv/attempt_0595bfa297fb47cf895a7b2b2463ff15/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/cv/attempt_0595bfa297fb47cf895a7b2b2463ff15/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_3/test/attempt_f2b86980248e4a048d415bae57f2cfe9/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/cv/attempt_234aeb6e53b74101b797e8b8604d45fb/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/cv/attempt_234aeb6e53b74101b797e8b8604d45fb/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/test/attempt_d97fb67fb88346e890328ac209b7cd39/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/test/attempt_d97fb67fb88346e890328ac209b7cd39/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/cv/attempt_234aeb6e53b74101b797e8b8604d45fb`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/test/attempt_d97fb67fb88346e890328ac209b7cd39`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.74초, Test 1.18초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7283±0.1833, macro-F1 0.7119±0.1734, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7225, macro-F1 0.7206, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.7059 | 0.6857 | 17 |
| Success | 0.7727 | 0.7391 | 0.7556 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/cv/attempt_234aeb6e53b74101b797e8b8604d45fb/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/cv/attempt_234aeb6e53b74101b797e8b8604d45fb/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/smooth_5/test/attempt_d97fb67fb88346e890328ac209b7cd39/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/cv/attempt_c090ab9949074201aa6437f615bdf5c7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/cv/attempt_c090ab9949074201aa6437f615bdf5c7/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/test/attempt_0f0473953fdf4ca3ad846261fde4c237/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/test/attempt_0f0473953fdf4ca3ad846261fde4c237/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/cv/attempt_c090ab9949074201aa6437f615bdf5c7`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/test/attempt_0f0473953fdf4ca3ad846261fde4c237`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.12초, Test 0.95초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1425, balanced accuracy 0.8183±0.1665, macro-F1 0.8086±0.1663, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 108개, Test 27개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/cv/attempt_c090ab9949074201aa6437f615bdf5c7/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/cv/attempt_c090ab9949074201aa6437f615bdf5c7/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_1/test/attempt_0f0473953fdf4ca3ad846261fde4c237/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/cv/attempt_ca1a1e6495e14c3e95e573b2b65784ff/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/cv/attempt_ca1a1e6495e14c3e95e573b2b65784ff/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/test/attempt_907af160de424430a29eb18c8b7d002f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/test/attempt_907af160de424430a29eb18c8b7d002f/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/cv/attempt_ca1a1e6495e14c3e95e573b2b65784ff`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/test/attempt_907af160de424430a29eb18c8b7d002f`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.77초, Test 1.04초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7783±0.1325, macro-F1 0.7586±0.1274, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 344개, Test 86개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/cv/attempt_ca1a1e6495e14c3e95e573b2b65784ff/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/cv/attempt_ca1a1e6495e14c3e95e573b2b65784ff/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_3/test/attempt_907af160de424430a29eb18c8b7d002f/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/cv/attempt_71de2770947c48f7b969cda15e46a2f4/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/cv/attempt_71de2770947c48f7b969cda15e46a2f4/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/test/attempt_9adf32b78b8e44978541108a047673f0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/test/attempt_9adf32b78b8e44978541108a047673f0/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/cv/attempt_71de2770947c48f7b969cda15e46a2f4`, Test `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/test/attempt_9adf32b78b8e44978541108a047673f0`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.56초, Test 1.18초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7333±0.1838, macro-F1 0.7053±0.1839, Failure recall 0.6667±0.3584.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4667 | 0.4667 | 0.3333 | 0.6000 | [[1, 2], [2, 3]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7148, macro-F1 0.7163, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6875 | 0.6471 | 0.6667 | 17 |
| Success | 0.7500 | 0.7826 | 0.7660 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.3333, Failure recall 0.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[0, 4], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.0000 | 0.0000 | 0.0000 | 4 |
| Success | 0.5000 | 1.0000 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 552개, Test 138개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/cv/attempt_71de2770947c48f7b969cda15e46a2f4/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/cv/attempt_71de2770947c48f7b969cda15e46a2f4/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group1/rbf_svm/local_time_warp_5/test/attempt_9adf32b78b8e44978541108a047673f0/test_predictions.csv`.

### group2 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/cv/attempt_4c6a02f8b6f04788a5de9f87a58c0b70/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/cv/attempt_4c6a02f8b6f04788a5de9f87a58c0b70/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/test/attempt_155b66ab3aec47268cf958dd16b62a99/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/test/attempt_155b66ab3aec47268cf958dd16b62a99/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/cv/attempt_4c6a02f8b6f04788a5de9f87a58c0b70`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/test/attempt_155b66ab3aec47268cf958dd16b62a99`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.94초, Test 1.73초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.2092, balanced accuracy 0.8300±0.2110, macro-F1 0.8179±0.2221, Failure recall 0.8000±0.3260.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8171, macro-F1 0.8195, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8125 | 0.7647 | 0.7879 | 17 |
| Success | 0.8333 | 0.8696 | 0.8511 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/cv/attempt_4c6a02f8b6f04788a5de9f87a58c0b70/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/cv/attempt_4c6a02f8b6f04788a5de9f87a58c0b70/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/none_0/test/attempt_155b66ab3aec47268cf958dd16b62a99/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/cv/attempt_78ffd448fe1549419e5f1d637e6f28a9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/cv/attempt_78ffd448fe1549419e5f1d637e6f28a9/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/test/attempt_c1b1999c69bd4d67b53c9bdc9e1fea28/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/test/attempt_c1b1999c69bd4d67b53c9bdc9e1fea28/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/cv/attempt_78ffd448fe1549419e5f1d637e6f28a9`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/test/attempt_c1b1999c69bd4d67b53c9bdc9e1fea28`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.42초, Test 1.69초.
- Fold 평균±표본 표준편차 accuracy 0.8500±0.1630, balanced accuracy 0.8550±0.1643, macro-F1 0.8484±0.1650, Failure recall 0.8500±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.8500, balanced accuracy 0.8465, macro-F1 0.8465, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8235 | 0.8235 | 0.8235 | 17 |
| Success | 0.8696 | 0.8696 | 0.8696 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/cv/attempt_78ffd448fe1549419e5f1d637e6f28a9/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/cv/attempt_78ffd448fe1549419e5f1d637e6f28a9/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_1/test/attempt_c1b1999c69bd4d67b53c9bdc9e1fea28/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/cv/attempt_98d5534f3b4b410c999b318d033e31d6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/cv/attempt_98d5534f3b4b410c999b318d033e31d6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/test/attempt_5000ec4720db4048bdddc6bf285b49fe/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/test/attempt_5000ec4720db4048bdddc6bf285b49fe/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/cv/attempt_98d5534f3b4b410c999b318d033e31d6`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/test/attempt_5000ec4720db4048bdddc6bf285b49fe`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.13초, Test 1.74초.
- Fold 평균±표본 표준편차 accuracy 0.8500±0.1630, balanced accuracy 0.8550±0.1643, macro-F1 0.8484±0.1650, Failure recall 0.8500±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.8500, balanced accuracy 0.8465, macro-F1 0.8465, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8235 | 0.8235 | 0.8235 | 17 |
| Success | 0.8696 | 0.8696 | 0.8696 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/cv/attempt_98d5534f3b4b410c999b318d033e31d6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/cv/attempt_98d5534f3b4b410c999b318d033e31d6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_3/test/attempt_5000ec4720db4048bdddc6bf285b49fe/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/cv/attempt_bbe99984d3694c10a518027fd603c014/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/cv/attempt_bbe99984d3694c10a518027fd603c014/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/test/attempt_e550742fae504db0ab9a60e799c32fe8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/test/attempt_e550742fae504db0ab9a60e799c32fe8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/cv/attempt_bbe99984d3694c10a518027fd603c014`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/test/attempt_e550742fae504db0ab9a60e799c32fe8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.04초, Test 1.88초.
- Fold 평균±표본 표준편차 accuracy 0.8500±0.1630, balanced accuracy 0.8550±0.1643, macro-F1 0.8484±0.1650, Failure recall 0.8500±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.8500, balanced accuracy 0.8465, macro-F1 0.8465, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8235 | 0.8235 | 0.8235 | 17 |
| Success | 0.8696 | 0.8696 | 0.8696 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/cv/attempt_bbe99984d3694c10a518027fd603c014/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/cv/attempt_bbe99984d3694c10a518027fd603c014/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/test/attempt_e550742fae504db0ab9a60e799c32fe8/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/cv/attempt_598f59045f3b4b95985567f10cbd0148/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/cv/attempt_598f59045f3b4b95985567f10cbd0148/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/test/attempt_08ae08115681491684b0dd4bfbf9868d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/test/attempt_08ae08115681491684b0dd4bfbf9868d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/cv/attempt_598f59045f3b4b95985567f10cbd0148`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/test/attempt_08ae08115681491684b0dd4bfbf9868d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.21초, Test 1.64초.
- Fold 평균±표본 표준편차 accuracy 0.8500±0.1630, balanced accuracy 0.8550±0.1643, macro-F1 0.8373±0.1849, Failure recall 0.8000±0.3260.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.8500, balanced accuracy 0.8389, macro-F1 0.8438, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8667 | 0.7647 | 0.8125 | 17 |
| Success | 0.8400 | 0.9130 | 0.8750 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/cv/attempt_598f59045f3b4b95985567f10cbd0148/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/cv/attempt_598f59045f3b4b95985567f10cbd0148/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_1/test/attempt_08ae08115681491684b0dd4bfbf9868d/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/cv/attempt_70bfccb934d6455eb2f78a4d4b29cc4e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/cv/attempt_70bfccb934d6455eb2f78a4d4b29cc4e/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/test/attempt_6f14dbe999824af58678ac7b1fed4100/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/test/attempt_6f14dbe999824af58678ac7b1fed4100/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/cv/attempt_70bfccb934d6455eb2f78a4d4b29cc4e`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/test/attempt_6f14dbe999824af58678ac7b1fed4100`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.51초, Test 2.14초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1896, balanced accuracy 0.8300±0.1915, macro-F1 0.8111±0.2082, Failure recall 0.7500±0.3536.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/cv/attempt_70bfccb934d6455eb2f78a4d4b29cc4e/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/cv/attempt_70bfccb934d6455eb2f78a4d4b29cc4e/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_3/test/attempt_6f14dbe999824af58678ac7b1fed4100/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/cv/attempt_0faee1fb2091430fa7414d352ac28ae6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/cv/attempt_0faee1fb2091430fa7414d352ac28ae6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/test/attempt_81a4a9a3b4424005938df4f2fd6ee0e3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/test/attempt_81a4a9a3b4424005938df4f2fd6ee0e3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/cv/attempt_0faee1fb2091430fa7414d352ac28ae6`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/test/attempt_81a4a9a3b4424005938df4f2fd6ee0e3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.89초, Test 2.06초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1896, balanced accuracy 0.8300±0.1915, macro-F1 0.8111±0.2082, Failure recall 0.7500±0.3536.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/cv/attempt_0faee1fb2091430fa7414d352ac28ae6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/cv/attempt_0faee1fb2091430fa7414d352ac28ae6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/smooth_5/test/attempt_81a4a9a3b4424005938df4f2fd6ee0e3/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_e0e75dedf1a84ced83d6ebed8f4eefe9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_e0e75dedf1a84ced83d6ebed8f4eefe9/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/test/attempt_a1b4cd8cad534d218547d64c6aedfe3b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/test/attempt_a1b4cd8cad534d218547d64c6aedfe3b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_e0e75dedf1a84ced83d6ebed8f4eefe9`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/test/attempt_a1b4cd8cad534d218547d64c6aedfe3b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.64초, Test 1.78초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.2092, balanced accuracy 0.8300±0.2110, macro-F1 0.8179±0.2221, Failure recall 0.8000±0.3260.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8171, macro-F1 0.8195, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8125 | 0.7647 | 0.7879 | 17 |
| Success | 0.8333 | 0.8696 | 0.8511 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 32개, Test 8개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_e0e75dedf1a84ced83d6ebed8f4eefe9/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_e0e75dedf1a84ced83d6ebed8f4eefe9/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_1/test/attempt_a1b4cd8cad534d218547d64c6aedfe3b/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_054c4cef64a94da98b6e99dfb5ae2d70/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_054c4cef64a94da98b6e99dfb5ae2d70/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/test/attempt_ebe7c1a7981e4634a0f61479ed4ceaf6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/test/attempt_ebe7c1a7981e4634a0f61479ed4ceaf6/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_054c4cef64a94da98b6e99dfb5ae2d70`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/test/attempt_ebe7c1a7981e4634a0f61479ed4ceaf6`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.42초, Test 1.87초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1677, balanced accuracy 0.8217±0.1697, macro-F1 0.8205±0.1715, Failure recall 0.7833±0.2173.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8171, macro-F1 0.8195, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8125 | 0.7647 | 0.7879 | 17 |
| Success | 0.8333 | 0.8696 | 0.8511 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 84개, Test 21개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_054c4cef64a94da98b6e99dfb5ae2d70/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_054c4cef64a94da98b6e99dfb5ae2d70/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_3/test/attempt_ebe7c1a7981e4634a0f61479ed4ceaf6/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_4aa1c922f85340069fd35f5680913fa8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_4aa1c922f85340069fd35f5680913fa8/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/test/attempt_65067bfb2be54f6b82c5cc6dade50e57/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/test/attempt_65067bfb2be54f6b82c5cc6dade50e57/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_4aa1c922f85340069fd35f5680913fa8`, Test `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/test/attempt_65067bfb2be54f6b82c5cc6dade50e57`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.88초, Test 2.01초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1677, balanced accuracy 0.8217±0.1697, macro-F1 0.8205±0.1715, Failure recall 0.7833±0.2173.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8171, macro-F1 0.8195, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8125 | 0.7647 | 0.7879 | 17 |
| Success | 0.8333 | 0.8696 | 0.8511 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 148개, Test 37개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_4aa1c922f85340069fd35f5680913fa8/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_4aa1c922f85340069fd35f5680913fa8/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/local_time_warp_5/test/attempt_65067bfb2be54f6b82c5cc6dade50e57/test_predictions.csv`.

### group2 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/cv/attempt_9a4b13f0bd97455f8164591476745340/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/cv/attempt_9a4b13f0bd97455f8164591476745340/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/test/attempt_fcd134d95e304cff8bd403576be485ae/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/test/attempt_fcd134d95e304cff8bd403576be485ae/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/cv/attempt_9a4b13f0bd97455f8164591476745340`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/test/attempt_fcd134d95e304cff8bd403576be485ae`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.23초, Test 1.64초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1630, balanced accuracy 0.7683±0.1820, macro-F1 0.7501±0.1918, Failure recall 0.6667±0.3584.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7583, macro-F1 0.7630, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7857 | 0.6471 | 0.7097 | 17 |
| Success | 0.7692 | 0.8696 | 0.8163 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/cv/attempt_9a4b13f0bd97455f8164591476745340/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/cv/attempt_9a4b13f0bd97455f8164591476745340/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/none_0/test/attempt_fcd134d95e304cff8bd403576be485ae/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/cv/attempt_cb0eb07e1e7543ac8d88afca02feb2a1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/cv/attempt_cb0eb07e1e7543ac8d88afca02feb2a1/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/test/attempt_57a64b047f49403aaee1cbd25ad578e8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/test/attempt_57a64b047f49403aaee1cbd25ad578e8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/cv/attempt_cb0eb07e1e7543ac8d88afca02feb2a1`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/test/attempt_57a64b047f49403aaee1cbd25ad578e8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.95초, Test 1.69초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1976, balanced accuracy 0.7433±0.2127, macro-F1 0.7307±0.2184, Failure recall 0.6667±0.3584.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/cv/attempt_cb0eb07e1e7543ac8d88afca02feb2a1/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/cv/attempt_cb0eb07e1e7543ac8d88afca02feb2a1/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_1/test/attempt_57a64b047f49403aaee1cbd25ad578e8/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/cv/attempt_cf45e53f2a154bfdaf635789f70ac909/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/cv/attempt_cf45e53f2a154bfdaf635789f70ac909/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/test/attempt_9956f1d7f5b74e19a9b936f213962759/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/test/attempt_9956f1d7f5b74e19a9b936f213962759/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/cv/attempt_cf45e53f2a154bfdaf635789f70ac909`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/test/attempt_9956f1d7f5b74e19a9b936f213962759`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.44초, Test 1.84초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1425, balanced accuracy 0.7033±0.1660, macro-F1 0.6807±0.1629, Failure recall 0.6667±0.3584.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6931, macro-F1 0.6931, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6471 | 0.6471 | 0.6471 | 17 |
| Success | 0.7391 | 0.7391 | 0.7391 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/cv/attempt_cf45e53f2a154bfdaf635789f70ac909/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/cv/attempt_cf45e53f2a154bfdaf635789f70ac909/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/test/attempt_9956f1d7f5b74e19a9b936f213962759/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/cv/attempt_d20b569291c74db792184dbc67a80594/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/cv/attempt_d20b569291c74db792184dbc67a80594/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/test/attempt_75f746224fad41e2a5223c2ac7d24542/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/test/attempt_75f746224fad41e2a5223c2ac7d24542/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/cv/attempt_d20b569291c74db792184dbc67a80594`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/test/attempt_75f746224fad41e2a5223c2ac7d24542`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.56초, Test 1.92초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1118, balanced accuracy 0.6700±0.1293, macro-F1 0.6527±0.1304, Failure recall 0.6000±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6637, macro-F1 0.6647, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6250 | 0.5882 | 0.6061 | 17 |
| Success | 0.7083 | 0.7391 | 0.7234 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/cv/attempt_d20b569291c74db792184dbc67a80594/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/cv/attempt_d20b569291c74db792184dbc67a80594/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_5/test/attempt_75f746224fad41e2a5223c2ac7d24542/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/cv/attempt_c3a8f89f2a9145369851cb83afdeef0c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/cv/attempt_c3a8f89f2a9145369851cb83afdeef0c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/test/attempt_6d5a717ffcb14a14bb975b096bc19cf4/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/test/attempt_6d5a717ffcb14a14bb975b096bc19cf4/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/cv/attempt_c3a8f89f2a9145369851cb83afdeef0c`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/test/attempt_6d5a717ffcb14a14bb975b096bc19cf4`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.15초, Test 1.63초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7350±0.1392, macro-F1 0.7210±0.1511, Failure recall 0.6000±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7289, macro-F1 0.7333, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7692 | 0.5882 | 0.6667 | 17 |
| Success | 0.7407 | 0.8696 | 0.8000 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/cv/attempt_c3a8f89f2a9145369851cb83afdeef0c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/cv/attempt_c3a8f89f2a9145369851cb83afdeef0c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_1/test/attempt_6d5a717ffcb14a14bb975b096bc19cf4/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/cv/attempt_27c2f0961bb547ab950da3cb0550eaa9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/cv/attempt_27c2f0961bb547ab950da3cb0550eaa9/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/test/attempt_507106d5638c41c59e716d9f68b840b8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/test/attempt_507106d5638c41c59e716d9f68b840b8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/cv/attempt_27c2f0961bb547ab950da3cb0550eaa9`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/test/attempt_507106d5638c41c59e716d9f68b840b8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.58초, Test 1.77초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7817±0.1182, macro-F1 0.7586±0.1274, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/cv/attempt_27c2f0961bb547ab950da3cb0550eaa9/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/cv/attempt_27c2f0961bb547ab950da3cb0550eaa9/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_3/test/attempt_507106d5638c41c59e716d9f68b840b8/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/cv/attempt_bc71a447fa2d4102960885ff35d69f61/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/cv/attempt_bc71a447fa2d4102960885ff35d69f61/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/test/attempt_a6e7e863468e4a2680f13d086d7b8a8f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/test/attempt_a6e7e863468e4a2680f13d086d7b8a8f/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/cv/attempt_bc71a447fa2d4102960885ff35d69f61`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/test/attempt_a6e7e863468e4a2680f13d086d7b8a8f`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.73초, Test 2.00초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7617±0.1003, macro-F1 0.7340±0.1105, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/cv/attempt_bc71a447fa2d4102960885ff35d69f61/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/cv/attempt_bc71a447fa2d4102960885ff35d69f61/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/smooth_5/test/attempt_a6e7e863468e4a2680f13d086d7b8a8f/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_1692fb1352684bdb9e71daec684cfb03/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_1692fb1352684bdb9e71daec684cfb03/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/test/attempt_10565e0dd5cf4bcbb57ae5fca1eac543/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/test/attempt_10565e0dd5cf4bcbb57ae5fca1eac543/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_1692fb1352684bdb9e71daec684cfb03`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/test/attempt_10565e0dd5cf4bcbb57ae5fca1eac543`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.08초, Test 1.72초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1976, balanced accuracy 0.7433±0.2127, macro-F1 0.7307±0.2184, Failure recall 0.6667±0.3584.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 32개, Test 8개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_1692fb1352684bdb9e71daec684cfb03/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_1692fb1352684bdb9e71daec684cfb03/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/test/attempt_10565e0dd5cf4bcbb57ae5fca1eac543/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/cv/attempt_6f6e04fcfad447099314607719162435/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/cv/attempt_6f6e04fcfad447099314607719162435/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/test/attempt_2c69aed24f6540bab10a626496c99e9d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/test/attempt_2c69aed24f6540bab10a626496c99e9d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/cv/attempt_6f6e04fcfad447099314607719162435`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/test/attempt_2c69aed24f6540bab10a626496c99e9d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.35초, Test 1.80초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1677, balanced accuracy 0.6983±0.1893, macro-F1 0.6791±0.1853, Failure recall 0.6167±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6854, macro-F1 0.6875, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5882 | 0.6250 | 17 |
| Success | 0.7200 | 0.7826 | 0.7500 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 84개, Test 21개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/cv/attempt_6f6e04fcfad447099314607719162435/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/cv/attempt_6f6e04fcfad447099314607719162435/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_3/test/attempt_2c69aed24f6540bab10a626496c99e9d/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/cv/attempt_c00008f153524b0599165a0de16135f2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/cv/attempt_c00008f153524b0599165a0de16135f2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/test/attempt_71bc955c55574be1ac430b29f4c8bb9a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/test/attempt_71bc955c55574be1ac430b29f4c8bb9a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/cv/attempt_c00008f153524b0599165a0de16135f2`, Test `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/test/attempt_71bc955c55574be1ac430b29f4c8bb9a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.11초, Test 1.84초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.6900±0.1319, macro-F1 0.6705±0.1327, Failure recall 0.5500±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6777, macro-F1 0.6800, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6923 | 0.5294 | 0.6000 | 17 |
| Success | 0.7037 | 0.8261 | 0.7600 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 148개, Test 37개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/cv/attempt_c00008f153524b0599165a0de16135f2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/cv/attempt_c00008f153524b0599165a0de16135f2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_5/test/attempt_71bc955c55574be1ac430b29f4c8bb9a/test_predictions.csv`.

### group3 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/cv/attempt_b7e9ae47f6c9473d8c4121549ccb48f5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/cv/attempt_b7e9ae47f6c9473d8c4121549ccb48f5/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/test/attempt_3c6173d7d93649b5b5da1558b3f2e24a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/test/attempt_3c6173d7d93649b5b5da1558b3f2e24a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/cv/attempt_b7e9ae47f6c9473d8c4121549ccb48f5`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/test/attempt_3c6173d7d93649b5b5da1558b3f2e24a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.93초, Test 2.07초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1531, balanced accuracy 0.7483±0.1690, macro-F1 0.7365±0.1684, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/cv/attempt_b7e9ae47f6c9473d8c4121549ccb48f5/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/cv/attempt_b7e9ae47f6c9473d8c4121549ccb48f5/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/none_0/test/attempt_3c6173d7d93649b5b5da1558b3f2e24a/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/cv/attempt_54ce55559b454438a743116b26e180d3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/cv/attempt_54ce55559b454438a743116b26e180d3/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/test/attempt_b12b947d12a243c2b7cf8eaf42c9426d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/test/attempt_b12b947d12a243c2b7cf8eaf42c9426d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/cv/attempt_54ce55559b454438a743116b26e180d3`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/test/attempt_b12b947d12a243c2b7cf8eaf42c9426d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.66초, Test 2.28초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7233±0.1777, macro-F1 0.7103±0.1758, Failure recall 0.6667±0.3118.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7148, macro-F1 0.7163, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6875 | 0.6471 | 0.6667 | 17 |
| Success | 0.7500 | 0.7826 | 0.7660 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/cv/attempt_54ce55559b454438a743116b26e180d3/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/cv/attempt_54ce55559b454438a743116b26e180d3/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_1/test/attempt_b12b947d12a243c2b7cf8eaf42c9426d/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/cv/attempt_7d42e41f2f234282969a63edae6e8abd/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/cv/attempt_7d42e41f2f234282969a63edae6e8abd/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/test/attempt_4a0475ee070b4c72af2cb4dc8c2029f5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/test/attempt_4a0475ee070b4c72af2cb4dc8c2029f5/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/cv/attempt_7d42e41f2f234282969a63edae6e8abd`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/test/attempt_4a0475ee070b4c72af2cb4dc8c2029f5`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 11.78초, Test 2.33초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7233±0.1777, macro-F1 0.7103±0.1758, Failure recall 0.6667±0.3118.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7148, macro-F1 0.7163, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6875 | 0.6471 | 0.6667 | 17 |
| Success | 0.7500 | 0.7826 | 0.7660 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/cv/attempt_7d42e41f2f234282969a63edae6e8abd/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/cv/attempt_7d42e41f2f234282969a63edae6e8abd/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_3/test/attempt_4a0475ee070b4c72af2cb4dc8c2029f5/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/cv/attempt_46bf6b2999d9499fb91155faaecf60a9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/cv/attempt_46bf6b2999d9499fb91155faaecf60a9/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/test/attempt_9ddf32c9796746498d751f14c1a6e22d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/test/attempt_9ddf32c9796746498d751f14c1a6e22d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/cv/attempt_46bf6b2999d9499fb91155faaecf60a9`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/test/attempt_9ddf32c9796746498d751f14c1a6e22d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 12.34초, Test 2.42초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1531, balanced accuracy 0.7483±0.1690, macro-F1 0.7365±0.1684, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/cv/attempt_46bf6b2999d9499fb91155faaecf60a9/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/cv/attempt_46bf6b2999d9499fb91155faaecf60a9/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/jittering_5/test/attempt_9ddf32c9796746498d751f14c1a6e22d/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/cv/attempt_4aff5ac964c045a293c989743017b13d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/cv/attempt_4aff5ac964c045a293c989743017b13d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/test/attempt_7529405cebc7423a8b38d3b50e720980/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/test/attempt_7529405cebc7423a8b38d3b50e720980/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/cv/attempt_4aff5ac964c045a293c989743017b13d`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/test/attempt_7529405cebc7423a8b38d3b50e720980`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 10.01초, Test 2.43초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7233±0.1613, macro-F1 0.7070±0.1750, Failure recall 0.6167±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7072, macro-F1 0.7103, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7143 | 0.5882 | 0.6452 | 17 |
| Success | 0.7308 | 0.8261 | 0.7755 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/cv/attempt_4aff5ac964c045a293c989743017b13d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/cv/attempt_4aff5ac964c045a293c989743017b13d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_1/test/attempt_7529405cebc7423a8b38d3b50e720980/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/cv/attempt_230b31b9bfba40ca8bff1308492edb0c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/cv/attempt_230b31b9bfba40ca8bff1308492edb0c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/test/attempt_2e3e4eba06734033ab0db3fc034b3909/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/test/attempt_2e3e4eba06734033ab0db3fc034b3909/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/cv/attempt_230b31b9bfba40ca8bff1308492edb0c`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/test/attempt_2e3e4eba06734033ab0db3fc034b3909`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 13.27초, Test 2.38초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1425, balanced accuracy 0.8400±0.1399, macro-F1 0.8230±0.1443, Failure recall 0.8500±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8248, macro-F1 0.8222, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7778 | 0.8235 | 0.8000 | 17 |
| Success | 0.8636 | 0.8261 | 0.8444 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/cv/attempt_230b31b9bfba40ca8bff1308492edb0c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/cv/attempt_230b31b9bfba40ca8bff1308492edb0c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_3/test/attempt_2e3e4eba06734033ab0db3fc034b3909/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/cv/attempt_722e6201585b43cb8d37196958b3719d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/cv/attempt_722e6201585b43cb8d37196958b3719d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/test/attempt_b611aa0e28524e229ef6dd54ce6ef8ab/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/test/attempt_b611aa0e28524e229ef6dd54ce6ef8ab/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/cv/attempt_722e6201585b43cb8d37196958b3719d`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/test/attempt_b611aa0e28524e229ef6dd54ce6ef8ab`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 11.93초, Test 2.47초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1768, balanced accuracy 0.7700±0.1708, macro-F1 0.7349±0.1907, Failure recall 0.7500±0.3536.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/cv/attempt_722e6201585b43cb8d37196958b3719d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/cv/attempt_722e6201585b43cb8d37196958b3719d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/smooth_5/test/attempt_b611aa0e28524e229ef6dd54ce6ef8ab/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_98b9cbba08144324ad67c048ca6930b0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_98b9cbba08144324ad67c048ca6930b0/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/test/attempt_56dcb8bb3c074785ac774530cfbf112c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/test/attempt_56dcb8bb3c074785ac774530cfbf112c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_98b9cbba08144324ad67c048ca6930b0`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/test/attempt_56dcb8bb3c074785ac774530cfbf112c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.76초, Test 2.26초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7233±0.1777, macro-F1 0.7103±0.1758, Failure recall 0.6667±0.3118.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7148, macro-F1 0.7163, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6875 | 0.6471 | 0.6667 | 17 |
| Success | 0.7500 | 0.7826 | 0.7660 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.4667, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.2500 | 0.3333 | 4 |
| Success | 0.5000 | 0.7500 | 0.6000 | 4 |

동일 특징으로 기록한 증강 행 CV 12개, Test 3개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_98b9cbba08144324ad67c048ca6930b0/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_98b9cbba08144324ad67c048ca6930b0/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_1/test/attempt_56dcb8bb3c074785ac774530cfbf112c/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_9c61b441c81046f392e307deb67cdedd/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_9c61b441c81046f392e307deb67cdedd/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/test/attempt_03c6e61d3af6407db4855747b755fcd9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/test/attempt_03c6e61d3af6407db4855747b755fcd9/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_9c61b441c81046f392e307deb67cdedd`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/test/attempt_03c6e61d3af6407db4855747b755fcd9`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 11.76초, Test 2.38초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1896, balanced accuracy 0.6650±0.1948, macro-F1 0.6537±0.2034, Failure recall 0.5500±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.4667, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.2500 | 0.3333 | 4 |
| Success | 0.5000 | 0.7500 | 0.6000 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_9c61b441c81046f392e307deb67cdedd/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_9c61b441c81046f392e307deb67cdedd/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_3/test/attempt_03c6e61d3af6407db4855747b755fcd9/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_86a3f23c5165404fb5cbf2cb98dfc6dc/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_86a3f23c5165404fb5cbf2cb98dfc6dc/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/test/attempt_17384bcfbac2423a8450aff4d6a4005c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/test/attempt_17384bcfbac2423a8450aff4d6a4005c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_86a3f23c5165404fb5cbf2cb98dfc6dc`, Test `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/test/attempt_17384bcfbac2423a8450aff4d6a4005c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 11.80초, Test 2.57초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1896, balanced accuracy 0.6650±0.1948, macro-F1 0.6537±0.2034, Failure recall 0.5500±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.4667, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.2500 | 0.3333 | 4 |
| Success | 0.5000 | 0.7500 | 0.6000 | 4 |

동일 특징으로 기록한 증강 행 CV 52개, Test 13개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_86a3f23c5165404fb5cbf2cb98dfc6dc/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_86a3f23c5165404fb5cbf2cb98dfc6dc/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/logistic_regression_l2/local_time_warp_5/test/attempt_17384bcfbac2423a8450aff4d6a4005c/test_predictions.csv`.

### group3 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/cv/attempt_fca60f5b53e14153a28db9a8120a40fb/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/cv/attempt_fca60f5b53e14153a28db9a8120a40fb/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/test/attempt_e68440d286474f96b486e626d826ec1c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/test/attempt_e68440d286474f96b486e626d826ec1c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/cv/attempt_fca60f5b53e14153a28db9a8120a40fb`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/test/attempt_e68440d286474f96b486e626d826ec1c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.56초, Test 2.21초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1425, balanced accuracy 0.8017±0.1479, macro-F1 0.7840±0.1634, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7877, macro-F1 0.7917, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 0.7059 | 0.7500 | 17 |
| Success | 0.8000 | 0.8696 | 0.8333 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/cv/attempt_fca60f5b53e14153a28db9a8120a40fb/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/cv/attempt_fca60f5b53e14153a28db9a8120a40fb/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/none_0/test/attempt_e68440d286474f96b486e626d826ec1c/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/cv/attempt_fa75500b868349c0b0173cd51bbfd6c1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/cv/attempt_fa75500b868349c0b0173cd51bbfd6c1/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/test/attempt_eb2207d775d748949b1d54b7530d1159/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/test/attempt_eb2207d775d748949b1d54b7530d1159/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/cv/attempt_fa75500b868349c0b0173cd51bbfd6c1`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/test/attempt_eb2207d775d748949b1d54b7530d1159`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.88초, Test 2.17초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1425, balanced accuracy 0.8017±0.1479, macro-F1 0.7951±0.1457, Failure recall 0.7833±0.2173.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/cv/attempt_fa75500b868349c0b0173cd51bbfd6c1/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/cv/attempt_fa75500b868349c0b0173cd51bbfd6c1/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_1/test/attempt_eb2207d775d748949b1d54b7530d1159/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/cv/attempt_6b50eff69c134b609ee6304c6fc7e5e2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/cv/attempt_6b50eff69c134b609ee6304c6fc7e5e2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/test/attempt_5bf0cc74c8c341f9b0200b4e84952187/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/test/attempt_5bf0cc74c8c341f9b0200b4e84952187/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/cv/attempt_6b50eff69c134b609ee6304c6fc7e5e2`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/test/attempt_5bf0cc74c8c341f9b0200b4e84952187`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.41초, Test 2.33초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.8067±0.1230, macro-F1 0.7943±0.1151, Failure recall 0.7833±0.2173.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/cv/attempt_6b50eff69c134b609ee6304c6fc7e5e2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/cv/attempt_6b50eff69c134b609ee6304c6fc7e5e2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_3/test/attempt_5bf0cc74c8c341f9b0200b4e84952187/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/cv/attempt_c9ca9b801cd14b908f2887bf79a38f24/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/cv/attempt_c9ca9b801cd14b908f2887bf79a38f24/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/test/attempt_355ff3fd60ce48b3b1ee369e857c7ace/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/test/attempt_355ff3fd60ce48b3b1ee369e857c7ace/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/cv/attempt_c9ca9b801cd14b908f2887bf79a38f24`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/test/attempt_355ff3fd60ce48b3b1ee369e857c7ace`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.69초, Test 2.37초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8317±0.0830, macro-F1 0.8205±0.0722, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8248, macro-F1 0.8222, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7778 | 0.8235 | 0.8000 | 17 |
| Success | 0.8636 | 0.8261 | 0.8444 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/cv/attempt_c9ca9b801cd14b908f2887bf79a38f24/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/cv/attempt_c9ca9b801cd14b908f2887bf79a38f24/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/jittering_5/test/attempt_355ff3fd60ce48b3b1ee369e857c7ace/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/cv/attempt_1e4010700f0741bc91f1e5387a9f0cd8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/cv/attempt_1e4010700f0741bc91f1e5387a9f0cd8/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/test/attempt_7bc0b8701bf0488ba30138397d7bc817/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/test/attempt_7bc0b8701bf0488ba30138397d7bc817/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/cv/attempt_1e4010700f0741bc91f1e5387a9f0cd8`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/test/attempt_7bc0b8701bf0488ba30138397d7bc817`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.94초, Test 2.19초.
- Fold 평균±표본 표준편차 accuracy 0.8500±0.1046, balanced accuracy 0.8517±0.1109, macro-F1 0.8459±0.1085, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8500, balanced accuracy 0.8465, macro-F1 0.8465, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8235 | 0.8235 | 0.8235 | 17 |
| Success | 0.8696 | 0.8696 | 0.8696 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/cv/attempt_1e4010700f0741bc91f1e5387a9f0cd8/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/cv/attempt_1e4010700f0741bc91f1e5387a9f0cd8/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_1/test/attempt_7bc0b8701bf0488ba30138397d7bc817/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/cv/attempt_62b74894bd1b446abc5ee22df071aa57/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/cv/attempt_62b74894bd1b446abc5ee22df071aa57/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/test/attempt_adcdccd819c64b35afef74c06f4ea429/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/test/attempt_adcdccd819c64b35afef74c06f4ea429/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/cv/attempt_62b74894bd1b446abc5ee22df071aa57`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/test/attempt_adcdccd819c64b35afef74c06f4ea429`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.41초, Test 2.36초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8317±0.0830, macro-F1 0.8205±0.0722, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8248, macro-F1 0.8222, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7778 | 0.8235 | 0.8000 | 17 |
| Success | 0.8636 | 0.8261 | 0.8444 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/cv/attempt_62b74894bd1b446abc5ee22df071aa57/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/cv/attempt_62b74894bd1b446abc5ee22df071aa57/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_3/test/attempt_adcdccd819c64b35afef74c06f4ea429/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/cv/attempt_b4fd401e218d41a59292d7e90975f275/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/cv/attempt_b4fd401e218d41a59292d7e90975f275/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/test/attempt_177f3c00d99c44a29699898d5834e78d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/test/attempt_177f3c00d99c44a29699898d5834e78d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/cv/attempt_b4fd401e218d41a59292d7e90975f275`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/test/attempt_177f3c00d99c44a29699898d5834e78d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.06초, Test 2.43초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8317±0.0830, macro-F1 0.8205±0.0722, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8248, macro-F1 0.8222, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7778 | 0.8235 | 0.8000 | 17 |
| Success | 0.8636 | 0.8261 | 0.8444 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/cv/attempt_b4fd401e218d41a59292d7e90975f275/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/cv/attempt_b4fd401e218d41a59292d7e90975f275/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/smooth_5/test/attempt_177f3c00d99c44a29699898d5834e78d/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_13e4b1cb336e476c8be1a6b7f9896219/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_13e4b1cb336e476c8be1a6b7f9896219/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/test/attempt_35e62d97fc9b4293a725fb38ffde0537/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/test/attempt_35e62d97fc9b4293a725fb38ffde0537/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_13e4b1cb336e476c8be1a6b7f9896219`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/test/attempt_35e62d97fc9b4293a725fb38ffde0537`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.10초, Test 2.25초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1425, balanced accuracy 0.7933±0.1652, macro-F1 0.7873±0.1623, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.1000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 12개, Test 3개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_13e4b1cb336e476c8be1a6b7f9896219/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_13e4b1cb336e476c8be1a6b7f9896219/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/test/attempt_35e62d97fc9b4293a725fb38ffde0537/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/cv/attempt_6df1c4a6a28741e7aa46010990251ed1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/cv/attempt_6df1c4a6a28741e7aa46010990251ed1/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/test/attempt_1a93837175f54e62aa49fd6d309463a2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/test/attempt_1a93837175f54e62aa49fd6d309463a2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/cv/attempt_6df1c4a6a28741e7aa46010990251ed1`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/test/attempt_1a93837175f54e62aa49fd6d309463a2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.37초, Test 2.40초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1630, balanced accuracy 0.7683±0.1820, macro-F1 0.7611±0.1795, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.1000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/cv/attempt_6df1c4a6a28741e7aa46010990251ed1/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/cv/attempt_6df1c4a6a28741e7aa46010990251ed1/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_3/test/attempt_1a93837175f54e62aa49fd6d309463a2/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/cv/attempt_81beb50083df4a89a386d6e8d319010d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/cv/attempt_81beb50083df4a89a386d6e8d319010d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/test/attempt_8e019b0572fb443982bc23429a3ff419/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/test/attempt_8e019b0572fb443982bc23429a3ff419/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/cv/attempt_81beb50083df4a89a386d6e8d319010d`, Test `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/test/attempt_8e019b0572fb443982bc23429a3ff419`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.68초, Test 3.05초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1630, balanced accuracy 0.7683±0.1820, macro-F1 0.7611±0.1795, Failure recall 0.7167±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.1000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.5636, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.2500 | 0.4000 | 4 |
| Success | 0.5714 | 1.0000 | 0.7273 | 4 |

동일 특징으로 기록한 증강 행 CV 52개, Test 13개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/cv/attempt_81beb50083df4a89a386d6e8d319010d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/cv/attempt_81beb50083df4a89a386d6e8d319010d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_5/test/attempt_8e019b0572fb443982bc23429a3ff419/test_predictions.csv`.

## 실패, 재시도 및 누락

초기 개별 CV 시도 3건은 증강 특징이 원본과 동일해 중단됐습니다. 사용자 지시에 따라 같은 특징 벡터의 증강 복제본을 학습 행에 포함하도록 처리한 뒤 모든 해당 최종 조건은 완료됐습니다.
- group1 / logistic_regression_l2 / local_time_warp copies=1, 실패 로그 `outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_0e41998a353240dda1e16a79cab3aa87/experiment_log.md`. ValueError: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/raw/data1_sim/fail/episode_000001.csv: 증강 특징이 원본과 같습니다.
- group2 / rbf_svm / local_time_warp copies=1, 실패 로그 `outputs/data1/full_factorial/seed_42/group2/rbf_svm/local_time_warp_1/cv/attempt_326715e064ea48388218ccda3788a419/experiment_log.md`. ValueError: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/raw/data1_sim/fail/episode_000006.csv: 증강 특징이 원본과 같습니다.
- group3 / rbf_svm / local_time_warp copies=1, 실패 로그 `outputs/data1/full_factorial/seed_42/group3/rbf_svm/local_time_warp_1/cv/attempt_ca7d9f596fff425c9b3bf6dc38936bce/experiment_log.md`. ValueError: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/data/raw/data1_sim/fail/episode_000006.csv: 증강 특징이 원본과 같습니다.
완료 조건 60/60, CV 60/60, Test 60/60. 결과 파일 해시 및 저장 지표와 예측 재계산 결과의 일치 검증을 통과했습니다.

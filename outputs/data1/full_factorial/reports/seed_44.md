# Data1 전체 조합 실험 Seed 44

## 실험 설정과 분할

- Dataset Data1 변환본, Split Seed 44, label Failure=0, Success=1.
- Development 40개 (Failure 17, Success 23), Test 8개 (Failure 4, Success 4), Stratified 5-Fold CV.
- 분할 파일 `outputs/data1/full_factorial/splits/seed_44/` 아래 저장. Seed 42는 기존 `data/splits_data1_sim/` manifest를 사용했습니다.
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
| group1 | logistic_regression_l2 | none/0 | 0.7000 ± 0.1425 | 0.6817 ± 0.1854 | 0.6584 ± 0.2028 | 0.5333 ± 0.3613 | 0.7000 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | jittering/1 | 0.5500 ± 0.1118 | 0.5567 ± 0.1319 | 0.5111 ± 0.1482 | 0.5833 ± 0.3727 | 0.5500 | 0.5882 | 0.7500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | jittering/3 | 0.5500 ± 0.1118 | 0.5700 ± 0.0801 | 0.5267 ± 0.1097 | 0.6500 ± 0.2528 | 0.5500 | 0.6471 | 0.5000 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | jittering/5 | 0.5500 ± 0.1118 | 0.5700 ± 0.0801 | 0.5267 ± 0.1097 | 0.6500 ± 0.2528 | 0.5500 | 0.6471 | 0.2500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/1 | 0.5750 ± 0.1677 | 0.5767 ± 0.1854 | 0.5363 ± 0.1977 | 0.5333 ± 0.3613 | 0.5750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/3 | 0.5500 ± 0.1425 | 0.5517 ± 0.1633 | 0.5135 ± 0.1745 | 0.5333 ± 0.3613 | 0.5500 | 0.5294 | 0.6250 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/5 | 0.6000 ± 0.1369 | 0.6100 ± 0.1319 | 0.5834 ± 0.1400 | 0.6500 ± 0.2528 | 0.6000 | 0.6471 | 0.6250 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/1 | 0.6750 ± 0.1425 | 0.6617 ± 0.1839 | 0.6356 ± 0.1986 | 0.5333 ± 0.3613 | 0.6750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/3 | 0.6750 ± 0.1425 | 0.6617 ± 0.1839 | 0.6356 ± 0.1986 | 0.5333 ± 0.3613 | 0.6750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/5 | 0.6750 ± 0.1425 | 0.6617 ± 0.1839 | 0.6356 ± 0.1986 | 0.5333 ± 0.3613 | 0.6750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | none/0 | 0.7500 ± 0.1250 | 0.7217 ± 0.1609 | 0.6929 ± 0.2004 | 0.5333 ± 0.3613 | 0.7500 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | jittering/1 | 0.7000 ± 0.0685 | 0.6817 ± 0.1200 | 0.6441 ± 0.1542 | 0.5333 ± 0.3613 | 0.7000 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | jittering/3 | 0.6500 ± 0.1046 | 0.6367 ± 0.1261 | 0.5941 ± 0.1518 | 0.5333 ± 0.3613 | 0.6500 | 0.5294 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | jittering/5 | 0.6000 ± 0.1046 | 0.6050 ± 0.1585 | 0.5643 ± 0.1565 | 0.6500 ± 0.4183 | 0.6000 | 0.6471 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | smooth/1 | 0.6750 ± 0.0685 | 0.6617 ± 0.1175 | 0.6212 ± 0.1459 | 0.5333 ± 0.3613 | 0.6750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | smooth/3 | 0.6250 ± 0.0884 | 0.6217 ± 0.1063 | 0.5712 ± 0.1330 | 0.5333 ± 0.3613 | 0.6250 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | smooth/5 | 0.6000 ± 0.1369 | 0.6017 ± 0.1331 | 0.5476 ± 0.1666 | 0.5833 ± 0.3727 | 0.6000 | 0.5882 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | local_time_warp/1 | 0.6750 ± 0.1118 | 0.6567 ± 0.1221 | 0.6193 ± 0.1661 | 0.5333 ± 0.3613 | 0.6750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | local_time_warp/3 | 0.6500 ± 0.0559 | 0.6367 ± 0.0899 | 0.5950 ± 0.1276 | 0.5333 ± 0.3613 | 0.6500 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | local_time_warp/5 | 0.6750 ± 0.0685 | 0.6617 ± 0.1023 | 0.6179 ± 0.1424 | 0.5333 ± 0.3613 | 0.6750 | 0.5294 | 0.7500 | 0.5000 | 완료 |
| group2 | logistic_regression_l2 | none/0 | 0.7500 ± 0.1250 | 0.7617 ± 0.1083 | 0.7320 ± 0.1381 | 0.7333 ± 0.3084 | 0.7500 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | jittering/1 | 0.7500 ± 0.1250 | 0.7617 ± 0.1083 | 0.7320 ± 0.1381 | 0.7333 ± 0.3084 | 0.7500 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | jittering/3 | 0.7500 ± 0.1250 | 0.7617 ± 0.1083 | 0.7320 ± 0.1381 | 0.7333 ± 0.3084 | 0.7500 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | jittering/5 | 0.7750 ± 0.1369 | 0.7867 ± 0.1188 | 0.7567 ± 0.1524 | 0.7833 ± 0.3312 | 0.7750 | 0.7647 | 0.7500 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | smooth/1 | 0.7750 ± 0.1630 | 0.7817 ± 0.1437 | 0.7652 ± 0.1634 | 0.7333 ± 0.2528 | 0.7750 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | smooth/3 | 0.8000 ± 0.1425 | 0.8017 ± 0.1362 | 0.7914 ± 0.1434 | 0.7333 ± 0.2528 | 0.8000 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | smooth/5 | 0.8500 ± 0.1046 | 0.8517 ± 0.0947 | 0.8455 ± 0.1036 | 0.8333 ± 0.1559 | 0.8500 | 0.8235 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/1 | 0.7500 ± 0.1250 | 0.7617 ± 0.1083 | 0.7320 ± 0.1381 | 0.7333 ± 0.3084 | 0.7500 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/3 | 0.7500 ± 0.1250 | 0.7617 ± 0.1083 | 0.7320 ± 0.1381 | 0.7333 ± 0.3084 | 0.7500 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/5 | 0.7750 ± 0.1630 | 0.7817 ± 0.1437 | 0.7574 ± 0.1768 | 0.7333 ± 0.3084 | 0.7750 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group2 | rbf_svm | none/0 | 0.8000 ± 0.0685 | 0.7983 ± 0.0947 | 0.7825 ± 0.0893 | 0.7667 ± 0.2726 | 0.8000 | 0.7647 | 0.6250 | 0.5000 | 완료 |
| group2 | rbf_svm | jittering/1 | 0.8000 ± 0.0685 | 0.7983 ± 0.0947 | 0.7825 ± 0.0893 | 0.7667 ± 0.2726 | 0.8000 | 0.7647 | 0.6250 | 0.5000 | 완료 |
| group2 | rbf_svm | jittering/3 | 0.7500 ± 0.1531 | 0.7317 ± 0.1758 | 0.7259 ± 0.1692 | 0.6333 ± 0.2923 | 0.7500 | 0.6471 | 0.6250 | 0.5000 | 완료 |
| group2 | rbf_svm | jittering/5 | 0.7250 ± 0.1630 | 0.7067 ± 0.1814 | 0.6886 ± 0.1826 | 0.5833 ± 0.3819 | 0.7250 | 0.5882 | 0.6250 | 0.5000 | 완료 |
| group2 | rbf_svm | smooth/1 | 0.8000 ± 0.0685 | 0.7983 ± 0.0947 | 0.7825 ± 0.0893 | 0.7667 ± 0.2726 | 0.8000 | 0.7647 | 0.7500 | 0.5000 | 완료 |
| group2 | rbf_svm | smooth/3 | 0.7500 ± 0.0884 | 0.7533 ± 0.1038 | 0.7317 ± 0.0969 | 0.7667 ± 0.2726 | 0.7500 | 0.7647 | 0.7500 | 0.7500 | 완료 |
| group2 | rbf_svm | smooth/5 | 0.7750 ± 0.0559 | 0.7783 ± 0.0767 | 0.7546 ± 0.0746 | 0.8167 ± 0.2911 | 0.7750 | 0.8235 | 0.7500 | 0.5000 | 완료 |
| group2 | rbf_svm | local_time_warp/1 | 0.8250 ± 0.0685 | 0.8183 ± 0.1051 | 0.8071 ± 0.0949 | 0.7667 ± 0.2726 | 0.8250 | 0.7647 | 0.6250 | 0.5000 | 완료 |
| group2 | rbf_svm | local_time_warp/3 | 0.7250 ± 0.1046 | 0.7150 ± 0.1146 | 0.6911 ± 0.1193 | 0.6500 ± 0.3555 | 0.7250 | 0.6471 | 0.6250 | 0.5000 | 완료 |
| group2 | rbf_svm | local_time_warp/5 | 0.7500 ± 0.1250 | 0.7400 ± 0.1358 | 0.7191 ± 0.1452 | 0.6500 ± 0.3555 | 0.7500 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | none/0 | 0.7500 ± 0.1250 | 0.7667 ± 0.1174 | 0.7324 ± 0.1422 | 0.7833 ± 0.3312 | 0.7500 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | jittering/1 | 0.7500 ± 0.1250 | 0.7667 ± 0.1174 | 0.7324 ± 0.1422 | 0.7833 ± 0.3312 | 0.7500 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | jittering/3 | 0.7250 ± 0.1046 | 0.7467 ± 0.0955 | 0.7078 ± 0.1208 | 0.7833 ± 0.3312 | 0.7250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | jittering/5 | 0.7250 ± 0.1046 | 0.7467 ± 0.0955 | 0.7078 ± 0.1208 | 0.7833 ± 0.3312 | 0.7250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | smooth/1 | 0.7750 ± 0.1046 | 0.7867 ± 0.1116 | 0.7586 ± 0.1274 | 0.7833 ± 0.3312 | 0.7750 | 0.7647 | 0.8750 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | smooth/3 | 0.7750 ± 0.1046 | 0.7867 ± 0.1116 | 0.7586 ± 0.1274 | 0.7833 ± 0.3312 | 0.7750 | 0.7647 | 0.8750 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | smooth/5 | 0.8000 ± 0.0685 | 0.8117 ± 0.0740 | 0.7925 ± 0.0738 | 0.8333 ± 0.2357 | 0.8000 | 0.8235 | 0.8750 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/1 | 0.7500 ± 0.1250 | 0.7667 ± 0.1174 | 0.7324 ± 0.1422 | 0.7833 ± 0.3312 | 0.7500 | 0.7647 | 0.7500 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/3 | 0.7250 ± 0.1046 | 0.7467 ± 0.0955 | 0.7078 ± 0.1208 | 0.7833 ± 0.3312 | 0.7250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/5 | 0.7250 ± 0.1046 | 0.7467 ± 0.0955 | 0.7078 ± 0.1208 | 0.7833 ± 0.3312 | 0.7250 | 0.7647 | 0.8750 | 1.0000 | 완료 |
| group3 | rbf_svm | none/0 | 0.7500 ± 0.0884 | 0.7400 ± 0.1475 | 0.6982 ± 0.1840 | 0.6500 ± 0.4183 | 0.7500 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | jittering/1 | 0.7500 ± 0.0884 | 0.7400 ± 0.1475 | 0.6982 ± 0.1840 | 0.6500 ± 0.4183 | 0.7500 | 0.6471 | 0.7500 | 0.7500 | 완료 |
| group3 | rbf_svm | jittering/3 | 0.8000 ± 0.0685 | 0.7933 ± 0.1031 | 0.7759 ± 0.0928 | 0.7667 ± 0.3249 | 0.8000 | 0.7647 | 0.7500 | 0.7500 | 완료 |
| group3 | rbf_svm | jittering/5 | 0.8000 ± 0.0685 | 0.7933 ± 0.1031 | 0.7759 ± 0.0928 | 0.7667 ± 0.3249 | 0.8000 | 0.7647 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | smooth/1 | 0.7500 ± 0.0884 | 0.7400 ± 0.1475 | 0.6982 ± 0.1840 | 0.6500 ± 0.4183 | 0.7500 | 0.6471 | 1.0000 | 1.0000 | 완료 |
| group3 | rbf_svm | smooth/3 | 0.7750 ± 0.1046 | 0.7600 ± 0.1636 | 0.7195 ± 0.1998 | 0.7000 ± 0.4472 | 0.7750 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | smooth/5 | 0.7750 ± 0.1046 | 0.7600 ± 0.1636 | 0.7195 ± 0.1998 | 0.7000 ± 0.4472 | 0.7750 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group3 | rbf_svm | local_time_warp/1 | 0.7500 ± 0.0884 | 0.7400 ± 0.1475 | 0.6982 ± 0.1840 | 0.6500 ± 0.4183 | 0.7500 | 0.6471 | 0.7500 | 0.7500 | 완료 |
| group3 | rbf_svm | local_time_warp/3 | 0.7750 ± 0.1046 | 0.7650 ± 0.1597 | 0.7228 ± 0.2002 | 0.7000 ± 0.4472 | 0.7750 | 0.7059 | 0.7500 | 0.7500 | 완료 |
| group3 | rbf_svm | local_time_warp/5 | 0.7750 ± 0.1046 | 0.7650 ± 0.1597 | 0.7228 ± 0.2002 | 0.7000 ± 0.4472 | 0.7750 | 0.7059 | 0.7500 | 0.7500 | 완료 |

## 조건별 상세 결과

### group1 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/cv/attempt_e393fd6a91c6426caf02df8f68a0b25d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/cv/attempt_e393fd6a91c6426caf02df8f68a0b25d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/test/attempt_8550091e1d7b4566844cd78769fd5223/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/test/attempt_8550091e1d7b4566844cd78769fd5223/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/cv/attempt_e393fd6a91c6426caf02df8f68a0b25d`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/test/attempt_8550091e1d7b4566844cd78769fd5223`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 2.92초, Test 0.94초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1425, balanced accuracy 0.6817±0.1854, macro-F1 0.6584±0.2028, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6777, macro-F1 0.6800, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6923 | 0.5294 | 0.6000 | 17 |
| Success | 0.7037 | 0.8261 | 0.7600 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/cv/attempt_e393fd6a91c6426caf02df8f68a0b25d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/cv/attempt_e393fd6a91c6426caf02df8f68a0b25d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/none_0/test/attempt_8550091e1d7b4566844cd78769fd5223/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/cv/attempt_5cfa643122964c1ea0dc768667f71015/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/cv/attempt_5cfa643122964c1ea0dc768667f71015/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/test/attempt_09a07353b94e4d46bf103559a14d79d7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/test/attempt_09a07353b94e4d46bf103559a14d79d7/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/cv/attempt_5cfa643122964c1ea0dc768667f71015`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/test/attempt_09a07353b94e4d46bf103559a14d79d7`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.58초, Test 1.00초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.1118, balanced accuracy 0.5567±0.1319, macro-F1 0.5111±0.1482, Failure recall 0.5833±0.3727.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | — |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5550, macro-F1 0.5489, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [11, 12]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4762 | 0.5882 | 0.5263 | 17 |
| Success | 0.6316 | 0.5217 | 0.5714 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/cv/attempt_5cfa643122964c1ea0dc768667f71015/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/cv/attempt_5cfa643122964c1ea0dc768667f71015/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_1/test/attempt_09a07353b94e4d46bf103559a14d79d7/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/cv/attempt_1dbd7fa045b04826abfd321f33356ab6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/cv/attempt_1dbd7fa045b04826abfd321f33356ab6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/test/attempt_fd3a362185b541fdb9e658f1d22bae91/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/test/attempt_fd3a362185b541fdb9e658f1d22bae91/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/cv/attempt_1dbd7fa045b04826abfd321f33356ab6`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/test/attempt_fd3a362185b541fdb9e658f1d22bae91`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.72초, Test 1.13초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.1118, balanced accuracy 0.5700±0.0801, macro-F1 0.5267±0.1097, Failure recall 0.6500±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | — |
| 3 | 3/5 | 0.5000 | 0.6000 | 0.4667 | 1.0000 | 0.2000 | [[3, 0], [4, 1]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5627, macro-F1 0.5500, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [12, 11]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4783 | 0.6471 | 0.5500 | 17 |
| Success | 0.6471 | 0.4783 | 0.5500 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/cv/attempt_1dbd7fa045b04826abfd321f33356ab6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/cv/attempt_1dbd7fa045b04826abfd321f33356ab6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_3/test/attempt_fd3a362185b541fdb9e658f1d22bae91/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/cv/attempt_17bd6216bafd4e26ad43d24571742400/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/cv/attempt_17bd6216bafd4e26ad43d24571742400/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/test/attempt_dbd64bc1af5b47b1a47bfe47d3bee4a8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/test/attempt_dbd64bc1af5b47b1a47bfe47d3bee4a8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/cv/attempt_17bd6216bafd4e26ad43d24571742400`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/test/attempt_dbd64bc1af5b47b1a47bfe47d3bee4a8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.11초, Test 1.27초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.1118, balanced accuracy 0.5700±0.0801, macro-F1 0.5267±0.1097, Failure recall 0.6500±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | — |
| 3 | 3/5 | 0.5000 | 0.6000 | 0.4667 | 1.0000 | 0.2000 | [[3, 0], [4, 1]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5627, macro-F1 0.5500, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [12, 11]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4783 | 0.6471 | 0.5500 | 17 |
| Success | 0.6471 | 0.4783 | 0.5500 | 23 |

#### Test

Accuracy 0.2500, balanced accuracy 0.2500, macro-F1 0.2000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [4, 0]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.5000 | 0.4000 | 4 |
| Success | 0.0000 | 0.0000 | 0.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/cv/attempt_17bd6216bafd4e26ad43d24571742400/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/cv/attempt_17bd6216bafd4e26ad43d24571742400/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/jittering_5/test/attempt_dbd64bc1af5b47b1a47bfe47d3bee4a8/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/cv/attempt_22148d9fb6924fb380cdd5df36b15bc4/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/cv/attempt_22148d9fb6924fb380cdd5df36b15bc4/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/test/attempt_b58c4f151a54432780e8b10ded6ff3a3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/test/attempt_b58c4f151a54432780e8b10ded6ff3a3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/cv/attempt_22148d9fb6924fb380cdd5df36b15bc4`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/test/attempt_b58c4f151a54432780e8b10ded6ff3a3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.22초, Test 1.02초.
- Fold 평균±표본 표준편차 accuracy 0.5750±0.1677, balanced accuracy 0.5767±0.1854, macro-F1 0.5363±0.1977, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.5750, balanced accuracy 0.5691, macro-F1 0.5683, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5294 | 0.5143 | 17 |
| Success | 0.6364 | 0.6087 | 0.6222 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/cv/attempt_22148d9fb6924fb380cdd5df36b15bc4/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/cv/attempt_22148d9fb6924fb380cdd5df36b15bc4/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_1/test/attempt_b58c4f151a54432780e8b10ded6ff3a3/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/cv/attempt_3c6fb83d097c4598afc49b76b061d25a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/cv/attempt_3c6fb83d097c4598afc49b76b061d25a/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/test/attempt_1ea60daeb5c248d88afa475d106414da/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/test/attempt_1ea60daeb5c248d88afa475d106414da/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/cv/attempt_3c6fb83d097c4598afc49b76b061d25a`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/test/attempt_1ea60daeb5c248d88afa475d106414da`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.72초, Test 1.11초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.1425, balanced accuracy 0.5517±0.1633, macro-F1 0.5135±0.1745, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5473, macro-F1 0.5455, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [10, 13]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4737 | 0.5294 | 0.5000 | 17 |
| Success | 0.6190 | 0.5652 | 0.5909 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/cv/attempt_3c6fb83d097c4598afc49b76b061d25a/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/cv/attempt_3c6fb83d097c4598afc49b76b061d25a/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_3/test/attempt_1ea60daeb5c248d88afa475d106414da/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/cv/attempt_5124323a04f94fd29926d55cd8b9bc09/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/cv/attempt_5124323a04f94fd29926d55cd8b9bc09/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/test/attempt_b179a49359c049449273f588469fbc88/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/test/attempt_b179a49359c049449273f588469fbc88/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/cv/attempt_5124323a04f94fd29926d55cd8b9bc09`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/test/attempt_b179a49359c049449273f588469fbc88`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.08초, Test 1.20초.
- Fold 평균±표본 표준편차 accuracy 0.6000±0.1369, balanced accuracy 0.6100±0.1319, macro-F1 0.5834±0.1400, Failure recall 0.6500±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.6000, balanced accuracy 0.6061, macro-F1 0.5990, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [10, 13]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5238 | 0.6471 | 0.5789 | 17 |
| Success | 0.6842 | 0.5652 | 0.6190 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/cv/attempt_5124323a04f94fd29926d55cd8b9bc09/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/cv/attempt_5124323a04f94fd29926d55cd8b9bc09/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/smooth_5/test/attempt_b179a49359c049449273f588469fbc88/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c2786dccab2e470dbdfe47612c73d25a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c2786dccab2e470dbdfe47612c73d25a/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/test/attempt_0ea5fd8174b242dcbdd6bc61c4221a6e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/test/attempt_0ea5fd8174b242dcbdd6bc61c4221a6e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c2786dccab2e470dbdfe47612c73d25a`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/test/attempt_0ea5fd8174b242dcbdd6bc61c4221a6e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.22초, Test 0.99초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6617±0.1839, macro-F1 0.6356±0.1986, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 104개, Test 26개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c2786dccab2e470dbdfe47612c73d25a/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_c2786dccab2e470dbdfe47612c73d25a/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_1/test/attempt_0ea5fd8174b242dcbdd6bc61c4221a6e/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_73e97dd2adbf4d4ebcb3d419a3e3c07e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_73e97dd2adbf4d4ebcb3d419a3e3c07e/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/test/attempt_e476a27d3cc84e7fb38a33b34e188fec/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/test/attempt_e476a27d3cc84e7fb38a33b34e188fec/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_73e97dd2adbf4d4ebcb3d419a3e3c07e`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/test/attempt_e476a27d3cc84e7fb38a33b34e188fec`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.57초, Test 1.11초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6617±0.1839, macro-F1 0.6356±0.1986, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 332개, Test 83개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_73e97dd2adbf4d4ebcb3d419a3e3c07e/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_73e97dd2adbf4d4ebcb3d419a3e3c07e/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_3/test/attempt_e476a27d3cc84e7fb38a33b34e188fec/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_18d2fde3be5c46cea0fdd7808ae0f96b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_18d2fde3be5c46cea0fdd7808ae0f96b/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/test/attempt_e168e0c7dcb44d7c9e3146a25f14e4b8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/test/attempt_e168e0c7dcb44d7c9e3146a25f14e4b8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_18d2fde3be5c46cea0fdd7808ae0f96b`, Test `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/test/attempt_e168e0c7dcb44d7c9e3146a25f14e4b8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.07초, Test 1.25초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6617±0.1839, macro-F1 0.6356±0.1986, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 528개, Test 132개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_18d2fde3be5c46cea0fdd7808ae0f96b/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_18d2fde3be5c46cea0fdd7808ae0f96b/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/logistic_regression_l2/local_time_warp_5/test/attempt_e168e0c7dcb44d7c9e3146a25f14e4b8/test_predictions.csv`.

### group1 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/cv/attempt_e41186d8477d49768b51fa8ba74c5c6d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/cv/attempt_e41186d8477d49768b51fa8ba74c5c6d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/test/attempt_1f8d7251cd704f0f8e7716a5c140b999/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/test/attempt_1f8d7251cd704f0f8e7716a5c140b999/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/cv/attempt_e41186d8477d49768b51fa8ba74c5c6d`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/test/attempt_1f8d7251cd704f0f8e7716a5c140b999`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 2.97초, Test 0.95초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7217±0.1609, macro-F1 0.6929±0.2004, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7212, macro-F1 0.7253, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8182 | 0.5294 | 0.6429 | 17 |
| Success | 0.7241 | 0.9130 | 0.8077 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/cv/attempt_e41186d8477d49768b51fa8ba74c5c6d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/cv/attempt_e41186d8477d49768b51fa8ba74c5c6d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/none_0/test/attempt_1f8d7251cd704f0f8e7716a5c140b999/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/cv/attempt_a63a83c2fc1647af92add662b98d3d56/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/cv/attempt_a63a83c2fc1647af92add662b98d3d56/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/test/attempt_f891bc28de914ffdb31c34cffe39654b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/test/attempt_f891bc28de914ffdb31c34cffe39654b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/cv/attempt_a63a83c2fc1647af92add662b98d3d56`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/test/attempt_f891bc28de914ffdb31c34cffe39654b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.34초, Test 1.02초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.0685, balanced accuracy 0.6817±0.1200, macro-F1 0.6441±0.1542, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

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

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/cv/attempt_a63a83c2fc1647af92add662b98d3d56/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/cv/attempt_a63a83c2fc1647af92add662b98d3d56/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_1/test/attempt_f891bc28de914ffdb31c34cffe39654b/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/cv/attempt_e4d2a43f2cf04b35be2165aedd66bb5d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/cv/attempt_e4d2a43f2cf04b35be2165aedd66bb5d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/test/attempt_6db47d7968854b3e9fcd35d6e8523f71/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/test/attempt_6db47d7968854b3e9fcd35d6e8523f71/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/cv/attempt_e4d2a43f2cf04b35be2165aedd66bb5d`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/test/attempt_6db47d7968854b3e9fcd35d6e8523f71`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.69초, Test 1.07초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.1046, balanced accuracy 0.6367±0.1261, macro-F1 0.5941±0.1518, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6343, macro-F1 0.6354, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6000 | 0.5294 | 0.5625 | 17 |
| Success | 0.6800 | 0.7391 | 0.7083 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/cv/attempt_e4d2a43f2cf04b35be2165aedd66bb5d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/cv/attempt_e4d2a43f2cf04b35be2165aedd66bb5d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_3/test/attempt_6db47d7968854b3e9fcd35d6e8523f71/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/cv/attempt_63634d84c8394eb29dd7ac7b5669bb5d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/cv/attempt_63634d84c8394eb29dd7ac7b5669bb5d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/test/attempt_8f9f5dbdca52476ab2e89633950f254a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/test/attempt_8f9f5dbdca52476ab2e89633950f254a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/cv/attempt_63634d84c8394eb29dd7ac7b5669bb5d`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/test/attempt_8f9f5dbdca52476ab2e89633950f254a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.00초, Test 1.20초.
- Fold 평균±표본 표준편차 accuracy 0.6000±0.1046, balanced accuracy 0.6050±0.1585, macro-F1 0.5643±0.1565, Failure recall 0.6500±0.4183.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.6000, balanced accuracy 0.6061, macro-F1 0.5990, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [10, 13]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5238 | 0.6471 | 0.5789 | 17 |
| Success | 0.6842 | 0.5652 | 0.6190 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/cv/attempt_63634d84c8394eb29dd7ac7b5669bb5d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/cv/attempt_63634d84c8394eb29dd7ac7b5669bb5d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/jittering_5/test/attempt_8f9f5dbdca52476ab2e89633950f254a/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/cv/attempt_7225874b47204600899d1907c315564d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/cv/attempt_7225874b47204600899d1907c315564d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/test/attempt_5e534443f2304ae98a5c5db492bba2bd/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/test/attempt_5e534443f2304ae98a5c5db492bba2bd/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/cv/attempt_7225874b47204600899d1907c315564d`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/test/attempt_5e534443f2304ae98a5c5db492bba2bd`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.30초, Test 1.01초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.0685, balanced accuracy 0.6617±0.1175, macro-F1 0.6212±0.1459, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/cv/attempt_7225874b47204600899d1907c315564d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/cv/attempt_7225874b47204600899d1907c315564d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_1/test/attempt_5e534443f2304ae98a5c5db492bba2bd/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/cv/attempt_00d47336f97c4cfba00ebf2d2575925f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/cv/attempt_00d47336f97c4cfba00ebf2d2575925f/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/test/attempt_5421000af9444755af47bc17ab7ec852/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/test/attempt_5421000af9444755af47bc17ab7ec852/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/cv/attempt_00d47336f97c4cfba00ebf2d2575925f`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/test/attempt_5421000af9444755af47bc17ab7ec852`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.58초, Test 1.09초.
- Fold 평균±표본 표준편차 accuracy 0.6250±0.0884, balanced accuracy 0.6217±0.1063, macro-F1 0.5712±0.1330, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.5000 | 0.5333 | 0.5000 | 0.6667 | 0.4000 | [[2, 1], [3, 2]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.6250, balanced accuracy 0.6125, macro-F1 0.6132, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5625 | 0.5294 | 0.5455 | 17 |
| Success | 0.6667 | 0.6957 | 0.6809 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/cv/attempt_00d47336f97c4cfba00ebf2d2575925f/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/cv/attempt_00d47336f97c4cfba00ebf2d2575925f/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_3/test/attempt_5421000af9444755af47bc17ab7ec852/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/cv/attempt_1caa1f8c5c6d4b50b72a99899feb93bf/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/cv/attempt_1caa1f8c5c6d4b50b72a99899feb93bf/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/test/attempt_076e5977f890449f94f244b3ba2eca6e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/test/attempt_076e5977f890449f94f244b3ba2eca6e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/cv/attempt_1caa1f8c5c6d4b50b72a99899feb93bf`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/test/attempt_076e5977f890449f94f244b3ba2eca6e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.95초, Test 1.21초.
- Fold 평균±표본 표준편차 accuracy 0.6000±0.1369, balanced accuracy 0.6017±0.1331, macro-F1 0.5476±0.1666, Failure recall 0.5833±0.3727.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.3750 | 0.4333 | 0.3651 | 0.6667 | 0.2000 | [[2, 1], [4, 1]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.6000, balanced accuracy 0.5985, macro-F1 0.5960, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5263 | 0.5882 | 0.5556 | 17 |
| Success | 0.6667 | 0.6087 | 0.6364 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/cv/attempt_1caa1f8c5c6d4b50b72a99899feb93bf/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/cv/attempt_1caa1f8c5c6d4b50b72a99899feb93bf/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/smooth_5/test/attempt_076e5977f890449f94f244b3ba2eca6e/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/cv/attempt_5e4df46a39f94655af9f805e3fb9d4a1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/cv/attempt_5e4df46a39f94655af9f805e3fb9d4a1/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/test/attempt_4e46283907a74dfc94f94b8f4666b7fc/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/test/attempt_4e46283907a74dfc94f94b8f4666b7fc/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/cv/attempt_5e4df46a39f94655af9f805e3fb9d4a1`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/test/attempt_4e46283907a74dfc94f94b8f4666b7fc`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.34초, Test 0.97초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1118, balanced accuracy 0.6567±0.1221, macro-F1 0.6193±0.1661, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 104개, Test 26개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/cv/attempt_5e4df46a39f94655af9f805e3fb9d4a1/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/cv/attempt_5e4df46a39f94655af9f805e3fb9d4a1/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_1/test/attempt_4e46283907a74dfc94f94b8f4666b7fc/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/cv/attempt_e8e77ba3f88347bdb6e71b479d143b53/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/cv/attempt_e8e77ba3f88347bdb6e71b479d143b53/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/test/attempt_cbc99dab1ba146c0a4b86dbb296e6ba2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/test/attempt_cbc99dab1ba146c0a4b86dbb296e6ba2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/cv/attempt_e8e77ba3f88347bdb6e71b479d143b53`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/test/attempt_cbc99dab1ba146c0a4b86dbb296e6ba2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.54초, Test 1.12초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.0559, balanced accuracy 0.6367±0.0899, macro-F1 0.5950±0.1276, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6343, macro-F1 0.6354, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6000 | 0.5294 | 0.5625 | 17 |
| Success | 0.6800 | 0.7391 | 0.7083 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 332개, Test 83개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/cv/attempt_e8e77ba3f88347bdb6e71b479d143b53/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/cv/attempt_e8e77ba3f88347bdb6e71b479d143b53/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/test/attempt_cbc99dab1ba146c0a4b86dbb296e6ba2/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/cv/attempt_8d5bb8897e754c43ba5015c46f641ab6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/cv/attempt_8d5bb8897e754c43ba5015c46f641ab6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/test/attempt_67547ec36ec243cdb53a7b0b497d9dd0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/test/attempt_67547ec36ec243cdb53a7b0b497d9dd0/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/cv/attempt_8d5bb8897e754c43ba5015c46f641ab6`, Test `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/test/attempt_67547ec36ec243cdb53a7b0b497d9dd0`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.90초, Test 1.22초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.0685, balanced accuracy 0.6617±0.1023, macro-F1 0.6179±0.1424, Failure recall 0.5333±0.3613.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6560, macro-F1 0.6577, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6429 | 0.5294 | 0.5806 | 17 |
| Success | 0.6923 | 0.7826 | 0.7347 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 528개, Test 132개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/cv/attempt_8d5bb8897e754c43ba5015c46f641ab6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/cv/attempt_8d5bb8897e754c43ba5015c46f641ab6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_5/test/attempt_67547ec36ec243cdb53a7b0b497d9dd0/test_predictions.csv`.

### group2 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/cv/attempt_0febf5e427d1403ba0ebe78af12b8906/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/cv/attempt_0febf5e427d1403ba0ebe78af12b8906/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/test/attempt_a09a88e470ef47bd9cb7152e70022e20/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/test/attempt_a09a88e470ef47bd9cb7152e70022e20/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/cv/attempt_0febf5e427d1403ba0ebe78af12b8906`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/test/attempt_a09a88e470ef47bd9cb7152e70022e20`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.46초, Test 1.55초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7617±0.1083, macro-F1 0.7320±0.1381, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/cv/attempt_0febf5e427d1403ba0ebe78af12b8906/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/cv/attempt_0febf5e427d1403ba0ebe78af12b8906/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/none_0/test/attempt_a09a88e470ef47bd9cb7152e70022e20/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/cv/attempt_951f138b80004a30835b09e019c38e90/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/cv/attempt_951f138b80004a30835b09e019c38e90/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/test/attempt_d8d8b0a8453e46719a3f51d0136b1c53/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/test/attempt_d8d8b0a8453e46719a3f51d0136b1c53/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/cv/attempt_951f138b80004a30835b09e019c38e90`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/test/attempt_d8d8b0a8453e46719a3f51d0136b1c53`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.78초, Test 1.56초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7617±0.1083, macro-F1 0.7320±0.1381, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/cv/attempt_951f138b80004a30835b09e019c38e90/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/cv/attempt_951f138b80004a30835b09e019c38e90/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_1/test/attempt_d8d8b0a8453e46719a3f51d0136b1c53/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/cv/attempt_f2774b4a0e334434b7467b0f3b2d90ca/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/cv/attempt_f2774b4a0e334434b7467b0f3b2d90ca/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/test/attempt_432d49a4bb3f417f9f2d9e478c3cd5ed/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/test/attempt_432d49a4bb3f417f9f2d9e478c3cd5ed/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/cv/attempt_f2774b4a0e334434b7467b0f3b2d90ca`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/test/attempt_432d49a4bb3f417f9f2d9e478c3cd5ed`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.25초, Test 1.73초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7617±0.1083, macro-F1 0.7320±0.1381, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/cv/attempt_f2774b4a0e334434b7467b0f3b2d90ca/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/cv/attempt_f2774b4a0e334434b7467b0f3b2d90ca/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_3/test/attempt_432d49a4bb3f417f9f2d9e478c3cd5ed/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/cv/attempt_65403b467732486c8916d349e2fd1f4b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/cv/attempt_65403b467732486c8916d349e2fd1f4b/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/test/attempt_1de01156492048309df711ecebc7cf84/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/test/attempt_1de01156492048309df711ecebc7cf84/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/cv/attempt_65403b467732486c8916d349e2fd1f4b`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/test/attempt_1de01156492048309df711ecebc7cf84`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.84초, Test 1.78초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1369, balanced accuracy 0.7867±0.1188, macro-F1 0.7567±0.1524, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7737, macro-F1 0.7714, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7222 | 0.7647 | 0.7429 | 17 |
| Success | 0.8182 | 0.7826 | 0.8000 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/cv/attempt_65403b467732486c8916d349e2fd1f4b/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/cv/attempt_65403b467732486c8916d349e2fd1f4b/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/jittering_5/test/attempt_1de01156492048309df711ecebc7cf84/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/cv/attempt_114bec1d1d334d139c9abe9f71e1f6d2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/cv/attempt_114bec1d1d334d139c9abe9f71e1f6d2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/test/attempt_86db27f7b14348f79313806106f64c67/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/test/attempt_86db27f7b14348f79313806106f64c67/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/cv/attempt_114bec1d1d334d139c9abe9f71e1f6d2`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/test/attempt_86db27f7b14348f79313806106f64c67`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.70초, Test 1.57초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1630, balanced accuracy 0.7817±0.1437, macro-F1 0.7652±0.1634, Failure recall 0.7333±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/cv/attempt_114bec1d1d334d139c9abe9f71e1f6d2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/cv/attempt_114bec1d1d334d139c9abe9f71e1f6d2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_1/test/attempt_86db27f7b14348f79313806106f64c67/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/cv/attempt_0c87facce1d04cdeafdfee3961df0599/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/cv/attempt_0c87facce1d04cdeafdfee3961df0599/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/test/attempt_3d8fd385b100400c9a428df55622761e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/test/attempt_3d8fd385b100400c9a428df55622761e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/cv/attempt_0c87facce1d04cdeafdfee3961df0599`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/test/attempt_3d8fd385b100400c9a428df55622761e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.17초, Test 1.73초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1425, balanced accuracy 0.8017±0.1362, macro-F1 0.7914±0.1434, Failure recall 0.7333±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7877, macro-F1 0.7917, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 0.7059 | 0.7500 | 17 |
| Success | 0.8000 | 0.8696 | 0.8333 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/cv/attempt_0c87facce1d04cdeafdfee3961df0599/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/cv/attempt_0c87facce1d04cdeafdfee3961df0599/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_3/test/attempt_3d8fd385b100400c9a428df55622761e/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/cv/attempt_9878a6f278d44fa0942d8b39989401d1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/cv/attempt_9878a6f278d44fa0942d8b39989401d1/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/test/attempt_5263b9b3c02e4f108d115c996f0b2200/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/test/attempt_5263b9b3c02e4f108d115c996f0b2200/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/cv/attempt_9878a6f278d44fa0942d8b39989401d1`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/test/attempt_5263b9b3c02e4f108d115c996f0b2200`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.56초, Test 1.82초.
- Fold 평균±표본 표준편차 accuracy 0.8500±0.1046, balanced accuracy 0.8517±0.0947, macro-F1 0.8455±0.1036, Failure recall 0.8333±0.1559.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | — |

#### OOF

Accuracy 0.8500, balanced accuracy 0.8465, macro-F1 0.8465, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8235 | 0.8235 | 0.8235 | 17 |
| Success | 0.8696 | 0.8696 | 0.8696 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/cv/attempt_9878a6f278d44fa0942d8b39989401d1/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/cv/attempt_9878a6f278d44fa0942d8b39989401d1/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/smooth_5/test/attempt_5263b9b3c02e4f108d115c996f0b2200/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_0def1e60e9c14119ad57476f99fcdeca/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_0def1e60e9c14119ad57476f99fcdeca/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/test/attempt_dd86b5324a6147759b9bd6f28dbabb07/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/test/attempt_dd86b5324a6147759b9bd6f28dbabb07/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_0def1e60e9c14119ad57476f99fcdeca`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/test/attempt_dd86b5324a6147759b9bd6f28dbabb07`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.73초, Test 1.57초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7617±0.1083, macro-F1 0.7320±0.1381, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_0def1e60e9c14119ad57476f99fcdeca/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_0def1e60e9c14119ad57476f99fcdeca/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_1/test/attempt_dd86b5324a6147759b9bd6f28dbabb07/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_427a4f8449e445c287856465365c99ba/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_427a4f8449e445c287856465365c99ba/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/test/attempt_2547302dd27d4dad838bf4243c7f6cdc/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/test/attempt_2547302dd27d4dad838bf4243c7f6cdc/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_427a4f8449e445c287856465365c99ba`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/test/attempt_2547302dd27d4dad838bf4243c7f6cdc`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.13초, Test 1.74초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7617±0.1083, macro-F1 0.7320±0.1381, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7442, macro-F1 0.7442, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7059 | 0.7059 | 0.7059 | 17 |
| Success | 0.7826 | 0.7826 | 0.7826 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 96개, Test 24개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_427a4f8449e445c287856465365c99ba/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_427a4f8449e445c287856465365c99ba/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_3/test/attempt_2547302dd27d4dad838bf4243c7f6cdc/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_2ca98f1537fe4c33af33d24002a6c72b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_2ca98f1537fe4c33af33d24002a6c72b/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/test/attempt_ea352768b7164d85a232d98b0712afef/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/test/attempt_ea352768b7164d85a232d98b0712afef/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_2ca98f1537fe4c33af33d24002a6c72b`, Test `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/test/attempt_ea352768b7164d85a232d98b0712afef`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.53초, Test 1.83초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1630, balanced accuracy 0.7817±0.1437, macro-F1 0.7574±0.1768, Failure recall 0.7333±0.3084.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 172개, Test 43개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_2ca98f1537fe4c33af33d24002a6c72b/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_2ca98f1537fe4c33af33d24002a6c72b/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/logistic_regression_l2/local_time_warp_5/test/attempt_ea352768b7164d85a232d98b0712afef/test_predictions.csv`.

### group2 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/cv/attempt_5ae3926cacec4c38bea64614bfde1356/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/cv/attempt_5ae3926cacec4c38bea64614bfde1356/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/test/attempt_4069ed5db8d140c7972de223f18220c7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/test/attempt_4069ed5db8d140c7972de223f18220c7/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/cv/attempt_5ae3926cacec4c38bea64614bfde1356`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/test/attempt_4069ed5db8d140c7972de223f18220c7`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.34초, Test 1.47초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.0685, balanced accuracy 0.7983±0.0947, macro-F1 0.7825±0.0893, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/cv/attempt_5ae3926cacec4c38bea64614bfde1356/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/cv/attempt_5ae3926cacec4c38bea64614bfde1356/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/none_0/test/attempt_4069ed5db8d140c7972de223f18220c7/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/cv/attempt_ca2c72e3798047b5bd74ffc817e2b455/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/cv/attempt_ca2c72e3798047b5bd74ffc817e2b455/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/test/attempt_2ae0ba04c38b4130b9f9b87ed085f6f5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/test/attempt_2ae0ba04c38b4130b9f9b87ed085f6f5/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/cv/attempt_ca2c72e3798047b5bd74ffc817e2b455`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/test/attempt_2ae0ba04c38b4130b9f9b87ed085f6f5`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.69초, Test 1.63초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.0685, balanced accuracy 0.7983±0.0947, macro-F1 0.7825±0.0893, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/cv/attempt_ca2c72e3798047b5bd74ffc817e2b455/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/cv/attempt_ca2c72e3798047b5bd74ffc817e2b455/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_1/test/attempt_2ae0ba04c38b4130b9f9b87ed085f6f5/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/cv/attempt_0ab7788bd95248be9424dbd839658460/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/cv/attempt_0ab7788bd95248be9424dbd839658460/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/test/attempt_5798d858103847348547a9d6ed66b95c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/test/attempt_5798d858103847348547a9d6ed66b95c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/cv/attempt_0ab7788bd95248be9424dbd839658460`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/test/attempt_5798d858103847348547a9d6ed66b95c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.15초, Test 1.69초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1531, balanced accuracy 0.7317±0.1758, macro-F1 0.7259±0.1692, Failure recall 0.6333±0.2923.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.5000 | 0.4667 | 0.4667 | 0.3333 | 0.6000 | [[1, 2], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/cv/attempt_0ab7788bd95248be9424dbd839658460/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/cv/attempt_0ab7788bd95248be9424dbd839658460/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_3/test/attempt_5798d858103847348547a9d6ed66b95c/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/cv/attempt_014c774de14746579383fc050e449222/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/cv/attempt_014c774de14746579383fc050e449222/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/test/attempt_cae57c76f60c42c1897ae8a2e2ebe98a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/test/attempt_cae57c76f60c42c1897ae8a2e2ebe98a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/cv/attempt_014c774de14746579383fc050e449222`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/test/attempt_cae57c76f60c42c1897ae8a2e2ebe98a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.50초, Test 1.77초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7067±0.1814, macro-F1 0.6886±0.1826, Failure recall 0.5833±0.3819.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.5000 | 0.4667 | 0.4667 | 0.3333 | 0.6000 | [[1, 2], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7072, macro-F1 0.7103, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7143 | 0.5882 | 0.6452 | 17 |
| Success | 0.7308 | 0.8261 | 0.7755 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/cv/attempt_014c774de14746579383fc050e449222/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/cv/attempt_014c774de14746579383fc050e449222/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/jittering_5/test/attempt_cae57c76f60c42c1897ae8a2e2ebe98a/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/cv/attempt_44b105bb5a9b44e79892c54363a22510/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/cv/attempt_44b105bb5a9b44e79892c54363a22510/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/test/attempt_243f53c3990348de9634a9bb80cae33d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/test/attempt_243f53c3990348de9634a9bb80cae33d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/cv/attempt_44b105bb5a9b44e79892c54363a22510`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/test/attempt_243f53c3990348de9634a9bb80cae33d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.80초, Test 1.58초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.0685, balanced accuracy 0.7983±0.0947, macro-F1 0.7825±0.0893, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/cv/attempt_44b105bb5a9b44e79892c54363a22510/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/cv/attempt_44b105bb5a9b44e79892c54363a22510/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_1/test/attempt_243f53c3990348de9634a9bb80cae33d/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/cv/attempt_b7d3f8112cb145b28ce8102f74fccaa5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/cv/attempt_b7d3f8112cb145b28ce8102f74fccaa5/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/test/attempt_5e4138c0359241299aa60299bfd8040f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/test/attempt_5e4138c0359241299aa60299bfd8040f/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/cv/attempt_b7d3f8112cb145b28ce8102f74fccaa5`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/test/attempt_5e4138c0359241299aa60299bfd8040f`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.01초, Test 1.71초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7533±0.1038, macro-F1 0.7317±0.0969, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/cv/attempt_b7d3f8112cb145b28ce8102f74fccaa5/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/cv/attempt_b7d3f8112cb145b28ce8102f74fccaa5/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_3/test/attempt_5e4138c0359241299aa60299bfd8040f/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/cv/attempt_c6c7e123721b42d49f192544e48882b3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/cv/attempt_c6c7e123721b42d49f192544e48882b3/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/test/attempt_0e6d1f07643645ef8991f1a78f520579/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/test/attempt_0e6d1f07643645ef8991f1a78f520579/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/cv/attempt_c6c7e123721b42d49f192544e48882b3`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/test/attempt_0e6d1f07643645ef8991f1a78f520579`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.54초, Test 1.79초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.0559, balanced accuracy 0.7783±0.0767, macro-F1 0.7546±0.0746, Failure recall 0.8167±0.2911.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7813, macro-F1 0.7737, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7000 | 0.8235 | 0.7568 | 17 |
| Success | 0.8500 | 0.7391 | 0.7907 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/cv/attempt_c6c7e123721b42d49f192544e48882b3/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/cv/attempt_c6c7e123721b42d49f192544e48882b3/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/test/attempt_0e6d1f07643645ef8991f1a78f520579/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/cv/attempt_ff335901633e452ab385fe91e1a177e8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/cv/attempt_ff335901633e452ab385fe91e1a177e8/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/test/attempt_53d5e3959eab427a85d11816f9398463/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/test/attempt_53d5e3959eab427a85d11816f9398463/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/cv/attempt_ff335901633e452ab385fe91e1a177e8`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/test/attempt_53d5e3959eab427a85d11816f9398463`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.58초, Test 1.65초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8183±0.1051, macro-F1 0.8071±0.0949, Failure recall 0.7667±0.2726.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8171, macro-F1 0.8195, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8125 | 0.7647 | 0.7879 | 17 |
| Success | 0.8333 | 0.8696 | 0.8511 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/cv/attempt_ff335901633e452ab385fe91e1a177e8/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/cv/attempt_ff335901633e452ab385fe91e1a177e8/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/test/attempt_53d5e3959eab427a85d11816f9398463/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/cv/attempt_881469b647324201a2dbae6437a938f6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/cv/attempt_881469b647324201a2dbae6437a938f6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/test/attempt_1eddb5c5f74447b59d102f42fa1ae148/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/test/attempt_1eddb5c5f74447b59d102f42fa1ae148/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/cv/attempt_881469b647324201a2dbae6437a938f6`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/test/attempt_1eddb5c5f74447b59d102f42fa1ae148`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.00초, Test 1.70초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1046, balanced accuracy 0.7150±0.1146, macro-F1 0.6911±0.1193, Failure recall 0.6500±0.3555.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7148, macro-F1 0.7163, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6875 | 0.6471 | 0.6667 | 17 |
| Success | 0.7500 | 0.7826 | 0.7660 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 96개, Test 24개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/cv/attempt_881469b647324201a2dbae6437a938f6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/cv/attempt_881469b647324201a2dbae6437a938f6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_3/test/attempt_1eddb5c5f74447b59d102f42fa1ae148/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/cv/attempt_6b46e9c327ad4d889a2e6988456f53ad/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/cv/attempt_6b46e9c327ad4d889a2e6988456f53ad/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/test/attempt_02e6151ae352435cb0947db6203b097e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/test/attempt_02e6151ae352435cb0947db6203b097e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/cv/attempt_6b46e9c327ad4d889a2e6988456f53ad`, Test `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/test/attempt_02e6151ae352435cb0947db6203b097e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.57초, Test 1.77초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7400±0.1358, macro-F1 0.7191±0.1452, Failure recall 0.6500±0.3555.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.2000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 172개, Test 43개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/cv/attempt_6b46e9c327ad4d889a2e6988456f53ad/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/cv/attempt_6b46e9c327ad4d889a2e6988456f53ad/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_5/test/attempt_02e6151ae352435cb0947db6203b097e/test_predictions.csv`.

### group3 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/cv/attempt_437ef40494554b978abd18cfd725a0af/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/cv/attempt_437ef40494554b978abd18cfd725a0af/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/test/attempt_a324fe0f5f58490688438cd3ad256c19/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/test/attempt_a324fe0f5f58490688438cd3ad256c19/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/cv/attempt_437ef40494554b978abd18cfd725a0af`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/test/attempt_a324fe0f5f58490688438cd3ad256c19`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.51초, Test 2.01초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7667±0.1174, macro-F1 0.7324±0.1422, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/cv/attempt_437ef40494554b978abd18cfd725a0af/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/cv/attempt_437ef40494554b978abd18cfd725a0af/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/none_0/test/attempt_a324fe0f5f58490688438cd3ad256c19/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/cv/attempt_767ae31006bf4b6c9a2452c46548f5bc/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/cv/attempt_767ae31006bf4b6c9a2452c46548f5bc/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/test/attempt_0a8aa10408cd41929a3f6db654f34060/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/test/attempt_0a8aa10408cd41929a3f6db654f34060/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/cv/attempt_767ae31006bf4b6c9a2452c46548f5bc`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/test/attempt_0a8aa10408cd41929a3f6db654f34060`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.18초, Test 2.08초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7667±0.1174, macro-F1 0.7324±0.1422, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/cv/attempt_767ae31006bf4b6c9a2452c46548f5bc/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/cv/attempt_767ae31006bf4b6c9a2452c46548f5bc/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_1/test/attempt_0a8aa10408cd41929a3f6db654f34060/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/cv/attempt_748dfd5e829c4508af01a6573dd5b9fd/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/cv/attempt_748dfd5e829c4508af01a6573dd5b9fd/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/test/attempt_251b58fe5c9a4f8a93a9eb3f2542d35b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/test/attempt_251b58fe5c9a4f8a93a9eb3f2542d35b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/cv/attempt_748dfd5e829c4508af01a6573dd5b9fd`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/test/attempt_251b58fe5c9a4f8a93a9eb3f2542d35b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.61초, Test 2.26초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1046, balanced accuracy 0.7467±0.0955, macro-F1 0.7078±0.1208, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7302, macro-F1 0.7234, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6500 | 0.7647 | 0.7027 | 17 |
| Success | 0.8000 | 0.6957 | 0.7442 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/cv/attempt_748dfd5e829c4508af01a6573dd5b9fd/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/cv/attempt_748dfd5e829c4508af01a6573dd5b9fd/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_3/test/attempt_251b58fe5c9a4f8a93a9eb3f2542d35b/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/cv/attempt_9ce2c0bb9a9c42e093c95ff72ddf31df/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/cv/attempt_9ce2c0bb9a9c42e093c95ff72ddf31df/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/test/attempt_4e0c9d6275fb45fab94bd0f5ebd3dff7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/test/attempt_4e0c9d6275fb45fab94bd0f5ebd3dff7/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/cv/attempt_9ce2c0bb9a9c42e093c95ff72ddf31df`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/test/attempt_4e0c9d6275fb45fab94bd0f5ebd3dff7`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.48초, Test 2.30초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1046, balanced accuracy 0.7467±0.0955, macro-F1 0.7078±0.1208, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7302, macro-F1 0.7234, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6500 | 0.7647 | 0.7027 | 17 |
| Success | 0.8000 | 0.6957 | 0.7442 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/cv/attempt_9ce2c0bb9a9c42e093c95ff72ddf31df/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/cv/attempt_9ce2c0bb9a9c42e093c95ff72ddf31df/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/jittering_5/test/attempt_4e0c9d6275fb45fab94bd0f5ebd3dff7/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/cv/attempt_2d670e1b87fd411fa61fab9417577c61/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/cv/attempt_2d670e1b87fd411fa61fab9417577c61/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/test/attempt_e7c117697a43400996e57f4b2ca4c39a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/test/attempt_e7c117697a43400996e57f4b2ca4c39a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/cv/attempt_2d670e1b87fd411fa61fab9417577c61`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/test/attempt_e7c117697a43400996e57f4b2ca4c39a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.14초, Test 2.17초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7867±0.1116, macro-F1 0.7586±0.1274, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7737, macro-F1 0.7714, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7222 | 0.7647 | 0.7429 | 17 |
| Success | 0.8182 | 0.7826 | 0.8000 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/cv/attempt_2d670e1b87fd411fa61fab9417577c61/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/cv/attempt_2d670e1b87fd411fa61fab9417577c61/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_1/test/attempt_e7c117697a43400996e57f4b2ca4c39a/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/cv/attempt_f938e1c0c54d48a6ad52680f98853692/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/cv/attempt_f938e1c0c54d48a6ad52680f98853692/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/test/attempt_6a0b2faae496455ba706c962a6184796/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/test/attempt_6a0b2faae496455ba706c962a6184796/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/cv/attempt_f938e1c0c54d48a6ad52680f98853692`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/test/attempt_6a0b2faae496455ba706c962a6184796`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.14초, Test 2.27초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7867±0.1116, macro-F1 0.7586±0.1274, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7737, macro-F1 0.7714, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7222 | 0.7647 | 0.7429 | 17 |
| Success | 0.8182 | 0.7826 | 0.8000 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/cv/attempt_f938e1c0c54d48a6ad52680f98853692/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/cv/attempt_f938e1c0c54d48a6ad52680f98853692/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_3/test/attempt_6a0b2faae496455ba706c962a6184796/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/cv/attempt_5b1794223d0c49108e11b8f64cca2e25/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/cv/attempt_5b1794223d0c49108e11b8f64cca2e25/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/test/attempt_7c9a70d75e594e4cac89080c925f46d2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/test/attempt_7c9a70d75e594e4cac89080c925f46d2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/cv/attempt_5b1794223d0c49108e11b8f64cca2e25`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/test/attempt_7c9a70d75e594e4cac89080c925f46d2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.99초, Test 2.29초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.0685, balanced accuracy 0.8117±0.0740, macro-F1 0.7925±0.0738, Failure recall 0.8333±0.2357.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.8031, macro-F1 0.7980, Failure recall 0.8235.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[14, 3], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7368 | 0.8235 | 0.7778 | 17 |
| Success | 0.8571 | 0.7826 | 0.8182 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/cv/attempt_5b1794223d0c49108e11b8f64cca2e25/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/cv/attempt_5b1794223d0c49108e11b8f64cca2e25/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/smooth_5/test/attempt_7c9a70d75e594e4cac89080c925f46d2/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_37a924d67c7240ab8b81b28564432bd8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_37a924d67c7240ab8b81b28564432bd8/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/test/attempt_d20ef0a1692843e49ff54a658b729049/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/test/attempt_d20ef0a1692843e49ff54a658b729049/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_37a924d67c7240ab8b81b28564432bd8`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/test/attempt_d20ef0a1692843e49ff54a658b729049`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.02초, Test 2.14초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7667±0.1174, macro-F1 0.7324±0.1422, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 16개, Test 4개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_37a924d67c7240ab8b81b28564432bd8/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_37a924d67c7240ab8b81b28564432bd8/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_1/test/attempt_d20ef0a1692843e49ff54a658b729049/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_005c02f7d9554132b5a21f5d85370cd0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_005c02f7d9554132b5a21f5d85370cd0/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/test/attempt_2c193c9cbe544dacb165721358d2999c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/test/attempt_2c193c9cbe544dacb165721358d2999c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_005c02f7d9554132b5a21f5d85370cd0`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/test/attempt_2c193c9cbe544dacb165721358d2999c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.32초, Test 2.20초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1046, balanced accuracy 0.7467±0.0955, macro-F1 0.7078±0.1208, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7302, macro-F1 0.7234, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6500 | 0.7647 | 0.7027 | 17 |
| Success | 0.8000 | 0.6957 | 0.7442 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_005c02f7d9554132b5a21f5d85370cd0/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_005c02f7d9554132b5a21f5d85370cd0/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_3/test/attempt_2c193c9cbe544dacb165721358d2999c/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_5eb707bf32b04585a80d17e6feacc59f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_5eb707bf32b04585a80d17e6feacc59f/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/test/attempt_1494421cafaa4287bd2e738788d10a74/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/test/attempt_1494421cafaa4287bd2e738788d10a74/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_5eb707bf32b04585a80d17e6feacc59f`, Test `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/test/attempt_1494421cafaa4287bd2e738788d10a74`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.76초, Test 2.31초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1046, balanced accuracy 0.7467±0.0955, macro-F1 0.7078±0.1208, Failure recall 0.7833±0.3312.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | — |
| 3 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 0.2500 | 1.0000 | [[1, 3], [0, 4]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7302, macro-F1 0.7234, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6500 | 0.7647 | 0.7027 | 17 |
| Success | 0.8000 | 0.6957 | 0.7442 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8000 | 1.0000 | 0.8889 | 4 |
| Success | 1.0000 | 0.7500 | 0.8571 | 4 |

동일 특징으로 기록한 증강 행 CV 60개, Test 15개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_5eb707bf32b04585a80d17e6feacc59f/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_5eb707bf32b04585a80d17e6feacc59f/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/logistic_regression_l2/local_time_warp_5/test/attempt_1494421cafaa4287bd2e738788d10a74/test_predictions.csv`.

### group3 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/cv/attempt_15f9c909254b4688833e54a3f337e444/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/cv/attempt_15f9c909254b4688833e54a3f337e444/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/test/attempt_0ed8f372648140999ff98a6fc9ffcc1b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/test/attempt_0ed8f372648140999ff98a6fc9ffcc1b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/cv/attempt_15f9c909254b4688833e54a3f337e444`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/test/attempt_0ed8f372648140999ff98a6fc9ffcc1b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.47초, Test 2.05초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7400±0.1475, macro-F1 0.6982±0.1840, Failure recall 0.6500±0.4183.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/cv/attempt_15f9c909254b4688833e54a3f337e444/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/cv/attempt_15f9c909254b4688833e54a3f337e444/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/none_0/test/attempt_0ed8f372648140999ff98a6fc9ffcc1b/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/cv/attempt_600940db2b164a66b0e1d8553602fd06/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/cv/attempt_600940db2b164a66b0e1d8553602fd06/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/test/attempt_76433878523c45f5a8bf1de2e53e8971/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/test/attempt_76433878523c45f5a8bf1de2e53e8971/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/cv/attempt_600940db2b164a66b0e1d8553602fd06`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/test/attempt_76433878523c45f5a8bf1de2e53e8971`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.84초, Test 2.08초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7400±0.1475, macro-F1 0.6982±0.1840, Failure recall 0.6500±0.4183.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/cv/attempt_600940db2b164a66b0e1d8553602fd06/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/cv/attempt_600940db2b164a66b0e1d8553602fd06/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_1/test/attempt_76433878523c45f5a8bf1de2e53e8971/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/cv/attempt_7f600f875a7d43699e258f0567008c92/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/cv/attempt_7f600f875a7d43699e258f0567008c92/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/test/attempt_e05cdb9beb6c4449a700d43efce2482b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/test/attempt_e05cdb9beb6c4449a700d43efce2482b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/cv/attempt_7f600f875a7d43699e258f0567008c92`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/test/attempt_e05cdb9beb6c4449a700d43efce2482b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.17초, Test 2.32초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.0685, balanced accuracy 0.7933±0.1031, macro-F1 0.7759±0.0928, Failure recall 0.7667±0.3249.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/cv/attempt_7f600f875a7d43699e258f0567008c92/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/cv/attempt_7f600f875a7d43699e258f0567008c92/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_3/test/attempt_e05cdb9beb6c4449a700d43efce2482b/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/cv/attempt_cc7b8cf33965480a850928699fff4c5b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/cv/attempt_cc7b8cf33965480a850928699fff4c5b/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/test/attempt_451e8a69fd464f07a752067605982ace/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/test/attempt_451e8a69fd464f07a752067605982ace/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/cv/attempt_cc7b8cf33965480a850928699fff4c5b`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/test/attempt_451e8a69fd464f07a752067605982ace`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.50초, Test 2.28초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.0685, balanced accuracy 0.7933±0.1031, macro-F1 0.7759±0.0928, Failure recall 0.7667±0.3249.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/cv/attempt_cc7b8cf33965480a850928699fff4c5b/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/cv/attempt_cc7b8cf33965480a850928699fff4c5b/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/jittering_5/test/attempt_451e8a69fd464f07a752067605982ace/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/cv/attempt_0d6db5c66bab4408b4bebee5e6480fda/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/cv/attempt_0d6db5c66bab4408b4bebee5e6480fda/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/test/attempt_8e3142dcac2142e9a4dc31db7a2aa3c8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/test/attempt_8e3142dcac2142e9a4dc31db7a2aa3c8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/cv/attempt_0d6db5c66bab4408b4bebee5e6480fda`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/test/attempt_8e3142dcac2142e9a4dc31db7a2aa3c8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.33초, Test 2.08초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7400±0.1475, macro-F1 0.6982±0.1840, Failure recall 0.6500±0.4183.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/cv/attempt_0d6db5c66bab4408b4bebee5e6480fda/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/cv/attempt_0d6db5c66bab4408b4bebee5e6480fda/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_1/test/attempt_8e3142dcac2142e9a4dc31db7a2aa3c8/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/cv/attempt_7e382427dd3d455f8efd635f7df45f58/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/cv/attempt_7e382427dd3d455f8efd635f7df45f58/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/test/attempt_a20766b6eb2d4577abae0b53cc5358e2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/test/attempt_a20766b6eb2d4577abae0b53cc5358e2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/cv/attempt_7e382427dd3d455f8efd635f7df45f58`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/test/attempt_a20766b6eb2d4577abae0b53cc5358e2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.24초, Test 2.18초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7600±0.1636, macro-F1 0.7195±0.1998, Failure recall 0.7000±0.4472.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/cv/attempt_7e382427dd3d455f8efd635f7df45f58/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/cv/attempt_7e382427dd3d455f8efd635f7df45f58/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_3/test/attempt_a20766b6eb2d4577abae0b53cc5358e2/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/cv/attempt_b365484befbc4e01a3a4c24659b96a44/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/cv/attempt_b365484befbc4e01a3a4c24659b96a44/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/test/attempt_6e85b2743efd4d9ead08397c3d975f9f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/test/attempt_6e85b2743efd4d9ead08397c3d975f9f/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/cv/attempt_b365484befbc4e01a3a4c24659b96a44`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/test/attempt_6e85b2743efd4d9ead08397c3d975f9f`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.28초, Test 2.36초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7600±0.1636, macro-F1 0.7195±0.1998, Failure recall 0.7000±0.4472.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/cv/attempt_b365484befbc4e01a3a4c24659b96a44/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/cv/attempt_b365484befbc4e01a3a4c24659b96a44/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/smooth_5/test/attempt_6e85b2743efd4d9ead08397c3d975f9f/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/cv/attempt_024f8bdc950748c3a007564f445cd52f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/cv/attempt_024f8bdc950748c3a007564f445cd52f/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/test/attempt_1e2990e1a70f4a38bbf9ebbd6936aa1a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/test/attempt_1e2990e1a70f4a38bbf9ebbd6936aa1a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/cv/attempt_024f8bdc950748c3a007564f445cd52f`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/test/attempt_1e2990e1a70f4a38bbf9ebbd6936aa1a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.88초, Test 2.24초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.0884, balanced accuracy 0.7400±0.1475, macro-F1 0.6982±0.1840, Failure recall 0.6500±0.4183.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7366, macro-F1 0.7396, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7333 | 0.6471 | 0.6875 | 17 |
| Success | 0.7600 | 0.8261 | 0.7917 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 16개, Test 4개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/cv/attempt_024f8bdc950748c3a007564f445cd52f/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/cv/attempt_024f8bdc950748c3a007564f445cd52f/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_1/test/attempt_1e2990e1a70f4a38bbf9ebbd6936aa1a/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/cv/attempt_005cfbdbcf244f098032e3c64df8a935/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/cv/attempt_005cfbdbcf244f098032e3c64df8a935/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/test/attempt_d543c7a887ff4f859c2104dc1b415a68/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/test/attempt_d543c7a887ff4f859c2104dc1b415a68/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/cv/attempt_005cfbdbcf244f098032e3c64df8a935`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/test/attempt_d543c7a887ff4f859c2104dc1b415a68`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.30초, Test 2.23초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7650±0.1597, macro-F1 0.7228±0.2002, Failure recall 0.7000±0.4472.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/cv/attempt_005cfbdbcf244f098032e3c64df8a935/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/cv/attempt_005cfbdbcf244f098032e3c64df8a935/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_3/test/attempt_d543c7a887ff4f859c2104dc1b415a68/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/cv/attempt_0d971cbe872d4b679210ff14f14bfcb7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/cv/attempt_0d971cbe872d4b679210ff14f14bfcb7/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/test/attempt_d6020bc2b89349f19309f86a37abc8d5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/test/attempt_d6020bc2b89349f19309f86a37abc8d5/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/cv/attempt_0d971cbe872d4b679210ff14f14bfcb7`, Test `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/test/attempt_d6020bc2b89349f19309f86a37abc8d5`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.62초, Test 2.27초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1046, balanced accuracy 0.7650±0.1597, macro-F1 0.7228±0.2002, Failure recall 0.7000±0.4472.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5000 | 0.3846 | 0.0000 | 1.0000 | [[0, 3], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7500, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [1, 3]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7500 | 0.7500 | 4 |
| Success | 0.7500 | 0.7500 | 0.7500 | 4 |

동일 특징으로 기록한 증강 행 CV 60개, Test 15개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/cv/attempt_0d971cbe872d4b679210ff14f14bfcb7/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/cv/attempt_0d971cbe872d4b679210ff14f14bfcb7/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_44/group3/rbf_svm/local_time_warp_5/test/attempt_d6020bc2b89349f19309f86a37abc8d5/test_predictions.csv`.

## 실패, 재시도 및 누락

실패한 시도와 누락된 조건이 없습니다.
완료 조건 60/60, CV 60/60, Test 60/60. 결과 파일 해시 및 저장 지표와 예측 재계산 결과의 일치 검증을 통과했습니다.

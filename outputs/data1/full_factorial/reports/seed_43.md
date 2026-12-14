# Data1 전체 조합 실험 Seed 43

## 실험 설정과 분할

- Dataset Data1 변환본, Split Seed 43, label Failure=0, Success=1.
- Development 40개 (Failure 17, Success 23), Test 8개 (Failure 4, Success 4), Stratified 5-Fold CV.
- 분할 파일 `outputs/data1/full_factorial/splits/seed_43/` 아래 저장. Seed 42는 기존 `data/splits_data1_sim/` manifest를 사용했습니다.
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
| group1 | logistic_regression_l2 | none/0 | 0.5500 ± 0.3377 | 0.5250 ± 0.3168 | 0.5281 ± 0.3216 | 0.4000 ± 0.2528 | 0.5500 | 0.4118 | 0.5000 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | jittering/1 | 0.5500 ± 0.3708 | 0.5333 ± 0.3528 | 0.5386 ± 0.3627 | 0.4667 ± 0.2739 | 0.5500 | 0.4706 | 0.3750 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | jittering/3 | 0.5500 ± 0.3708 | 0.5333 ± 0.3528 | 0.5386 ± 0.3627 | 0.4667 ± 0.2739 | 0.5500 | 0.4706 | 0.3750 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | jittering/5 | 0.5750 ± 0.3260 | 0.5533 ± 0.3159 | 0.5609 ± 0.3227 | 0.4667 ± 0.2739 | 0.5750 | 0.4706 | 0.2500 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/1 | 0.5250 ± 0.3469 | 0.5000 ± 0.3241 | 0.5011 ± 0.3301 | 0.4000 ± 0.2528 | 0.5250 | 0.4118 | 0.3750 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/3 | 0.5500 ± 0.3010 | 0.5333 ± 0.2625 | 0.5233 ± 0.2891 | 0.4667 ± 0.1394 | 0.5500 | 0.4706 | 0.5000 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | smooth/5 | 0.5500 ± 0.3708 | 0.5333 ± 0.3528 | 0.5386 ± 0.3627 | 0.4667 ± 0.2739 | 0.5500 | 0.4706 | 0.3750 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/1 | 0.5500 ± 0.3377 | 0.5250 ± 0.3168 | 0.5281 ± 0.3216 | 0.4000 ± 0.2528 | 0.5500 | 0.4118 | 0.5000 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/3 | 0.5500 ± 0.3377 | 0.5250 ± 0.3168 | 0.5281 ± 0.3216 | 0.4000 ± 0.2528 | 0.5500 | 0.4118 | 0.5000 | 0.5000 | 완료 |
| group1 | logistic_regression_l2 | local_time_warp/5 | 0.5500 ± 0.3377 | 0.5250 ± 0.3168 | 0.5281 ± 0.3216 | 0.4000 ± 0.2528 | 0.5500 | 0.4118 | 0.3750 | 0.2500 | 완료 |
| group1 | rbf_svm | none/0 | 0.6750 ± 0.1118 | 0.6700 ± 0.1028 | 0.6551 ± 0.1141 | 0.6500 ± 0.2528 | 0.6750 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | jittering/1 | 0.6750 ± 0.1425 | 0.6700 ± 0.0944 | 0.6341 ± 0.1439 | 0.7000 ± 0.2981 | 0.6750 | 0.7059 | 0.5000 | 0.5000 | 완료 |
| group1 | rbf_svm | jittering/3 | 0.7000 ± 0.1118 | 0.7033 ± 0.0867 | 0.6779 ± 0.1165 | 0.7667 ± 0.2236 | 0.7000 | 0.7647 | 0.5000 | 0.5000 | 완료 |
| group1 | rbf_svm | jittering/5 | 0.7000 ± 0.1118 | 0.7033 ± 0.0867 | 0.6779 ± 0.1165 | 0.7667 ± 0.2236 | 0.7000 | 0.7647 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | smooth/1 | 0.6500 ± 0.1369 | 0.6500 ± 0.1052 | 0.6135 ± 0.1455 | 0.7000 ± 0.2981 | 0.6500 | 0.7059 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | smooth/3 | 0.6500 ± 0.1369 | 0.6367 ± 0.1573 | 0.5979 ± 0.1857 | 0.6333 ± 0.4150 | 0.6500 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | smooth/5 | 0.6750 ± 0.1118 | 0.6700 ± 0.1028 | 0.6440 ± 0.1209 | 0.7000 ± 0.2981 | 0.6750 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group1 | rbf_svm | local_time_warp/1 | 0.6750 ± 0.1425 | 0.6650 ± 0.1458 | 0.6508 ± 0.1532 | 0.6500 ± 0.2528 | 0.6750 | 0.6471 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | local_time_warp/3 | 0.6500 ± 0.1854 | 0.6367 ± 0.2115 | 0.6120 ± 0.2210 | 0.6333 ± 0.4150 | 0.6500 | 0.6471 | 0.6250 | 0.5000 | 완료 |
| group1 | rbf_svm | local_time_warp/5 | 0.6500 ± 0.1854 | 0.6367 ± 0.2115 | 0.6120 ± 0.2210 | 0.6333 ± 0.4150 | 0.6500 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group2 | logistic_regression_l2 | none/0 | 0.8000 ± 0.1118 | 0.7850 ± 0.0962 | 0.7902 ± 0.1073 | 0.7500 ± 0.1443 | 0.8000 | 0.7647 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | jittering/1 | 0.8000 ± 0.1118 | 0.7850 ± 0.0962 | 0.7902 ± 0.1073 | 0.7500 ± 0.1443 | 0.8000 | 0.7647 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | jittering/3 | 0.8000 ± 0.1118 | 0.7850 ± 0.0962 | 0.7902 ± 0.1073 | 0.7500 ± 0.1443 | 0.8000 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | jittering/5 | 0.8000 ± 0.1118 | 0.7850 ± 0.0962 | 0.7902 ± 0.1073 | 0.7500 ± 0.1443 | 0.8000 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | smooth/1 | 0.8250 ± 0.0685 | 0.8100 ± 0.0720 | 0.8134 ± 0.0735 | 0.7500 ± 0.1443 | 0.8250 | 0.7647 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | smooth/3 | 0.8250 ± 0.0685 | 0.8050 ± 0.0606 | 0.8131 ± 0.0659 | 0.7000 ± 0.0456 | 0.8250 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | smooth/5 | 0.8250 ± 0.0685 | 0.8050 ± 0.0606 | 0.8131 ± 0.0659 | 0.7000 ± 0.0456 | 0.8250 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/1 | 0.8000 ± 0.1118 | 0.7850 ± 0.0962 | 0.7902 ± 0.1073 | 0.7500 ± 0.1443 | 0.8000 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/3 | 0.8000 ± 0.1118 | 0.7850 ± 0.0962 | 0.7902 ± 0.1073 | 0.7500 ± 0.1443 | 0.8000 | 0.7647 | 1.0000 | 1.0000 | 완료 |
| group2 | logistic_regression_l2 | local_time_warp/5 | 0.7750 ± 0.1369 | 0.7600 ± 0.1207 | 0.7640 ± 0.1326 | 0.7000 ± 0.1826 | 0.7750 | 0.7059 | 1.0000 | 1.0000 | 완료 |
| group2 | rbf_svm | none/0 | 0.7250 ± 0.2404 | 0.7133 ± 0.2341 | 0.7144 ± 0.2412 | 0.6167 ± 0.2739 | 0.7250 | 0.5882 | 0.7500 | 0.5000 | 완료 |
| group2 | rbf_svm | jittering/1 | 0.7500 ± 0.1976 | 0.7383 ± 0.1918 | 0.7414 ± 0.1956 | 0.6667 ± 0.2041 | 0.7500 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | jittering/3 | 0.7250 ± 0.2404 | 0.7133 ± 0.2341 | 0.7144 ± 0.2412 | 0.6167 ± 0.2739 | 0.7250 | 0.5882 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | jittering/5 | 0.7000 ± 0.2271 | 0.6800 ± 0.2244 | 0.6768 ± 0.2282 | 0.5500 ± 0.2981 | 0.7000 | 0.5294 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | smooth/1 | 0.8250 ± 0.1118 | 0.8133 ± 0.1114 | 0.8142 ± 0.1155 | 0.7167 ± 0.1826 | 0.8250 | 0.7059 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | smooth/3 | 0.7500 ± 0.1250 | 0.7433 ± 0.1232 | 0.7398 ± 0.1226 | 0.6667 ± 0.2041 | 0.7500 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | smooth/5 | 0.7000 ± 0.1896 | 0.6933 ± 0.1862 | 0.6855 ± 0.1926 | 0.6167 ± 0.2739 | 0.7000 | 0.5882 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | local_time_warp/1 | 0.7250 ± 0.2236 | 0.7133 ± 0.2168 | 0.7109 ± 0.2285 | 0.6167 ± 0.2739 | 0.7250 | 0.5882 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | local_time_warp/3 | 0.7250 ± 0.2236 | 0.7133 ± 0.2168 | 0.7042 ± 0.2365 | 0.5667 ± 0.3195 | 0.7250 | 0.5294 | 0.8750 | 0.7500 | 완료 |
| group2 | rbf_svm | local_time_warp/5 | 0.7000 ± 0.2092 | 0.6800 ± 0.2063 | 0.6667 ± 0.2211 | 0.5000 ± 0.3281 | 0.7000 | 0.4706 | 0.8750 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | none/0 | 0.7250 ± 0.1369 | 0.7067 ± 0.1379 | 0.7059 ± 0.1461 | 0.6833 ± 0.2386 | 0.7250 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | jittering/1 | 0.7000 ± 0.1118 | 0.6733 ± 0.1184 | 0.6683 ± 0.1201 | 0.6167 ± 0.2863 | 0.7000 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | jittering/3 | 0.7000 ± 0.1118 | 0.6733 ± 0.1184 | 0.6683 ± 0.1201 | 0.6167 ± 0.2863 | 0.7000 | 0.6471 | 0.8750 | 0.7500 | 완료 |
| group3 | logistic_regression_l2 | jittering/5 | 0.7000 ± 0.1118 | 0.6733 ± 0.1184 | 0.6683 ± 0.1201 | 0.6167 ± 0.2863 | 0.7000 | 0.6471 | 1.0000 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | smooth/1 | 0.7250 ± 0.1369 | 0.7067 ± 0.1379 | 0.7059 ± 0.1461 | 0.6833 ± 0.2386 | 0.7250 | 0.7059 | 0.6250 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | smooth/3 | 0.7250 ± 0.1369 | 0.7067 ± 0.1379 | 0.7059 ± 0.1461 | 0.6833 ± 0.2386 | 0.7250 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | smooth/5 | 0.7250 ± 0.1369 | 0.7067 ± 0.1379 | 0.7059 ± 0.1461 | 0.6833 ± 0.2386 | 0.7250 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/1 | 0.7000 ± 0.1118 | 0.6733 ± 0.1184 | 0.6683 ± 0.1201 | 0.6167 ± 0.2863 | 0.7000 | 0.6471 | 1.0000 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/3 | 0.6750 ± 0.1425 | 0.6483 ± 0.1420 | 0.6445 ± 0.1421 | 0.5667 ± 0.2789 | 0.6750 | 0.5882 | 1.0000 | 1.0000 | 완료 |
| group3 | logistic_regression_l2 | local_time_warp/5 | 0.6750 ± 0.1425 | 0.6483 ± 0.1420 | 0.6445 ± 0.1421 | 0.5667 ± 0.2789 | 0.6750 | 0.5882 | 1.0000 | 1.0000 | 완료 |
| group3 | rbf_svm | none/0 | 0.7250 ± 0.1630 | 0.7150 ± 0.1726 | 0.7093 ± 0.1699 | 0.7000 ± 0.2981 | 0.7250 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | jittering/1 | 0.7500 ± 0.1250 | 0.7483 ± 0.1211 | 0.7431 ± 0.1226 | 0.7667 ± 0.1369 | 0.7500 | 0.7647 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | jittering/3 | 0.7000 ± 0.2092 | 0.6983 ± 0.2064 | 0.6923 ± 0.2090 | 0.6667 ± 0.2700 | 0.7000 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | jittering/5 | 0.7000 ± 0.2739 | 0.6983 ± 0.2717 | 0.6939 ± 0.2705 | 0.7167 ± 0.3096 | 0.7000 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | smooth/1 | 0.7750 ± 0.1369 | 0.7600 ± 0.1531 | 0.7567 ± 0.1524 | 0.7500 ± 0.2764 | 0.7750 | 0.7647 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | smooth/3 | 0.7500 ± 0.1768 | 0.7483 ± 0.1740 | 0.7439 ± 0.1737 | 0.7667 ± 0.2236 | 0.7500 | 0.7647 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | smooth/5 | 0.7500 ± 0.1768 | 0.7483 ± 0.1740 | 0.7439 ± 0.1737 | 0.7667 ± 0.2236 | 0.7500 | 0.7647 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | local_time_warp/1 | 0.7000 ± 0.2092 | 0.6950 ± 0.2103 | 0.6923 ± 0.2090 | 0.7000 ± 0.2401 | 0.7000 | 0.7059 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | local_time_warp/3 | 0.6750 ± 0.2092 | 0.6700 ± 0.2095 | 0.6661 ± 0.2082 | 0.6500 ± 0.2528 | 0.6750 | 0.6471 | 0.7500 | 0.5000 | 완료 |
| group3 | rbf_svm | local_time_warp/5 | 0.6500 ± 0.2236 | 0.6450 ± 0.2233 | 0.6423 ± 0.2213 | 0.6000 ± 0.2528 | 0.6500 | 0.5882 | 0.7500 | 0.5000 | 완료 |

## 조건별 상세 결과

### group1 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/cv/attempt_762dcfbb77f445958315d50b091b3a72/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/cv/attempt_762dcfbb77f445958315d50b091b3a72/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/test/attempt_cd47f0d64e104abbb6b7bd14368e810d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/test/attempt_cd47f0d64e104abbb6b7bd14368e810d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/cv/attempt_762dcfbb77f445958315d50b091b3a72`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/test/attempt_cd47f0d64e104abbb6b7bd14368e810d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 2.96초, Test 0.91초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3377, balanced accuracy 0.5250±0.3168, macro-F1 0.5281±0.3216, Failure recall 0.4000±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5320, macro-F1 0.5312, Failure recall 0.4118.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[7, 10], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4667 | 0.4118 | 0.4375 | 17 |
| Success | 0.6000 | 0.6522 | 0.6250 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/cv/attempt_762dcfbb77f445958315d50b091b3a72/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/cv/attempt_762dcfbb77f445958315d50b091b3a72/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/none_0/test/attempt_cd47f0d64e104abbb6b7bd14368e810d/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/cv/attempt_fbca08f7554042c4a1f0e2c96069fbe0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/cv/attempt_fbca08f7554042c4a1f0e2c96069fbe0/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/test/attempt_a90a82946ba2498daa031d8770c0ed85/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/test/attempt_a90a82946ba2498daa031d8770c0ed85/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/cv/attempt_fbca08f7554042c4a1f0e2c96069fbe0`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/test/attempt_a90a82946ba2498daa031d8770c0ed85`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.39초, Test 1.01초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3708, balanced accuracy 0.5333±0.3528, macro-F1 0.5386±0.3627, Failure recall 0.4667±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.5000 | 0.2500 | [[2, 2], [3, 1]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5396, macro-F1 0.5396, Failure recall 0.4706.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[8, 9], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4706 | 0.4706 | 0.4706 | 17 |
| Success | 0.6087 | 0.6087 | 0.6087 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [3, 1]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4000 | 0.5000 | 0.4444 | 4 |
| Success | 0.3333 | 0.2500 | 0.2857 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/cv/attempt_fbca08f7554042c4a1f0e2c96069fbe0/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/cv/attempt_fbca08f7554042c4a1f0e2c96069fbe0/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_1/test/attempt_a90a82946ba2498daa031d8770c0ed85/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/cv/attempt_54bbb96c38b24e8985c661151f2c89c8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/cv/attempt_54bbb96c38b24e8985c661151f2c89c8/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/test/attempt_1fa78b332e9646c88ad52b75d277a058/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/test/attempt_1fa78b332e9646c88ad52b75d277a058/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/cv/attempt_54bbb96c38b24e8985c661151f2c89c8`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/test/attempt_1fa78b332e9646c88ad52b75d277a058`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.99초, Test 1.21초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3708, balanced accuracy 0.5333±0.3528, macro-F1 0.5386±0.3627, Failure recall 0.4667±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.5000 | 0.2500 | [[2, 2], [3, 1]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5396, macro-F1 0.5396, Failure recall 0.4706.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[8, 9], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4706 | 0.4706 | 0.4706 | 17 |
| Success | 0.6087 | 0.6087 | 0.6087 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [3, 1]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4000 | 0.5000 | 0.4444 | 4 |
| Success | 0.3333 | 0.2500 | 0.2857 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/cv/attempt_54bbb96c38b24e8985c661151f2c89c8/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/cv/attempt_54bbb96c38b24e8985c661151f2c89c8/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_3/test/attempt_1fa78b332e9646c88ad52b75d277a058/test_predictions.csv`.

### group1 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/cv/attempt_6a536d3d012444b3bd65a565e0d8ebf2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/cv/attempt_6a536d3d012444b3bd65a565e0d8ebf2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/test/attempt_f3a9c416bc6d4021b98ee9f984e45f99/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/test/attempt_f3a9c416bc6d4021b98ee9f984e45f99/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/cv/attempt_6a536d3d012444b3bd65a565e0d8ebf2`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/test/attempt_f3a9c416bc6d4021b98ee9f984e45f99`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.22초, Test 1.33초.
- Fold 평균±표본 표준편차 accuracy 0.5750±0.3260, balanced accuracy 0.5533±0.3159, macro-F1 0.5609±0.3227, Failure recall 0.4667±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.1250 | 0.1000 | 0.1111 | 0.0000 | 0.2000 | [[0, 3], [4, 1]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.5000 | 0.2500 | [[2, 2], [3, 1]] | — |

#### OOF

Accuracy 0.5750, balanced accuracy 0.5614, macro-F1 0.5616, Failure recall 0.4706.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[8, 9], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.4706 | 0.4848 | 17 |
| Success | 0.6250 | 0.6522 | 0.6383 | 23 |

#### Test

Accuracy 0.2500, balanced accuracy 0.2500, macro-F1 0.2000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [4, 0]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.5000 | 0.4000 | 4 |
| Success | 0.0000 | 0.0000 | 0.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/cv/attempt_6a536d3d012444b3bd65a565e0d8ebf2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/cv/attempt_6a536d3d012444b3bd65a565e0d8ebf2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/jittering_5/test/attempt_f3a9c416bc6d4021b98ee9f984e45f99/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/cv/attempt_9baed5df63094ef3932c7002d84a7349/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/cv/attempt_9baed5df63094ef3932c7002d84a7349/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/test/attempt_fedf6622259f429391acdde7a71a4ed2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/test/attempt_fedf6622259f429391acdde7a71a4ed2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/cv/attempt_9baed5df63094ef3932c7002d84a7349`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/test/attempt_fedf6622259f429391acdde7a71a4ed2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.48초, Test 1.06초.
- Fold 평균±표본 표준편차 accuracy 0.5250±0.3469, balanced accuracy 0.5000±0.3241, macro-F1 0.5011±0.3301, Failure recall 0.4000±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.5000 | 0.2500 | [[2, 2], [3, 1]] | — |

#### OOF

Accuracy 0.5250, balanced accuracy 0.5102, macro-F1 0.5100, Failure recall 0.4118.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[7, 10], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4375 | 0.4118 | 0.4242 | 17 |
| Success | 0.5833 | 0.6087 | 0.5957 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [3, 1]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4000 | 0.5000 | 0.4444 | 4 |
| Success | 0.3333 | 0.2500 | 0.2857 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/cv/attempt_9baed5df63094ef3932c7002d84a7349/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/cv/attempt_9baed5df63094ef3932c7002d84a7349/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_1/test/attempt_fedf6622259f429391acdde7a71a4ed2/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/cv/attempt_18fe98beb1214d62a45a3475b58da2a5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/cv/attempt_18fe98beb1214d62a45a3475b58da2a5/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/test/attempt_c73d372fb9324b98838b6ce921ea230d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/test/attempt_c73d372fb9324b98838b6ce921ea230d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/cv/attempt_18fe98beb1214d62a45a3475b58da2a5`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/test/attempt_c73d372fb9324b98838b6ce921ea230d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.07초, Test 1.25초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3010, balanced accuracy 0.5333±0.2625, macro-F1 0.5233±0.2891, Failure recall 0.4667±0.1394.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.1250 | 0.1667 | 0.1111 | 0.3333 | 0.0000 | [[1, 2], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.5000 | 0.2500 | [[2, 2], [3, 1]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5396, macro-F1 0.5396, Failure recall 0.4706.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[8, 9], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4706 | 0.4706 | 0.4706 | 17 |
| Success | 0.6087 | 0.6087 | 0.6087 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/cv/attempt_18fe98beb1214d62a45a3475b58da2a5/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/cv/attempt_18fe98beb1214d62a45a3475b58da2a5/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_3/test/attempt_c73d372fb9324b98838b6ce921ea230d/test_predictions.csv`.

### group1 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/cv/attempt_63b5709399a443769946662318f80525/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/cv/attempt_63b5709399a443769946662318f80525/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/test/attempt_40d7d59a01494760a63456823e4299d3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/test/attempt_40d7d59a01494760a63456823e4299d3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/cv/attempt_63b5709399a443769946662318f80525`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/test/attempt_40d7d59a01494760a63456823e4299d3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.83초, Test 1.56초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3708, balanced accuracy 0.5333±0.3528, macro-F1 0.5386±0.3627, Failure recall 0.4667±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.5000 | 0.2500 | [[2, 2], [3, 1]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5396, macro-F1 0.5396, Failure recall 0.4706.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[8, 9], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4706 | 0.4706 | 0.4706 | 17 |
| Success | 0.6087 | 0.6087 | 0.6087 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [3, 1]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4000 | 0.5000 | 0.4444 | 4 |
| Success | 0.3333 | 0.2500 | 0.2857 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/cv/attempt_63b5709399a443769946662318f80525/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/cv/attempt_63b5709399a443769946662318f80525/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/test/attempt_40d7d59a01494760a63456823e4299d3/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_e482100628864fd7b696dbcab52c718c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_e482100628864fd7b696dbcab52c718c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/test/attempt_789a2e2c0c99472c9c621ec870494ae3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/test/attempt_789a2e2c0c99472c9c621ec870494ae3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_e482100628864fd7b696dbcab52c718c`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/test/attempt_789a2e2c0c99472c9c621ec870494ae3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.75초, Test 1.06초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3377, balanced accuracy 0.5250±0.3168, macro-F1 0.5281±0.3216, Failure recall 0.4000±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5320, macro-F1 0.5312, Failure recall 0.4118.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[7, 10], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4667 | 0.4118 | 0.4375 | 17 |
| Success | 0.6000 | 0.6522 | 0.6250 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 108개, Test 27개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_e482100628864fd7b696dbcab52c718c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/cv/attempt_e482100628864fd7b696dbcab52c718c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_1/test/attempt_789a2e2c0c99472c9c621ec870494ae3/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_287da6779ffa44a6907a99a11721e702/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_287da6779ffa44a6907a99a11721e702/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/test/attempt_ddb7ebdcfa044b2da6a216c8f895460c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/test/attempt_ddb7ebdcfa044b2da6a216c8f895460c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_287da6779ffa44a6907a99a11721e702`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/test/attempt_ddb7ebdcfa044b2da6a216c8f895460c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.41초, Test 1.34초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3377, balanced accuracy 0.5250±0.3168, macro-F1 0.5281±0.3216, Failure recall 0.4000±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5320, macro-F1 0.5312, Failure recall 0.4118.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[7, 10], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4667 | 0.4118 | 0.4375 | 17 |
| Success | 0.6000 | 0.6522 | 0.6250 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 344개, Test 86개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_287da6779ffa44a6907a99a11721e702/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_287da6779ffa44a6907a99a11721e702/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_3/test/attempt_ddb7ebdcfa044b2da6a216c8f895460c/test_predictions.csv`.

### group1 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_cb57923f8f4943daba1c02b1fc101791/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_cb57923f8f4943daba1c02b1fc101791/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/test/attempt_2a78ec739ade46048e0e5e2dcc15bc61/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/test/attempt_2a78ec739ade46048e0e5e2dcc15bc61/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_cb57923f8f4943daba1c02b1fc101791`, Test `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/test/attempt_2a78ec739ade46048e0e5e2dcc15bc61`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.31초, Test 1.23초.
- Fold 평균±표본 표준편차 accuracy 0.5500±0.3377, balanced accuracy 0.5250±0.3168, macro-F1 0.5281±0.3216, Failure recall 0.4000±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | [[0, 3], [5, 0]] | — |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |

#### OOF

Accuracy 0.5500, balanced accuracy 0.5320, macro-F1 0.5312, Failure recall 0.4118.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[7, 10], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.4667 | 0.4118 | 0.4375 | 17 |
| Success | 0.6000 | 0.6522 | 0.6250 | 23 |

#### Test

Accuracy 0.3750, balanced accuracy 0.3750, macro-F1 0.3651, Failure recall 0.2500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[1, 3], [2, 2]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.3333 | 0.2500 | 0.2857 | 4 |
| Success | 0.4000 | 0.5000 | 0.4444 | 4 |

동일 특징으로 기록한 증강 행 CV 548개, Test 137개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_cb57923f8f4943daba1c02b1fc101791/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_cb57923f8f4943daba1c02b1fc101791/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/local_time_warp_5/test/attempt_2a78ec739ade46048e0e5e2dcc15bc61/test_predictions.csv`.

### group1 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/cv/attempt_14bb9177669e4635bd3685cd3b90a771/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/cv/attempt_14bb9177669e4635bd3685cd3b90a771/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/test/attempt_4fe42805f8f341da983a1191cbeb2a93/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/test/attempt_4fe42805f8f341da983a1191cbeb2a93/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/cv/attempt_14bb9177669e4635bd3685cd3b90a771`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/test/attempt_4fe42805f8f341da983a1191cbeb2a93`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.00초, Test 0.89초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1118, balanced accuracy 0.6700±0.1028, macro-F1 0.6551±0.1141, Failure recall 0.6500±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6714, macro-F1 0.6698, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6111 | 0.6471 | 0.6286 | 17 |
| Success | 0.7273 | 0.6957 | 0.7111 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/cv/attempt_14bb9177669e4635bd3685cd3b90a771/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/cv/attempt_14bb9177669e4635bd3685cd3b90a771/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/none_0/test/attempt_4fe42805f8f341da983a1191cbeb2a93/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/cv/attempt_2c72d57f3269495aa0b7b1a8d1e5b3cc/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/cv/attempt_2c72d57f3269495aa0b7b1a8d1e5b3cc/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/test/attempt_f141a9595f2c4124981f85b391e903ba/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/test/attempt_f141a9595f2c4124981f85b391e903ba/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/cv/attempt_2c72d57f3269495aa0b7b1a8d1e5b3cc`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/test/attempt_f141a9595f2c4124981f85b391e903ba`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.29초, Test 0.96초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6700±0.0944, macro-F1 0.6341±0.1439, Failure recall 0.7000±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.5000 | 0.6000 | 0.4667 | 1.0000 | 0.2000 | [[3, 0], [4, 1]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6790, macro-F1 0.6732, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6000 | 0.7059 | 0.6486 | 17 |
| Success | 0.7500 | 0.6522 | 0.6977 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/cv/attempt_2c72d57f3269495aa0b7b1a8d1e5b3cc/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/cv/attempt_2c72d57f3269495aa0b7b1a8d1e5b3cc/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/test/attempt_f141a9595f2c4124981f85b391e903ba/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/cv/attempt_921a3d09adfe4b8d8404f7d8547a7a55/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/cv/attempt_921a3d09adfe4b8d8404f7d8547a7a55/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/test/attempt_f33c6bcd7f614d8f8e575f85ec175405/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/test/attempt_f33c6bcd7f614d8f8e575f85ec175405/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/cv/attempt_921a3d09adfe4b8d8404f7d8547a7a55`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/test/attempt_f33c6bcd7f614d8f8e575f85ec175405`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.03초, Test 1.14초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.7033±0.0867, macro-F1 0.6779±0.1165, Failure recall 0.7667±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.7084, macro-F1 0.6992, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6190 | 0.7647 | 0.6842 | 17 |
| Success | 0.7895 | 0.6522 | 0.7143 | 23 |

#### Test

Accuracy 0.5000, balanced accuracy 0.5000, macro-F1 0.5000, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [2, 2]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5000 | 0.5000 | 0.5000 | 4 |
| Success | 0.5000 | 0.5000 | 0.5000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/cv/attempt_921a3d09adfe4b8d8404f7d8547a7a55/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/cv/attempt_921a3d09adfe4b8d8404f7d8547a7a55/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_3/test/attempt_f33c6bcd7f614d8f8e575f85ec175405/test_predictions.csv`.

### group1 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/cv/attempt_7129d638cb224e18bd671b854abd64c9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/cv/attempt_7129d638cb224e18bd671b854abd64c9/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/test/attempt_1150c8f075324645a444d89fb1c75437/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/test/attempt_1150c8f075324645a444d89fb1c75437/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/cv/attempt_7129d638cb224e18bd671b854abd64c9`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/test/attempt_1150c8f075324645a444d89fb1c75437`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.49초, Test 1.33초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.7033±0.0867, macro-F1 0.6779±0.1165, Failure recall 0.7667±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.7084, macro-F1 0.6992, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6190 | 0.7647 | 0.6842 | 17 |
| Success | 0.7895 | 0.6522 | 0.7143 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/cv/attempt_7129d638cb224e18bd671b854abd64c9/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/cv/attempt_7129d638cb224e18bd671b854abd64c9/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_5/test/attempt_1150c8f075324645a444d89fb1c75437/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/cv/attempt_510adf308adc48ca89c5669b0bd1b818/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/cv/attempt_510adf308adc48ca89c5669b0bd1b818/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/test/attempt_abe18f1b1cb449cfb186133b6671520e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/test/attempt_abe18f1b1cb449cfb186133b6671520e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/cv/attempt_510adf308adc48ca89c5669b0bd1b818`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/test/attempt_abe18f1b1cb449cfb186133b6671520e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.61초, Test 0.99초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.1369, balanced accuracy 0.6500±0.1052, macro-F1 0.6135±0.1455, Failure recall 0.7000±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.5000 | 0.6000 | 0.4667 | 1.0000 | 0.2000 | [[3, 0], [4, 1]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6573, macro-F1 0.6491, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [9, 14]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5714 | 0.7059 | 0.6316 | 17 |
| Success | 0.7368 | 0.6087 | 0.6667 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/cv/attempt_510adf308adc48ca89c5669b0bd1b818/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/cv/attempt_510adf308adc48ca89c5669b0bd1b818/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_1/test/attempt_abe18f1b1cb449cfb186133b6671520e/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/cv/attempt_42a3c54f45ac4af6baae6a02c880c55a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/cv/attempt_42a3c54f45ac4af6baae6a02c880c55a/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/test/attempt_f005b42c818c4661bce3df39fc97435a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/test/attempt_f005b42c818c4661bce3df39fc97435a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/cv/attempt_42a3c54f45ac4af6baae6a02c880c55a`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/test/attempt_f005b42c818c4661bce3df39fc97435a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.69초, Test 1.05초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.1369, balanced accuracy 0.6367±0.1573, macro-F1 0.5979±0.1857, Failure recall 0.6333±0.4150.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.5000 | 0.4000 | 0.3333 | 0.0000 | 0.8000 | [[0, 3], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6496, macro-F1 0.6465, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5789 | 0.6471 | 0.6111 | 17 |
| Success | 0.7143 | 0.6522 | 0.6818 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/cv/attempt_42a3c54f45ac4af6baae6a02c880c55a/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/cv/attempt_42a3c54f45ac4af6baae6a02c880c55a/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_3/test/attempt_f005b42c818c4661bce3df39fc97435a/test_predictions.csv`.

### group1 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/cv/attempt_7ae609851fba4a6a91e600f5f022fd41/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/cv/attempt_7ae609851fba4a6a91e600f5f022fd41/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/test/attempt_1fb733b04fec495f93aca123147fe7e9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/test/attempt_1fb733b04fec495f93aca123147fe7e9/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/cv/attempt_7ae609851fba4a6a91e600f5f022fd41`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/test/attempt_1fb733b04fec495f93aca123147fe7e9`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.00초, Test 1.42초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1118, balanced accuracy 0.6700±0.1028, macro-F1 0.6440±0.1209, Failure recall 0.7000±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.6250 | 0.7000 | 0.6190 | 1.0000 | 0.4000 | [[3, 0], [3, 2]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6790, macro-F1 0.6732, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6000 | 0.7059 | 0.6486 | 17 |
| Success | 0.7500 | 0.6522 | 0.6977 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/cv/attempt_7ae609851fba4a6a91e600f5f022fd41/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/cv/attempt_7ae609851fba4a6a91e600f5f022fd41/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/smooth_5/test/attempt_1fb733b04fec495f93aca123147fe7e9/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/cv/attempt_0b86b4f1fde640339881afa7b2aff576/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/cv/attempt_0b86b4f1fde640339881afa7b2aff576/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/test/attempt_0d5f663e8ea241f9a31adf401a3139a7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/test/attempt_0d5f663e8ea241f9a31adf401a3139a7/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/cv/attempt_0b86b4f1fde640339881afa7b2aff576`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/test/attempt_0d5f663e8ea241f9a31adf401a3139a7`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.23초, Test 0.99초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6650±0.1458, macro-F1 0.6508±0.1532, Failure recall 0.6500±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.7500 | 0.2500 | [[3, 1], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6714, macro-F1 0.6698, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6111 | 0.6471 | 0.6286 | 17 |
| Success | 0.7273 | 0.6957 | 0.7111 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 108개, Test 27개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/cv/attempt_0b86b4f1fde640339881afa7b2aff576/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/cv/attempt_0b86b4f1fde640339881afa7b2aff576/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_1/test/attempt_0d5f663e8ea241f9a31adf401a3139a7/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/cv/attempt_c5ff6035b4ec4be5a38d3d06eb413611/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/cv/attempt_c5ff6035b4ec4be5a38d3d06eb413611/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/test/attempt_16d8cf1212564b618601737f5174bcfc/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/test/attempt_16d8cf1212564b618601737f5174bcfc/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/cv/attempt_c5ff6035b4ec4be5a38d3d06eb413611`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/test/attempt_16d8cf1212564b618601737f5174bcfc`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 3.58초, Test 1.10초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.1854, balanced accuracy 0.6367±0.2115, macro-F1 0.6120±0.2210, Failure recall 0.6333±0.4150.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.3750 | 0.3000 | 0.2727 | 0.0000 | 0.6000 | [[0, 3], [2, 3]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6496, macro-F1 0.6465, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5789 | 0.6471 | 0.6111 | 17 |
| Success | 0.7143 | 0.6522 | 0.6818 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 344개, Test 86개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/cv/attempt_c5ff6035b4ec4be5a38d3d06eb413611/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/cv/attempt_c5ff6035b4ec4be5a38d3d06eb413611/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_3/test/attempt_16d8cf1212564b618601737f5174bcfc/test_predictions.csv`.

### group1 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/cv/attempt_78de9322b45142dea423087b80dc1ba8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/cv/attempt_78de9322b45142dea423087b80dc1ba8/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/test/attempt_849e2260d3a44a9388d630de779ad561/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/test/attempt_849e2260d3a44a9388d630de779ad561/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/cv/attempt_78de9322b45142dea423087b80dc1ba8`, Test `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/test/attempt_849e2260d3a44a9388d630de779ad561`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 4.08초, Test 1.19초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.1854, balanced accuracy 0.6367±0.2115, macro-F1 0.6120±0.2210, Failure recall 0.6333±0.4150.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.3750 | 0.3000 | 0.2727 | 0.0000 | 0.6000 | [[0, 3], [2, 3]] | 0.2000 |
| 2 | 3/5 | 0.7500 | 0.8000 | 0.7500 | 1.0000 | 0.6000 | [[3, 0], [2, 3]] | 0.2000 |
| 3 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.5636 | 1.0000 | 0.2500 | [[4, 0], [3, 1]] | 0.2000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6496, macro-F1 0.6465, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [8, 15]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5789 | 0.6471 | 0.6111 | 17 |
| Success | 0.7143 | 0.6522 | 0.6818 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 548개, Test 137개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/cv/attempt_78de9322b45142dea423087b80dc1ba8/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/cv/attempt_78de9322b45142dea423087b80dc1ba8/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group1/rbf_svm/local_time_warp_5/test/attempt_849e2260d3a44a9388d630de779ad561/test_predictions.csv`.

### group2 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/cv/attempt_f9da54e517ce4a58999aee9ee7fe0cbf/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/cv/attempt_f9da54e517ce4a58999aee9ee7fe0cbf/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/test/attempt_dfc6ff2f45724eac8c97feb7916cb32b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/test/attempt_dfc6ff2f45724eac8c97feb7916cb32b/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/cv/attempt_f9da54e517ce4a58999aee9ee7fe0cbf`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/test/attempt_dfc6ff2f45724eac8c97feb7916cb32b`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.43초, Test 1.52초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.7850±0.0962, macro-F1 0.7902±0.1073, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/cv/attempt_f9da54e517ce4a58999aee9ee7fe0cbf/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/cv/attempt_f9da54e517ce4a58999aee9ee7fe0cbf/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/none_0/test/attempt_dfc6ff2f45724eac8c97feb7916cb32b/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/cv/attempt_d53c8b7d6b0a45fa9a52cab5cbb78d58/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/cv/attempt_d53c8b7d6b0a45fa9a52cab5cbb78d58/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/test/attempt_2cc777d1725944cd860e00de2ff5e9e2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/test/attempt_2cc777d1725944cd860e00de2ff5e9e2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/cv/attempt_d53c8b7d6b0a45fa9a52cab5cbb78d58`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/test/attempt_2cc777d1725944cd860e00de2ff5e9e2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.97초, Test 1.58초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.7850±0.0962, macro-F1 0.7902±0.1073, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/cv/attempt_d53c8b7d6b0a45fa9a52cab5cbb78d58/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/cv/attempt_d53c8b7d6b0a45fa9a52cab5cbb78d58/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_1/test/attempt_2cc777d1725944cd860e00de2ff5e9e2/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/cv/attempt_e9d853471afa4be797447b071101fa40/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/cv/attempt_e9d853471afa4be797447b071101fa40/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/test/attempt_a3c189d426924c0a8a66aeb7d3b884ce/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/test/attempt_a3c189d426924c0a8a66aeb7d3b884ce/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/cv/attempt_e9d853471afa4be797447b071101fa40`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/test/attempt_a3c189d426924c0a8a66aeb7d3b884ce`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.38초, Test 1.73초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.7850±0.0962, macro-F1 0.7902±0.1073, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/cv/attempt_e9d853471afa4be797447b071101fa40/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/cv/attempt_e9d853471afa4be797447b071101fa40/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_3/test/attempt_a3c189d426924c0a8a66aeb7d3b884ce/test_predictions.csv`.

### group2 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/cv/attempt_f5e0e98f89be432e95714e48f9735ce9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/cv/attempt_f5e0e98f89be432e95714e48f9735ce9/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/test/attempt_dea252a14f6d428e95c265665908832e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/test/attempt_dea252a14f6d428e95c265665908832e/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/cv/attempt_f5e0e98f89be432e95714e48f9735ce9`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/test/attempt_dea252a14f6d428e95c265665908832e`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.92초, Test 1.85초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.7850±0.0962, macro-F1 0.7902±0.1073, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/cv/attempt_f5e0e98f89be432e95714e48f9735ce9/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/cv/attempt_f5e0e98f89be432e95714e48f9735ce9/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/jittering_5/test/attempt_dea252a14f6d428e95c265665908832e/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/cv/attempt_c77718fd49054fce8545fa6e101fc6ff/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/cv/attempt_c77718fd49054fce8545fa6e101fc6ff/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/test/attempt_2796111a336a48429983aa28ad327a08/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/test/attempt_2796111a336a48429983aa28ad327a08/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/cv/attempt_c77718fd49054fce8545fa6e101fc6ff`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/test/attempt_2796111a336a48429983aa28ad327a08`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.52초, Test 1.82초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8100±0.0720, macro-F1 0.8134±0.0735, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8171, macro-F1 0.8195, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8125 | 0.7647 | 0.7879 | 17 |
| Success | 0.8333 | 0.8696 | 0.8511 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/cv/attempt_c77718fd49054fce8545fa6e101fc6ff/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/cv/attempt_c77718fd49054fce8545fa6e101fc6ff/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/test/attempt_2796111a336a48429983aa28ad327a08/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/cv/attempt_fae65f6d77f04f5a9ee005758fda1223/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/cv/attempt_fae65f6d77f04f5a9ee005758fda1223/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/test/attempt_65b4bc416e314f05a200a248b774df17/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/test/attempt_65b4bc416e314f05a200a248b774df17/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/cv/attempt_fae65f6d77f04f5a9ee005758fda1223`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/test/attempt_65b4bc416e314f05a200a248b774df17`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.24초, Test 1.83초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8050±0.0606, macro-F1 0.8131±0.0659, Failure recall 0.7000±0.0456.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/cv/attempt_fae65f6d77f04f5a9ee005758fda1223/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/cv/attempt_fae65f6d77f04f5a9ee005758fda1223/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_3/test/attempt_65b4bc416e314f05a200a248b774df17/test_predictions.csv`.

### group2 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/cv/attempt_8dbf2f7df8864ee3a15307b62ad739c0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/cv/attempt_8dbf2f7df8864ee3a15307b62ad739c0/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/test/attempt_93674115e34f4eabb8b127e900991786/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/test/attempt_93674115e34f4eabb8b127e900991786/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/cv/attempt_8dbf2f7df8864ee3a15307b62ad739c0`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/test/attempt_93674115e34f4eabb8b127e900991786`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.70초, Test 1.91초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.0685, balanced accuracy 0.8050±0.0606, macro-F1 0.8131±0.0659, Failure recall 0.7000±0.0456.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | — |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |
| 5 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 0.7500 | 1.0000 | [[3, 1], [0, 4]] | — |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/cv/attempt_8dbf2f7df8864ee3a15307b62ad739c0/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/cv/attempt_8dbf2f7df8864ee3a15307b62ad739c0/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_5/test/attempt_93674115e34f4eabb8b127e900991786/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_841a544075104555b6b164a8bc41fab6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_841a544075104555b6b164a8bc41fab6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/test/attempt_df1dae2e97f343eea09feb0acd900e29/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/test/attempt_df1dae2e97f343eea09feb0acd900e29/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_841a544075104555b6b164a8bc41fab6`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/test/attempt_df1dae2e97f343eea09feb0acd900e29`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.99초, Test 1.66초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.7850±0.0962, macro-F1 0.7902±0.1073, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 32개, Test 8개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_841a544075104555b6b164a8bc41fab6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/cv/attempt_841a544075104555b6b164a8bc41fab6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_1/test/attempt_df1dae2e97f343eea09feb0acd900e29/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_09620f4969b94bb3b9da1a1c71fc3b8c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_09620f4969b94bb3b9da1a1c71fc3b8c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/test/attempt_80d5413ae7db461d80ac2e531ce34ab5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/test/attempt_80d5413ae7db461d80ac2e531ce34ab5/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_09620f4969b94bb3b9da1a1c71fc3b8c`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/test/attempt_80d5413ae7db461d80ac2e531ce34ab5`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.44초, Test 1.95초.
- Fold 평균±표본 표준편차 accuracy 0.8000±0.1118, balanced accuracy 0.7850±0.0962, macro-F1 0.7902±0.1073, Failure recall 0.7500±0.1443.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | — |

#### OOF

Accuracy 0.8000, balanced accuracy 0.7954, macro-F1 0.7954, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7647 | 0.7647 | 0.7647 | 17 |
| Success | 0.8261 | 0.8261 | 0.8261 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 88개, Test 22개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_09620f4969b94bb3b9da1a1c71fc3b8c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/cv/attempt_09620f4969b94bb3b9da1a1c71fc3b8c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_3/test/attempt_80d5413ae7db461d80ac2e531ce34ab5/test_predictions.csv`.

### group2 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_f90e0e92a31c4efa9bac319d794cd339/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_f90e0e92a31c4efa9bac319d794cd339/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/test/attempt_eabeaa9fe60e4a28a4b4a78a058f389c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/test/attempt_eabeaa9fe60e4a28a4b4a78a058f389c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_f90e0e92a31c4efa9bac319d794cd339`, Test `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/test/attempt_eabeaa9fe60e4a28a4b4a78a058f389c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.75초, Test 1.89초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1369, balanced accuracy 0.7600±0.1207, macro-F1 0.7640±0.1326, Failure recall 0.7000±0.1826.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | — |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7660, macro-F1 0.7679, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.7059 | 0.7273 | 17 |
| Success | 0.7917 | 0.8261 | 0.8085 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 156개, Test 39개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_f90e0e92a31c4efa9bac319d794cd339/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/cv/attempt_f90e0e92a31c4efa9bac319d794cd339/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/local_time_warp_5/test/attempt_eabeaa9fe60e4a28a4b4a78a058f389c/test_predictions.csv`.

### group2 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/cv/attempt_4746aaab4f59457f9cb3c409c6c1e50f/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/cv/attempt_4746aaab4f59457f9cb3c409c6c1e50f/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/test/attempt_e9705f5b377e43c5bd9ed6b034eda2d3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/test/attempt_e9705f5b377e43c5bd9ed6b034eda2d3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/cv/attempt_4746aaab4f59457f9cb3c409c6c1e50f`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/test/attempt_e9705f5b377e43c5bd9ed6b034eda2d3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 5.50초, Test 1.50초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.2404, balanced accuracy 0.7133±0.2341, macro-F1 0.7144±0.2412, Failure recall 0.6167±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.2500 | 0.5000 | [[1, 3], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7072, macro-F1 0.7103, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7143 | 0.5882 | 0.6452 | 17 |
| Success | 0.7308 | 0.8261 | 0.7755 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/cv/attempt_4746aaab4f59457f9cb3c409c6c1e50f/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/cv/attempt_4746aaab4f59457f9cb3c409c6c1e50f/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/none_0/test/attempt_e9705f5b377e43c5bd9ed6b034eda2d3/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/cv/attempt_14a97fbd50324e87afe9bd22ee87e031/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/cv/attempt_14a97fbd50324e87afe9bd22ee87e031/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/test/attempt_fe4ccb88b7a943b8bc1322ad84332e8a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/test/attempt_fe4ccb88b7a943b8bc1322ad84332e8a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/cv/attempt_14a97fbd50324e87afe9bd22ee87e031`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/test/attempt_fe4ccb88b7a943b8bc1322ad84332e8a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.05초, Test 1.63초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1976, balanced accuracy 0.7383±0.1918, macro-F1 0.7414±0.1956, Failure recall 0.6667±0.2041.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.2000 |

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
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/cv/attempt_14a97fbd50324e87afe9bd22ee87e031/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/cv/attempt_14a97fbd50324e87afe9bd22ee87e031/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_1/test/attempt_fe4ccb88b7a943b8bc1322ad84332e8a/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/cv/attempt_ac006ae80982495db44fb4ee7d204476/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/cv/attempt_ac006ae80982495db44fb4ee7d204476/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/test/attempt_46a3900c13f44ef49fef83cdc0cece8a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/test/attempt_46a3900c13f44ef49fef83cdc0cece8a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/cv/attempt_ac006ae80982495db44fb4ee7d204476`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/test/attempt_46a3900c13f44ef49fef83cdc0cece8a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.43초, Test 1.77초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.2404, balanced accuracy 0.7133±0.2341, macro-F1 0.7144±0.2412, Failure recall 0.6167±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.2500 | 0.5000 | [[1, 3], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7072, macro-F1 0.7103, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7143 | 0.5882 | 0.6452 | 17 |
| Success | 0.7308 | 0.8261 | 0.7755 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/cv/attempt_ac006ae80982495db44fb4ee7d204476/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/cv/attempt_ac006ae80982495db44fb4ee7d204476/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_3/test/attempt_46a3900c13f44ef49fef83cdc0cece8a/test_predictions.csv`.

### group2 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/cv/attempt_580ce3ed83e840ca8bcda6ba2196e960/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/cv/attempt_580ce3ed83e840ca8bcda6ba2196e960/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/test/attempt_4cd296d73b6c485bbbac569000532e19/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/test/attempt_4cd296d73b6c485bbbac569000532e19/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/cv/attempt_580ce3ed83e840ca8bcda6ba2196e960`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/test/attempt_4cd296d73b6c485bbbac569000532e19`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.85초, Test 2.05초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.2271, balanced accuracy 0.6800±0.2244, macro-F1 0.6768±0.2282, Failure recall 0.5500±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.2500 | 0.5000 | [[1, 3], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6777, macro-F1 0.6800, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6923 | 0.5294 | 0.6000 | 17 |
| Success | 0.7037 | 0.8261 | 0.7600 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/cv/attempt_580ce3ed83e840ca8bcda6ba2196e960/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/cv/attempt_580ce3ed83e840ca8bcda6ba2196e960/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/jittering_5/test/attempt_4cd296d73b6c485bbbac569000532e19/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/cv/attempt_8d32908b7d33454a9ed285b07463af3b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/cv/attempt_8d32908b7d33454a9ed285b07463af3b/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/test/attempt_b12caf606bd54da1a8d2f9b4fcb754fb/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/test/attempt_b12caf606bd54da1a8d2f9b4fcb754fb/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/cv/attempt_8d32908b7d33454a9ed285b07463af3b`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/test/attempt_b12caf606bd54da1a8d2f9b4fcb754fb`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.59초, Test 1.73초.
- Fold 평균±표본 표준편차 accuracy 0.8250±0.1118, balanced accuracy 0.8133±0.1114, macro-F1 0.8142±0.1155, Failure recall 0.7167±0.1826.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 0.5000 | 1.0000 | [[2, 2], [0, 4]] | 0.2000 |

#### OOF

Accuracy 0.8250, balanced accuracy 0.8095, macro-F1 0.8157, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [2, 21]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.8571 | 0.7059 | 0.7742 | 17 |
| Success | 0.8077 | 0.9130 | 0.8571 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/cv/attempt_8d32908b7d33454a9ed285b07463af3b/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/cv/attempt_8d32908b7d33454a9ed285b07463af3b/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_1/test/attempt_b12caf606bd54da1a8d2f9b4fcb754fb/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/cv/attempt_e8ffee98b2e34ca7aa30eace6f74a511/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/cv/attempt_e8ffee98b2e34ca7aa30eace6f74a511/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/test/attempt_f2551697fca7496aa4adf99b0e0b56aa/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/test/attempt_f2551697fca7496aa4adf99b0e0b56aa/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/cv/attempt_e8ffee98b2e34ca7aa30eace6f74a511`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/test/attempt_f2551697fca7496aa4adf99b0e0b56aa`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.76초, Test 1.95초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7433±0.1232, macro-F1 0.7398±0.1226, Failure recall 0.6667±0.2041.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.2000 |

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
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/cv/attempt_e8ffee98b2e34ca7aa30eace6f74a511/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/cv/attempt_e8ffee98b2e34ca7aa30eace6f74a511/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_3/test/attempt_f2551697fca7496aa4adf99b0e0b56aa/test_predictions.csv`.

### group2 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/cv/attempt_ff8fd6166fc14457a1c92010fbd0f71a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/cv/attempt_ff8fd6166fc14457a1c92010fbd0f71a/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/test/attempt_de0ed8f111d64b4fbbe58d62abd81c7a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/test/attempt_de0ed8f111d64b4fbbe58d62abd81c7a/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/cv/attempt_ff8fd6166fc14457a1c92010fbd0f71a`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/test/attempt_de0ed8f111d64b4fbbe58d62abd81c7a`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.80초, Test 2.00초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1896, balanced accuracy 0.6933±0.1862, macro-F1 0.6855±0.1926, Failure recall 0.6167±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.2000 |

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

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/cv/attempt_ff8fd6166fc14457a1c92010fbd0f71a/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/cv/attempt_ff8fd6166fc14457a1c92010fbd0f71a/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/test/attempt_de0ed8f111d64b4fbbe58d62abd81c7a/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/cv/attempt_d38e506e63aa4e83bdac763b8f892e2c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/cv/attempt_d38e506e63aa4e83bdac763b8f892e2c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/test/attempt_c02d28274a4842c98f80427d1b3b85b2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/test/attempt_c02d28274a4842c98f80427d1b3b85b2/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/cv/attempt_d38e506e63aa4e83bdac763b8f892e2c`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/test/attempt_c02d28274a4842c98f80427d1b3b85b2`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.11초, Test 1.75초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.2236, balanced accuracy 0.7133±0.2168, macro-F1 0.7109±0.2285, Failure recall 0.6167±0.2739.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7072, macro-F1 0.7103, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [4, 19]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7143 | 0.5882 | 0.6452 | 17 |
| Success | 0.7308 | 0.8261 | 0.7755 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 32개, Test 8개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/cv/attempt_d38e506e63aa4e83bdac763b8f892e2c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/cv/attempt_d38e506e63aa4e83bdac763b8f892e2c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_1/test/attempt_c02d28274a4842c98f80427d1b3b85b2/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/cv/attempt_cf6c9fedd02e4e708137b745b32d46c0/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/cv/attempt_cf6c9fedd02e4e708137b745b32d46c0/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/test/attempt_1439fa53a8c94849a7677c48ab922292/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/test/attempt_1439fa53a8c94849a7677c48ab922292/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/cv/attempt_cf6c9fedd02e4e708137b745b32d46c0`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/test/attempt_1439fa53a8c94849a7677c48ab922292`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 6.40초, Test 1.87초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.2236, balanced accuracy 0.7133±0.2168, macro-F1 0.7042±0.2365, Failure recall 0.5667±0.3195.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.6995, macro-F1 0.7025, Failure recall 0.5294.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[9, 8], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7500 | 0.5294 | 0.6207 | 17 |
| Success | 0.7143 | 0.8696 | 0.7843 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 88개, Test 22개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/cv/attempt_cf6c9fedd02e4e708137b745b32d46c0/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/cv/attempt_cf6c9fedd02e4e708137b745b32d46c0/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_3/test/attempt_1439fa53a8c94849a7677c48ab922292/test_predictions.csv`.

### group2 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/cv/attempt_eb29e884001843d7bc51c22ada3ef8d4/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/cv/attempt_eb29e884001843d7bc51c22ada3ef8d4/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/test/attempt_ac56c1efdaa54f9586a88ca2249426c3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/test/attempt_ac56c1efdaa54f9586a88ca2249426c3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/cv/attempt_eb29e884001843d7bc51c22ada3ef8d4`, Test `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/test/attempt_ac56c1efdaa54f9586a88ca2249426c3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.28초, Test 1.93초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.2092, balanced accuracy 0.6800±0.2063, macro-F1 0.6667±0.2211, Failure recall 0.5000±0.3281.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | 0.2000 |
| 2 | 3/5 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | [[3, 0], [0, 5]] | 0.2000 |
| 3 | 3/5 | 0.7500 | 0.7333 | 0.7333 | 0.6667 | 0.8000 | [[2, 1], [1, 4]] | 0.2000 |
| 4 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.4667 | 0.2500 | 0.7500 | [[1, 3], [1, 3]] | 0.2000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6701, macro-F1 0.6703, Failure recall 0.4706.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[8, 9], [3, 20]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7273 | 0.4706 | 0.5714 | 17 |
| Success | 0.6897 | 0.8696 | 0.7692 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma 0.2000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 156개, Test 39개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/cv/attempt_eb29e884001843d7bc51c22ada3ef8d4/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/cv/attempt_eb29e884001843d7bc51c22ada3ef8d4/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group2/rbf_svm/local_time_warp_5/test/attempt_ac56c1efdaa54f9586a88ca2249426c3/test_predictions.csv`.

### group3 / logistic_regression_l2 / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/cv/attempt_6d2f98e32d7c4308ab3781657476a55e/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/cv/attempt_6d2f98e32d7c4308ab3781657476a55e/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/test/attempt_e19344ee5d8340b982baab4d33bab1d3/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/test/attempt_e19344ee5d8340b982baab4d33bab1d3/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/cv/attempt_6d2f98e32d7c4308ab3781657476a55e`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/test/attempt_e19344ee5d8340b982baab4d33bab1d3`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.52초, Test 2.16초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1369, balanced accuracy 0.7067±0.1379, macro-F1 0.7059±0.1461, Failure recall 0.6833±0.2386.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7225, macro-F1 0.7206, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.7059 | 0.6857 | 17 |
| Success | 0.7727 | 0.7391 | 0.7556 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/cv/attempt_6d2f98e32d7c4308ab3781657476a55e/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/cv/attempt_6d2f98e32d7c4308ab3781657476a55e/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/none_0/test/attempt_e19344ee5d8340b982baab4d33bab1d3/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/cv/attempt_472327d9d69d434ba30af691ca550dd6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/cv/attempt_472327d9d69d434ba30af691ca550dd6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/test/attempt_249d7b14eefc430097dd632a72c144b4/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/test/attempt_249d7b14eefc430097dd632a72c144b4/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/cv/attempt_472327d9d69d434ba30af691ca550dd6`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/test/attempt_249d7b14eefc430097dd632a72c144b4`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.13초, Test 2.23초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.6733±0.1184, macro-F1 0.6683±0.1201, Failure recall 0.6167±0.2863.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6931, macro-F1 0.6931, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6471 | 0.6471 | 0.6471 | 17 |
| Success | 0.7391 | 0.7391 | 0.7391 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/cv/attempt_472327d9d69d434ba30af691ca550dd6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/cv/attempt_472327d9d69d434ba30af691ca550dd6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_1/test/attempt_249d7b14eefc430097dd632a72c144b4/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/cv/attempt_35b5871aac744dbe891c0bf49731e159/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/cv/attempt_35b5871aac744dbe891c0bf49731e159/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/test/attempt_1244c09449c1428c8f39b9bc89b78a72/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/test/attempt_1244c09449c1428c8f39b9bc89b78a72/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/cv/attempt_35b5871aac744dbe891c0bf49731e159`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/test/attempt_1244c09449c1428c8f39b9bc89b78a72`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.28초, Test 2.59초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.6733±0.1184, macro-F1 0.6683±0.1201, Failure recall 0.6167±0.2863.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6931, macro-F1 0.6931, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6471 | 0.6471 | 0.6471 | 17 |
| Success | 0.7391 | 0.7391 | 0.7391 | 23 |

#### Test

Accuracy 0.8750, balanced accuracy 0.8750, macro-F1 0.8730, Failure recall 0.7500.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[3, 1], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.7500 | 0.8571 | 4 |
| Success | 0.8000 | 1.0000 | 0.8889 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/cv/attempt_35b5871aac744dbe891c0bf49731e159/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/cv/attempt_35b5871aac744dbe891c0bf49731e159/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_3/test/attempt_1244c09449c1428c8f39b9bc89b78a72/test_predictions.csv`.

### group3 / logistic_regression_l2 / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/cv/attempt_e53eb63cb0e048dfb3f0c416aa4aeec2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/cv/attempt_e53eb63cb0e048dfb3f0c416aa4aeec2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/test/attempt_47d5a330e0d7495f979ac1bb5a85cca4/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/test/attempt_47d5a330e0d7495f979ac1bb5a85cca4/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/cv/attempt_e53eb63cb0e048dfb3f0c416aa4aeec2`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/test/attempt_47d5a330e0d7495f979ac1bb5a85cca4`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.40초, Test 2.58초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.6733±0.1184, macro-F1 0.6683±0.1201, Failure recall 0.6167±0.2863.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6931, macro-F1 0.6931, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6471 | 0.6471 | 0.6471 | 17 |
| Success | 0.7391 | 0.7391 | 0.7391 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/cv/attempt_e53eb63cb0e048dfb3f0c416aa4aeec2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/cv/attempt_e53eb63cb0e048dfb3f0c416aa4aeec2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/jittering_5/test/attempt_47d5a330e0d7495f979ac1bb5a85cca4/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/cv/attempt_6b5bbb85f8c24a0591c6e0f6fb978807/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/cv/attempt_6b5bbb85f8c24a0591c6e0f6fb978807/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/test/attempt_7334307ba83249f5b650d89a607a87e8/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/test/attempt_7334307ba83249f5b650d89a607a87e8/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/cv/attempt_6b5bbb85f8c24a0591c6e0f6fb978807`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/test/attempt_7334307ba83249f5b650d89a607a87e8`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.29초, Test 2.20초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1369, balanced accuracy 0.7067±0.1379, macro-F1 0.7059±0.1461, Failure recall 0.6833±0.2386.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7225, macro-F1 0.7206, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.7059 | 0.6857 | 17 |
| Success | 0.7727 | 0.7391 | 0.7556 | 23 |

#### Test

Accuracy 0.6250, balanced accuracy 0.6250, macro-F1 0.6190, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [1, 3]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.5000 | 0.5714 | 4 |
| Success | 0.6000 | 0.7500 | 0.6667 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/cv/attempt_6b5bbb85f8c24a0591c6e0f6fb978807/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/cv/attempt_6b5bbb85f8c24a0591c6e0f6fb978807/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_1/test/attempt_7334307ba83249f5b650d89a607a87e8/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/cv/attempt_e47e38a2ca7548cc9ec123d7242ecc4c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/cv/attempt_e47e38a2ca7548cc9ec123d7242ecc4c/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/test/attempt_9cddf83465c14d9a8a1cf413cc6eb829/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/test/attempt_9cddf83465c14d9a8a1cf413cc6eb829/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/cv/attempt_e47e38a2ca7548cc9ec123d7242ecc4c`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/test/attempt_9cddf83465c14d9a8a1cf413cc6eb829`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.93초, Test 2.22초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1369, balanced accuracy 0.7067±0.1379, macro-F1 0.7059±0.1461, Failure recall 0.6833±0.2386.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7225, macro-F1 0.7206, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.7059 | 0.6857 | 17 |
| Success | 0.7727 | 0.7391 | 0.7556 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/cv/attempt_e47e38a2ca7548cc9ec123d7242ecc4c/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/cv/attempt_e47e38a2ca7548cc9ec123d7242ecc4c/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_3/test/attempt_9cddf83465c14d9a8a1cf413cc6eb829/test_predictions.csv`.

### group3 / logistic_regression_l2 / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/cv/attempt_7ba22f6561a6497b9e8de30907c7d984/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/cv/attempt_7ba22f6561a6497b9e8de30907c7d984/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/test/attempt_980be25ededc4a99877629939473d039/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/test/attempt_980be25ededc4a99877629939473d039/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/cv/attempt_7ba22f6561a6497b9e8de30907c7d984`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/test/attempt_980be25ededc4a99877629939473d039`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.13초, Test 2.45초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1369, balanced accuracy 0.7067±0.1379, macro-F1 0.7059±0.1461, Failure recall 0.6833±0.2386.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7225, macro-F1 0.7206, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.7059 | 0.6857 | 17 |
| Success | 0.7727 | 0.7391 | 0.7556 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/cv/attempt_7ba22f6561a6497b9e8de30907c7d984/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/cv/attempt_7ba22f6561a6497b9e8de30907c7d984/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/test/attempt_980be25ededc4a99877629939473d039/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_fad219aa7d05433fa4cfccdf4fb6481b/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_fad219aa7d05433fa4cfccdf4fb6481b/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/test/attempt_8cbd0ba4086f438fae90ac096a28cdd9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/test/attempt_8cbd0ba4086f438fae90ac096a28cdd9/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_fad219aa7d05433fa4cfccdf4fb6481b`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/test/attempt_8cbd0ba4086f438fae90ac096a28cdd9`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.24초, Test 2.17초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.1118, balanced accuracy 0.6733±0.1184, macro-F1 0.6683±0.1201, Failure recall 0.6167±0.2863.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | — |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6931, macro-F1 0.6931, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6471 | 0.6471 | 0.6471 | 17 |
| Success | 0.7391 | 0.7391 | 0.7391 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 16개, Test 4개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_fad219aa7d05433fa4cfccdf4fb6481b/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/cv/attempt_fad219aa7d05433fa4cfccdf4fb6481b/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_1/test/attempt_8cbd0ba4086f438fae90ac096a28cdd9/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_7f996028e7ef440fbb092c2da8d10344/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_7f996028e7ef440fbb092c2da8d10344/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/test/attempt_8e7175a4da6d4cfaa4e57c6dba3fd7c9/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/test/attempt_8e7175a4da6d4cfaa4e57c6dba3fd7c9/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_7f996028e7ef440fbb092c2da8d10344`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/test/attempt_8e7175a4da6d4cfaa4e57c6dba3fd7c9`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.72초, Test 2.26초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6483±0.1420, macro-F1 0.6445±0.1421, Failure recall 0.5667±0.2789.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6637, macro-F1 0.6647, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6250 | 0.5882 | 0.6061 | 17 |
| Success | 0.7083 | 0.7391 | 0.7234 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_7f996028e7ef440fbb092c2da8d10344/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/cv/attempt_7f996028e7ef440fbb092c2da8d10344/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_3/test/attempt_8e7175a4da6d4cfaa4e57c6dba3fd7c9/test_predictions.csv`.

### group3 / logistic_regression_l2 / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_589e3b1518384b74bcd91b076b70a458/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_589e3b1518384b74bcd91b076b70a458/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/test/attempt_b25c9e337041421b80b2d746de4acaff/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/test/attempt_b25c9e337041421b80b2d746de4acaff/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_589e3b1518384b74bcd91b076b70a458`, Test `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/test/attempt_b25c9e337041421b80b2d746de4acaff`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 9.33초, Test 2.33초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.1425, balanced accuracy 0.6483±0.1420, macro-F1 0.6445±0.1421, Failure recall 0.5667±0.2789.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.7500 | 0.6667 | 0.6667 | 0.3333 | 1.0000 | [[1, 2], [0, 5]] | — |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | — |
| 3 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | — |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | — |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | — |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6637, macro-F1 0.6647, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6250 | 0.5882 | 0.6061 | 17 |
| Success | 0.7083 | 0.7391 | 0.7234 | 23 |

#### Test

Accuracy 1.0000, balanced accuracy 1.0000, macro-F1 1.0000, Failure recall 1.0000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[4, 0], [0, 4]]. 실제 RBF gamma —.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 1.0000 | 1.0000 | 4 |
| Success | 1.0000 | 1.0000 | 1.0000 | 4 |

동일 특징으로 기록한 증강 행 CV 60개, Test 15개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_589e3b1518384b74bcd91b076b70a458/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/cv/attempt_589e3b1518384b74bcd91b076b70a458/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/local_time_warp_5/test/attempt_b25c9e337041421b80b2d746de4acaff/test_predictions.csv`.

### group3 / rbf_svm / none copies=0

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/cv/attempt_cc3ac99f7715482cb219f6db88ccb0d6/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/cv/attempt_cc3ac99f7715482cb219f6db88ccb0d6/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/test/attempt_e668685cba4f4c9ba905af87bbeaf11d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/test/attempt_e668685cba4f4c9ba905af87bbeaf11d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/cv/attempt_cc3ac99f7715482cb219f6db88ccb0d6`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/test/attempt_e668685cba4f4c9ba905af87bbeaf11d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.74초, Test 2.05초.
- Fold 평균±표본 표준편차 accuracy 0.7250±0.1630, balanced accuracy 0.7150±0.1726, macro-F1 0.7093±0.1699, Failure recall 0.7000±0.2981.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.5000 | 0.4667 | 0.4667 | 0.3333 | 0.6000 | [[1, 2], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.7500 | 0.7500 | 0.7333 | 1.0000 | 0.5000 | [[4, 0], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7250, balanced accuracy 0.7225, macro-F1 0.7206, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6667 | 0.7059 | 0.6857 | 17 |
| Success | 0.7727 | 0.7391 | 0.7556 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/cv/attempt_cc3ac99f7715482cb219f6db88ccb0d6/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/cv/attempt_cc3ac99f7715482cb219f6db88ccb0d6/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/none_0/test/attempt_e668685cba4f4c9ba905af87bbeaf11d/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/cv/attempt_eeea2727486544a498fcc5a4fc35524a/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/cv/attempt_eeea2727486544a498fcc5a4fc35524a/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/test/attempt_f6a0528c64504b14946a79a1b5b2b288/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/test/attempt_f6a0528c64504b14946a79a1b5b2b288/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/cv/attempt_eeea2727486544a498fcc5a4fc35524a`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/test/attempt_f6a0528c64504b14946a79a1b5b2b288`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.86초, Test 2.14초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1250, balanced accuracy 0.7483±0.1211, macro-F1 0.7431±0.1226, Failure recall 0.7667±0.1369.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/cv/attempt_eeea2727486544a498fcc5a4fc35524a/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/cv/attempt_eeea2727486544a498fcc5a4fc35524a/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/test/attempt_f6a0528c64504b14946a79a1b5b2b288/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/cv/attempt_1f8021a4f90141e6a295e5f3f80c4f52/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/cv/attempt_1f8021a4f90141e6a295e5f3f80c4f52/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/test/attempt_cf3b071de26f42de8b60f789ec42f7b5/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/test/attempt_cf3b071de26f42de8b60f789ec42f7b5/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/cv/attempt_1f8021a4f90141e6a295e5f3f80c4f52`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/test/attempt_cf3b071de26f42de8b60f789ec42f7b5`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.32초, Test 2.30초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.2092, balanced accuracy 0.6983±0.2064, macro-F1 0.6923±0.2090, Failure recall 0.6667±0.2700.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.3750 | 0.3750 | 0.3651 | 0.2500 | 0.5000 | [[1, 3], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.6931, macro-F1 0.6931, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6471 | 0.6471 | 0.6471 | 17 |
| Success | 0.7391 | 0.7391 | 0.7391 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/cv/attempt_1f8021a4f90141e6a295e5f3f80c4f52/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/cv/attempt_1f8021a4f90141e6a295e5f3f80c4f52/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_3/test/attempt_cf3b071de26f42de8b60f789ec42f7b5/test_predictions.csv`.

### group3 / rbf_svm / jittering copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/cv/attempt_5e649c7ede3a4dfda77a8634c7ab77ed/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/cv/attempt_5e649c7ede3a4dfda77a8634c7ab77ed/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/test/attempt_0a1834a686a9495d9fb785212ea99568/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/test/attempt_0a1834a686a9495d9fb785212ea99568/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/cv/attempt_5e649c7ede3a4dfda77a8634c7ab77ed`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/test/attempt_0a1834a686a9495d9fb785212ea99568`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 10.72초, Test 2.34초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.2739, balanced accuracy 0.6983±0.2717, macro-F1 0.6939±0.2705, Failure recall 0.7167±0.3096.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.2500 | 0.2500 | 0.2500 | 0.2500 | 0.2500 | [[1, 3], [3, 1]] | 0.1000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.7008, macro-F1 0.6970, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6316 | 0.7059 | 0.6667 | 17 |
| Success | 0.7619 | 0.6957 | 0.7273 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/cv/attempt_5e649c7ede3a4dfda77a8634c7ab77ed/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/cv/attempt_5e649c7ede3a4dfda77a8634c7ab77ed/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_5/test/attempt_0a1834a686a9495d9fb785212ea99568/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/cv/attempt_6b56b4b241364e81b6bbcc9bf70313ae/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/cv/attempt_6b56b4b241364e81b6bbcc9bf70313ae/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/test/attempt_ceac3ceaeb2f49ee859a26b767e17467/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/test/attempt_ceac3ceaeb2f49ee859a26b767e17467/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/cv/attempt_6b56b4b241364e81b6bbcc9bf70313ae`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/test/attempt_ceac3ceaeb2f49ee859a26b767e17467`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.25초, Test 2.08초.
- Fold 평균±표본 표준편차 accuracy 0.7750±0.1369, balanced accuracy 0.7600±0.1531, macro-F1 0.7567±0.1524, Failure recall 0.7500±0.2764.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.6250 | 0.5667 | 0.5636 | 0.3333 | 0.8000 | [[1, 2], [1, 4]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7750, balanced accuracy 0.7737, macro-F1 0.7714, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [5, 18]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.7222 | 0.7647 | 0.7429 | 17 |
| Success | 0.8182 | 0.7826 | 0.8000 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/cv/attempt_6b56b4b241364e81b6bbcc9bf70313ae/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/cv/attempt_6b56b4b241364e81b6bbcc9bf70313ae/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_1/test/attempt_ceac3ceaeb2f49ee859a26b767e17467/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/cv/attempt_908196c6a51a47ed8b7f0259a8bd84e1/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/cv/attempt_908196c6a51a47ed8b7f0259a8bd84e1/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/test/attempt_5a408480fbdb49a3aee16e30f20d9f7d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/test/attempt_5a408480fbdb49a3aee16e30f20d9f7d/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/cv/attempt_908196c6a51a47ed8b7f0259a8bd84e1`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/test/attempt_5a408480fbdb49a3aee16e30f20d9f7d`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.57초, Test 2.19초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1768, balanced accuracy 0.7483±0.1740, macro-F1 0.7439±0.1737, Failure recall 0.7667±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/cv/attempt_908196c6a51a47ed8b7f0259a8bd84e1/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/cv/attempt_908196c6a51a47ed8b7f0259a8bd84e1/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_3/test/attempt_5a408480fbdb49a3aee16e30f20d9f7d/test_predictions.csv`.

### group3 / rbf_svm / smooth copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/cv/attempt_774988bb96934e0ab64c4c51b5a21096/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/cv/attempt_774988bb96934e0ab64c4c51b5a21096/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/test/attempt_4236714fea8a43bfbde08a1e59fe5cf7/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/test/attempt_4236714fea8a43bfbde08a1e59fe5cf7/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/cv/attempt_774988bb96934e0ab64c4c51b5a21096`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/test/attempt_4236714fea8a43bfbde08a1e59fe5cf7`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.72초, Test 2.34초.
- Fold 평균±표본 표준편차 accuracy 0.7500±0.1768, balanced accuracy 0.7483±0.1740, macro-F1 0.7439±0.1737, Failure recall 0.7667±0.2236.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.6250 | 0.6333 | 0.6190 | 0.6667 | 0.6000 | [[2, 1], [2, 3]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.8750 | 0.8750 | 0.8730 | 1.0000 | 0.7500 | [[4, 0], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7500, balanced accuracy 0.7519, macro-F1 0.7475, Failure recall 0.7647.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[13, 4], [6, 17]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6842 | 0.7647 | 0.7222 | 17 |
| Success | 0.8095 | 0.7391 | 0.7727 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 0개, Test 0개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/cv/attempt_774988bb96934e0ab64c4c51b5a21096/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/cv/attempt_774988bb96934e0ab64c4c51b5a21096/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/smooth_5/test/attempt_4236714fea8a43bfbde08a1e59fe5cf7/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=1

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/cv/attempt_8e17c00d78454c10915e3260b3bd5fd2/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/cv/attempt_8e17c00d78454c10915e3260b3bd5fd2/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/test/attempt_78a93113cab34dcdbd1417078260611c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/test/attempt_78a93113cab34dcdbd1417078260611c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/cv/attempt_8e17c00d78454c10915e3260b3bd5fd2`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/test/attempt_78a93113cab34dcdbd1417078260611c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 7.91초, Test 2.10초.
- Fold 평균±표본 표준편차 accuracy 0.7000±0.2092, balanced accuracy 0.6950±0.2103, macro-F1 0.6923±0.2090, Failure recall 0.7000±0.2401.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.3750 | 0.3667 | 0.3651 | 0.3333 | 0.4000 | [[1, 2], [3, 2]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | 0.7500 | [[3, 1], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.7000, balanced accuracy 0.7008, macro-F1 0.6970, Failure recall 0.7059.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[12, 5], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6316 | 0.7059 | 0.6667 | 17 |
| Success | 0.7619 | 0.6957 | 0.7273 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 16개, Test 4개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/cv/attempt_8e17c00d78454c10915e3260b3bd5fd2/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/cv/attempt_8e17c00d78454c10915e3260b3bd5fd2/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_1/test/attempt_78a93113cab34dcdbd1417078260611c/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=3

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/cv/attempt_d1b6131edab84a90ae46e1d6f9e0ad6d/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/cv/attempt_d1b6131edab84a90ae46e1d6f9e0ad6d/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/test/attempt_84c24e422a6348cb9a620e81465f7657/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/test/attempt_84c24e422a6348cb9a620e81465f7657/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/cv/attempt_d1b6131edab84a90ae46e1d6f9e0ad6d`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/test/attempt_84c24e422a6348cb9a620e81465f7657`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 8.33초, Test 2.27초.
- Fold 평균±표본 표준편차 accuracy 0.6750±0.2092, balanced accuracy 0.6700±0.2095, macro-F1 0.6661±0.2082, Failure recall 0.6500±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.3750 | 0.3667 | 0.3651 | 0.3333 | 0.4000 | [[1, 2], [3, 2]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.7500 | 0.5000 | [[3, 1], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.6750, balanced accuracy 0.6714, macro-F1 0.6698, Failure recall 0.6471.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[11, 6], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.6111 | 0.6471 | 0.6286 | 17 |
| Success | 0.7273 | 0.6957 | 0.7111 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 36개, Test 9개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/cv/attempt_d1b6131edab84a90ae46e1d6f9e0ad6d/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/cv/attempt_d1b6131edab84a90ae46e1d6f9e0ad6d/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/test/attempt_84c24e422a6348cb9a620e81465f7657/test_predictions.csv`.

### group3 / rbf_svm / local_time_warp copies=5

- CV 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/cv/attempt_b6f151d0782b4dbba5c7e4f30518f3fb/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/cv/attempt_b6f151d0782b4dbba5c7e4f30518f3fb/experiment_log.md`.
- Test 설정 파일 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/test/attempt_0114067396434bd2a583c8bb0346548c/experiment_config.json`, 로그 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/test/attempt_0114067396434bd2a583c8bb0346548c/experiment_log.md`.
- 결과 폴더 CV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/cv/attempt_b6f151d0782b4dbba5c7e4f30518f3fb`, Test `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/test/attempt_0114067396434bd2a583c8bb0346548c`.
- 실행 방식 CV batch, Test batch.
- 소요 시간 CV 10.38초, Test 2.28초.
- Fold 평균±표본 표준편차 accuracy 0.6500±0.2236, balanced accuracy 0.6450±0.2233, macro-F1 0.6423±0.2213, Failure recall 0.6000±0.2528.

| Fold | Failure/Success 수 | Accuracy | Balanced accuracy | Macro-F1 | Failure recall | Success recall | 혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] | 실제 gamma |
|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | 3/5 | 0.8750 | 0.8333 | 0.8545 | 0.6667 | 1.0000 | [[2, 1], [0, 5]] | 0.1000 |
| 2 | 3/5 | 0.3750 | 0.3667 | 0.3651 | 0.3333 | 0.4000 | [[1, 2], [3, 2]] | 0.1000 |
| 3 | 3/5 | 0.8750 | 0.9000 | 0.8730 | 1.0000 | 0.8000 | [[3, 0], [1, 4]] | 0.1000 |
| 4 | 4/4 | 0.6250 | 0.6250 | 0.6190 | 0.5000 | 0.7500 | [[2, 2], [1, 3]] | 0.1000 |
| 5 | 4/4 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | 0.5000 | [[2, 2], [2, 2]] | 0.1000 |

#### OOF

Accuracy 0.6500, balanced accuracy 0.6419, macro-F1 0.6419, Failure recall 0.5882.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[10, 7], [7, 16]].

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 0.5882 | 0.5882 | 0.5882 | 17 |
| Success | 0.6957 | 0.6957 | 0.6957 | 23 |

#### Test

Accuracy 0.7500, balanced accuracy 0.7500, macro-F1 0.7333, Failure recall 0.5000.
혼동행렬 실제=[Failure, Success], 예측=[Failure, Success] [[2, 2], [0, 4]]. 실제 RBF gamma 0.1000.

| 클래스 | Precision | Recall | F1 | Support |
|---|---:|---:|---:|---:|
| Failure | 1.0000 | 0.5000 | 0.6667 | 4 |
| Success | 0.6667 | 1.0000 | 0.8000 | 4 |

동일 특징으로 기록한 증강 행 CV 60개, Test 15개. 이 복제본은 학습 행에 포함했습니다.
OOF CSV `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/cv/attempt_b6f151d0782b4dbba5c7e4f30518f3fb/oof_predictions.csv`, Fold 지표 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/cv/attempt_b6f151d0782b4dbba5c7e4f30518f3fb/cv_metrics.csv`, Test 예측 `outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_5/test/attempt_0114067396434bd2a583c8bb0346548c/test_predictions.csv`.

## 실패, 재시도 및 누락

실패한 시도와 누락된 조건이 없습니다.
완료 조건 60/60, CV 60/60, Test 60/60. 결과 파일 해시 및 저장 지표와 예측 재계산 결과의 일치 검증을 통과했습니다.

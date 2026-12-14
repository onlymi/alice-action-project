# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1677<br>범위: 0.5000~0.8750 | 0.5500 ± 0.1425<br>범위: 0.3750~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.7750 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7000 ± 0.2092<br>범위: 0.3750~0.8750 |
| B_baseline_plus_finger_opening_progress_rate_10 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5500 ± 0.0685<br>범위: 0.5000~0.6250 | 0.7500 ± 0.0884<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.6500 ± 0.2236<br>범위: 0.3750~0.8750 | 0.6500 ± 0.2710<br>범위: 0.2500~0.8750 | 0.6500 ± 0.1854<br>범위: 0.3750~0.8750 | 0.5250 ± 0.1369<br>범위: 0.3750~0.6250 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.8500 ± 0.1630<br>범위: 0.6250~1.0000 | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1677<br>범위: 0.5000~0.8750 | 0.8500 ± 0.1630<br>범위: 0.6250~1.0000 | 0.6500 ± 0.2054<br>범위: 0.3750~0.8750 | 0.5500 ± 0.0685<br>범위: 0.5000~0.6250 | 0.6750 ± 0.1677<br>범위: 0.5000~0.8750 | 0.7000 ± 0.2092<br>범위: 0.3750~0.8750 | 0.7500 ± 0.1976<br>범위: 0.5000~1.0000 | 0.6250 ± 0.2652<br>범위: 0.2500~0.8750 | 0.6000 ± 0.2054<br>범위: 0.3750~0.8750 | 0.5250 ± 0.1369<br>범위: 0.3750~0.6250 | 0.6000 ± 0.1369<br>범위: 0.5000~0.7500 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.7500 ± 0.1976<br>범위: 0.5000~1.0000 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.7750 ± 0.1630<br>범위: 0.6250~1.0000 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5250 ± 0.1046<br>범위: 0.3750~0.6250 | 0.6750 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.6500 ± 0.2710<br>범위: 0.2500~0.8750 | 0.7000 ± 0.1677<br>범위: 0.5000~0.8750 | 0.5250 ± 0.1369<br>범위: 0.3750~0.6250 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.8250 ± 0.1677<br>범위: 0.6250~1.0000 | 0.7000 ± 0.1677<br>범위: 0.5000~0.8750 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7150 ± 0.1146<br>범위: 0.5667~0.8333 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.6250 ± 0.1605<br>범위: 0.5000~0.9000 | 0.6783 ± 0.1178<br>범위: 0.5000~0.8000 | 0.6867 ± 0.0828<br>범위: 0.5667~0.7500 | 0.7200 ± 0.1256<br>범위: 0.5667~0.8750 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.7433 ± 0.1232<br>범위: 0.6250~0.9000 | 0.6700 ± 0.1827<br>범위: 0.4667~0.9000 | 0.5417 ± 0.1158<br>범위: 0.3750~0.6667 | 0.6700 ± 0.1293<br>범위: 0.5000~0.8000 | 0.7783 ± 0.1325<br>범위: 0.5667~0.9000 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.6850 ± 0.2136<br>범위: 0.3750~0.9000 |
| B_baseline_plus_finger_opening_progress_rate_10 | 0.7283 ± 0.1341<br>범위: 0.5667~0.9000 | 0.7083 ± 0.1280<br>범위: 0.5667~0.9000 | 0.7483 ± 0.1535<br>범위: 0.5667~0.9000 | 0.6750 ± 0.1505<br>범위: 0.5333~0.9000 | 0.5067 ± 0.0149<br>범위: 0.5000~0.5333 | 0.7533 ± 0.1210<br>범위: 0.5667~0.9000 | 0.7233 ± 0.1630<br>범위: 0.5667~0.9000 | 0.6483 ± 0.2398<br>범위: 0.3750~0.9000 | 0.6567 ± 0.2803<br>범위: 0.2500~0.9000 | 0.6533 ± 0.2050<br>범위: 0.3750~0.9000 | 0.4900 ± 0.1151<br>범위: 0.3750~0.6333 | 0.6100 ± 0.1090<br>범위: 0.5000~0.7500 | 0.6783 ± 0.1666<br>범위: 0.5000~0.9000 | 0.8383 ± 0.1839<br>범위: 0.5667~1.0000 | 0.6817 ± 0.1762<br>범위: 0.4000~0.8333 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | 0.6950 ± 0.1924<br>범위: 0.4000~0.9000 | 0.6700 ± 0.2110<br>범위: 0.4000~0.9000 | 0.8383 ± 0.1839<br>범위: 0.5667~1.0000 | 0.6633 ± 0.1924<br>범위: 0.4333~0.9000 | 0.5067 ± 0.0149<br>범위: 0.5000~0.5333 | 0.6700 ± 0.2110<br>범위: 0.4000~0.9000 | 0.6950 ± 0.2490<br>범위: 0.3000~0.9000 | 0.7350 ± 0.2356<br>범위: 0.4000~1.0000 | 0.6233 ± 0.2788<br>범위: 0.2500~0.9000 | 0.6000 ± 0.2449<br>범위: 0.3000~0.9000 | 0.4900 ± 0.1151<br>범위: 0.3750~0.6333 | 0.5833 ± 0.1795<br>범위: 0.4000~0.8000 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.7350 ± 0.2356<br>범위: 0.4000~1.0000 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.6883 ± 0.0701<br>범위: 0.6000~0.7500 | 0.7683 ± 0.1820<br>범위: 0.5667~1.0000 | 0.6700 ± 0.1583<br>범위: 0.5000~0.9000 | 0.4867 ± 0.0298<br>범위: 0.4333~0.5000 | 0.6750 ± 0.0773<br>범위: 0.5667~0.7500 | 0.7233 ± 0.1630<br>범위: 0.5667~0.9000 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.6567 ± 0.2803<br>범위: 0.2500~0.9000 | 0.6983 ± 0.1893<br>범위: 0.5000~0.9000 | 0.4900 ± 0.1151<br>범위: 0.3750~0.6333 | 0.6433 ± 0.1051<br>범위: 0.5000~0.7500 | 0.7933 ± 0.1652<br>범위: 0.5667~1.0000 | 0.8133 ± 0.1861<br>범위: 0.5667~1.0000 | 0.6767 ± 0.1977<br>범위: 0.4000~0.9000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7041 ± 0.1146<br>범위: 0.5636~0.8545 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.5934 ± 0.1618<br>범위: 0.4667~0.8730 | 0.6338 ± 0.1759<br>범위: 0.3333~0.7500 | 0.6765 ± 0.0802<br>범위: 0.5636~0.7333 | 0.7078 ± 0.1208<br>범위: 0.5636~0.8730 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.7398 ± 0.1226<br>범위: 0.6190~0.8730 | 0.6579 ± 0.1827<br>범위: 0.4667~0.8730 | 0.5117 ± 0.1524<br>범위: 0.2727~0.6667 | 0.6561 ± 0.1158<br>범위: 0.5000~0.7500 | 0.7586 ± 0.1274<br>범위: 0.5636~0.8730 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.6779 ± 0.2140<br>범위: 0.3651~0.8730 |
| B_baseline_plus_finger_opening_progress_rate_10 | 0.7078 ± 0.1208<br>범위: 0.5636~0.8730 | 0.6705 ± 0.1327<br>범위: 0.5636~0.8730 | 0.7213 ± 0.1548<br>범위: 0.5636~0.8730 | 0.6467 ± 0.1533<br>범위: 0.5000~0.8730 | 0.3872 ± 0.0681<br>범위: 0.3333~0.5000 | 0.7307 ± 0.1102<br>범위: 0.5636~0.8730 | 0.7096 ± 0.1509<br>범위: 0.5636~0.8730 | 0.6349 ± 0.2288<br>범위: 0.3651~0.8730 | 0.6459 ± 0.2687<br>범위: 0.2500~0.8730 | 0.6342 ± 0.1924<br>범위: 0.3651~0.8730 | 0.4226 ± 0.1619<br>범위: 0.2727~0.6190 | 0.5832 ± 0.0975<br>범위: 0.5000~0.7333 | 0.6611 ± 0.1500<br>범위: 0.5000~0.8730 | 0.8340 ± 0.1870<br>범위: 0.5636~1.0000 | 0.6470 ± 0.2040<br>범위: 0.3333~0.8545 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | 0.6617 ± 0.2045<br>범위: 0.3333~0.8730 | 0.6313 ± 0.2229<br>범위: 0.3333~0.8730 | 0.8340 ± 0.1870<br>범위: 0.5636~1.0000 | 0.6076 ± 0.2430<br>범위: 0.3333~0.8730 | 0.3872 ± 0.0681<br>범위: 0.3333~0.5000 | 0.6313 ± 0.2229<br>범위: 0.3333~0.8730 | 0.6742 ± 0.2484<br>범위: 0.2727~0.8730 | 0.7151 ± 0.2561<br>범위: 0.3333~1.0000 | 0.6119 ± 0.2656<br>범위: 0.2500~0.8730 | 0.5725 ± 0.2388<br>범위: 0.2727~0.8730 | 0.4226 ± 0.1619<br>범위: 0.2727~0.6190 | 0.5600 ± 0.1843<br>범위: 0.3333~0.7500 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.7007 ± 0.2618<br>범위: 0.3333~1.0000 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.6461 ± 0.1243<br>범위: 0.4667~0.7333 | 0.7467 ± 0.1919<br>범위: 0.5636~1.0000 | 0.6245 ± 0.2013<br>범위: 0.3333~0.8730 | 0.3602 ± 0.0258<br>범위: 0.3333~0.3846 | 0.6426 ± 0.0859<br>범위: 0.5636~0.7333 | 0.7096 ± 0.1509<br>범위: 0.5636~0.8730 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.6459 ± 0.2687<br>범위: 0.2500~0.8730 | 0.6857 ± 0.1761<br>범위: 0.5000~0.8730 | 0.4226 ± 0.1619<br>범위: 0.2727~0.6190 | 0.6070 ± 0.0860<br>범위: 0.5000~0.7333 | 0.7807 ± 0.1645<br>범위: 0.5636~1.0000 | 0.8094 ± 0.1887<br>범위: 0.5636~1.0000 | 0.6487 ± 0.2238<br>범위: 0.3333~0.8730 |

## failure_recall

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7500 ± 0.2764<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3708<br>범위: 0.0000~1.0000 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.1826<br>범위: 0.5000~1.0000 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.4333 ± 0.2789<br>범위: 0.0000~0.6667 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 |
| B_baseline_plus_finger_opening_progress_rate_10 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.7000 ± 0.2981<br>범위: 0.3333~1.0000 | 0.1333 ± 0.2981<br>범위: 0.0000~0.6667 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.2000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.4833 ± 0.3837<br>범위: 0.0000~1.0000 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | 0.6000 ± 0.4183<br>범위: 0.0000~1.0000 | 0.5500 ± 0.4472<br>범위: 0.0000~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7667 ± 0.2236<br>범위: 0.5000~1.0000 | 0.1333 ± 0.2981<br>범위: 0.0000~0.6667 | 0.5500 ± 0.4472<br>범위: 0.0000~1.0000 | 0.6000 ± 0.4183<br>범위: 0.0000~1.0000 | 0.6500 ± 0.4183<br>범위: 0.0000~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6500 ± 0.4183<br>범위: 0.0000~1.0000 | 0.2000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.5167 ± 0.3837<br>범위: 0.0000~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.5500 ± 0.4472<br>범위: 0.0000~1.0000 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6167 ± 0.2739<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.7000 ± 0.2981<br>범위: 0.3333~1.0000 | 0.1333 ± 0.2981<br>범위: 0.0000~0.6667 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.2000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.4833 ± 0.3837<br>범위: 0.0000~1.0000 |

## K-means Fold별 군집 그림

- A_baseline_5 / kmeans: [fold_1](A_baseline_5/kmeans/fold_1/kmeans_visualization.md), [fold_2](A_baseline_5/kmeans/fold_2/kmeans_visualization.md), [fold_3](A_baseline_5/kmeans/fold_3/kmeans_visualization.md), [fold_4](A_baseline_5/kmeans/fold_4/kmeans_visualization.md), [fold_5](A_baseline_5/kmeans/fold_5/kmeans_visualization.md)
- B_baseline_plus_finger_opening_progress_rate_10 / kmeans: [fold_1](B_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_1/kmeans_visualization.md), [fold_2](B_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_2/kmeans_visualization.md), [fold_3](B_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_3/kmeans_visualization.md), [fold_4](B_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_4/kmeans_visualization.md), [fold_5](B_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_5/kmeans_visualization.md)
- C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 / kmeans: [fold_1](C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_1/kmeans_visualization.md), [fold_2](C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_2/kmeans_visualization.md), [fold_3](C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_3/kmeans_visualization.md), [fold_4](C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_4/kmeans_visualization.md), [fold_5](C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11/kmeans/fold_5/kmeans_visualization.md)
- D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 / kmeans: [fold_1](D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11/kmeans/fold_1/kmeans_visualization.md), [fold_2](D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11/kmeans/fold_2/kmeans_visualization.md), [fold_3](D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11/kmeans/fold_3/kmeans_visualization.md), [fold_4](D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11/kmeans/fold_4/kmeans_visualization.md), [fold_5](D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11/kmeans/fold_5/kmeans_visualization.md)

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_baseline_5 | `state__pre_opening_arm_speed`, `state__pre_opening_mean_finger_speed`, `tracking_error_mae`, `state__post_opening_wrist_speed`, `state__post_opening_arm_speed` |
| B_baseline_plus_finger_opening_progress_rate_10 | `state__pre_opening_arm_speed`, `state__pre_opening_mean_finger_speed`, `tracking_error_mae`, `state__post_opening_wrist_speed`, `state__post_opening_arm_speed`, `state__opening_mean_finger_progress_rate__hand_index`, `state__opening_mean_finger_progress_rate__hand_middle`, `state__opening_mean_finger_progress_rate__hand_pinky`, `state__opening_mean_finger_progress_rate__hand_ring`, `state__opening_mean_finger_progress_rate__hand_thumb_p` |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | `state__pre_opening_arm_speed`, `state__pre_opening_mean_finger_speed`, `tracking_error_mae`, `state__post_opening_wrist_speed`, `state__post_opening_arm_speed`, `state__opening_mean_finger_progress_rate__hand_index`, `state__opening_mean_finger_progress_rate__hand_middle`, `state__opening_mean_finger_progress_rate__hand_pinky`, `state__opening_mean_finger_progress_rate__hand_ring`, `state__opening_mean_finger_progress_rate__hand_thumb_p`, `state__post_opening_wrist_angle_change__wr_r` |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | `state__pre_opening_arm_speed`, `state__pre_opening_mean_finger_speed`, `tracking_error_mae`, `state__post_opening_wrist_speed`, `state__post_opening_arm_speed`, `state__opening_mean_finger_progress_rate__hand_index`, `state__opening_mean_finger_progress_rate__hand_middle`, `state__opening_mean_finger_progress_rate__hand_pinky`, `state__opening_mean_finger_progress_rate__hand_ring`, `state__opening_mean_finger_progress_rate__hand_thumb_p`, `state__post_opening_wrist_angle_change__wr_y` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `state__pre_opening_arm_speed` | state 입력, state에서 검출한 개방 시각 사용. 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `state__pre_opening_mean_finger_speed` | state 입력, state에서 검출한 개방 시각 사용. 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `state__post_opening_wrist_speed` | state 입력, state에서 검출한 개방 시각 사용. 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `state__post_opening_arm_speed` | state 입력, state에서 검출한 개방 시각 사용. 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `state__opening_mean_finger_progress_rate__hand_index` | state 입력, state에서 검출한 개방 시각 사용. hand_index: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `state__opening_mean_finger_progress_rate__hand_middle` | state 입력, state에서 검출한 개방 시각 사용. hand_middle: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `state__opening_mean_finger_progress_rate__hand_pinky` | state 입력, state에서 검출한 개방 시각 사용. hand_pinky: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `state__opening_mean_finger_progress_rate__hand_ring` | state 입력, state에서 검출한 개방 시각 사용. hand_ring: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `state__opening_mean_finger_progress_rate__hand_thumb_p` | state 입력, state에서 검출한 개방 시각 사용. hand_thumb_p: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `state__post_opening_wrist_angle_change__wr_r` | state 입력, state에서 검출한 개방 시각 사용. wr_r 손목 각도의 개방 완료 0.25초 후 값에서 완료 시점 값을 뺀 부호 있는 변화량. 끝점 선형 보간. 단위: rad. |
| `state__post_opening_wrist_angle_change__wr_y` | state 입력, state에서 검출한 개방 시각 사용. wr_y 손목 각도의 개방 완료 0.25초 후 값에서 완료 시점 값을 뺀 부호 있는 변화량. 끝점 선형 보간. 단위: rad. |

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
| `pre_opening_low_wrist_height_threshold_m` | `-0.23` |
| `pre_opening_low_wrist_min_horizontal_speed_m_s` | `0.03` |
| `post_opening_peak_window_seconds` | `0.7` |
| `post_opening_wrist_angle_change_window_seconds` | `0.25` |
| `post_velocity_group` | `"arm"` |
| `still_speed_threshold` | `0.01` |
| `stage_column` | `"stage"` |
| `stage_names` | `["approach", "grasp", "lift", "release"]` |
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

### kmeans

모델: `kmeans` / 구현: `KMeansClassifier` / scikit-learn: `1.9.1`

```json
{
  "requested_parameters": {},
  "resolved_parameters": {
    "max_iter": 300,
    "n_clusters": 2,
    "n_init": 10,
    "random_state": 42,
    "tol": 0.0001
  }
}
```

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

### A_baseline_5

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

### B_baseline_plus_finger_opening_progress_rate_10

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

### C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11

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

### D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11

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

## 기준 대비 에피소드별 OOF 변화

기준 CSV는 `/Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/baseline/custom/5_features/rbf_svm/cv_20261126_025515_716535/oof_predictions.csv`입니다.

| 특징 그룹 | 모델 | 새로 탐지한 실패 | 새로 놓친 실패 | 새 성공 오경보 | 해소된 성공 오경보 |
|---|---|---:|---:|---:|---:|
| A_baseline_5 | lda | 1 | 2 | 3 | 0 |
| A_baseline_5 | linear_svm | 0 | 2 | 3 | 0 |
| A_baseline_5 | rbf_svm | 0 | 0 | 0 | 0 |
| A_baseline_5 | decision_tree | 3 | 2 | 9 | 0 |
| A_baseline_5 | kmeans | 3 | 5 | 5 | 1 |
| A_baseline_5 | logistic_regression | 0 | 3 | 2 | 0 |
| A_baseline_5 | random_forest | 1 | 1 | 4 | 0 |
| A_baseline_5 | extra_trees | 1 | 1 | 2 | 0 |
| A_baseline_5 | gaussian_nb | 2 | 2 | 3 | 0 |
| A_baseline_5 | gradient_boosting | 2 | 2 | 6 | 0 |
| A_baseline_5 | ripper | 3 | 8 | 7 | 1 |
| A_baseline_5 | nu_svm_linear | 1 | 3 | 4 | 0 |
| A_baseline_5 | nu_svm_rbf | 0 | 0 | 2 | 0 |
| A_baseline_5 | knn_3 | 0 | 0 | 2 | 0 |
| A_baseline_5 | knn_5 | 0 | 3 | 2 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | lda | 0 | 1 | 3 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | linear_svm | 0 | 2 | 3 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | rbf_svm | 0 | 2 | 1 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | decision_tree | 2 | 2 | 6 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | kmeans | 0 | 10 | 3 | 2 |
| B_baseline_plus_finger_opening_progress_rate_10 | logistic_regression | 0 | 1 | 2 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | random_forest | 0 | 1 | 3 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | extra_trees | 0 | 2 | 5 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | gaussian_nb | 1 | 2 | 6 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | gradient_boosting | 0 | 2 | 5 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | ripper | 0 | 9 | 4 | 1 |
| B_baseline_plus_finger_opening_progress_rate_10 | nu_svm_linear | 1 | 3 | 7 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | nu_svm_rbf | 0 | 1 | 5 | 0 |
| B_baseline_plus_finger_opening_progress_rate_10 | knn_3 | 0 | 0 | 0 | 1 |
| B_baseline_plus_finger_opening_progress_rate_10 | knn_5 | 0 | 4 | 1 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | lda | 0 | 2 | 3 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | linear_svm | 0 | 3 | 3 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | rbf_svm | 0 | 0 | 0 | 1 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | decision_tree | 3 | 2 | 8 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | kmeans | 0 | 10 | 3 | 2 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | logistic_regression | 0 | 3 | 3 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | random_forest | 0 | 2 | 3 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | extra_trees | 0 | 1 | 2 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | gaussian_nb | 0 | 2 | 6 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | gradient_boosting | 1 | 2 | 8 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | ripper | 0 | 9 | 4 | 1 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | nu_svm_linear | 2 | 5 | 6 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | nu_svm_rbf | 0 | 0 | 2 | 0 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | knn_3 | 0 | 0 | 1 | 1 |
| C_baseline_plus_finger_progress_rates_and_wrist_roll_change_11 | knn_5 | 0 | 3 | 1 | 1 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | lda | 0 | 2 | 3 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | linear_svm | 1 | 3 | 4 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | rbf_svm | 0 | 2 | 1 | 1 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | decision_tree | 2 | 2 | 6 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | kmeans | 0 | 10 | 4 | 2 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | logistic_regression | 0 | 3 | 3 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | random_forest | 0 | 1 | 3 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | extra_trees | 0 | 0 | 2 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | gaussian_nb | 1 | 2 | 6 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | gradient_boosting | 1 | 1 | 5 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | ripper | 0 | 9 | 4 | 1 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | nu_svm_linear | 1 | 2 | 7 | 0 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | nu_svm_rbf | 0 | 1 | 1 | 1 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | knn_3 | 0 | 0 | 1 | 1 |
| D_baseline_plus_finger_progress_rates_and_wrist_yaw_change_11 | knn_5 | 0 | 4 | 2 | 1 |


## batch-cv 전체 실행 시간

- 상태: success
- 시작 시각: 2026-12-01T18:22:35+09:00
- 종료 시각: 2026-12-01T18:25:48+09:00
- 전체 소요 시간: 193.82초 (3.23분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

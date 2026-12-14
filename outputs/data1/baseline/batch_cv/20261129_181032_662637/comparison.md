# 특징 그룹 × 모델 5-fold CV

각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. 이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.

## accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.8250 ± 0.1425<br>범위: 0.6250~1.0000 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1677<br>범위: 0.5000~0.8750 | 0.5500 ± 0.1425<br>범위: 0.3750~0.7500 | 0.6750 ± 0.1118<br>범위: 0.5000~0.7500 | 0.7750 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7000 ± 0.2092<br>범위: 0.3750~0.8750 |
| B_baseline_plus_finger_completion_progress_10 | 0.6250 ± 0.1531<br>범위: 0.3750~0.7500 | 0.6250 ± 0.1768<br>범위: 0.3750~0.8750 | 0.7000 ± 0.1677<br>범위: 0.5000~0.8750 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.5500 ± 0.1118<br>범위: 0.3750~0.6250 | 0.6000 ± 0.1369<br>범위: 0.3750~0.7500 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7000 ± 0.1896<br>범위: 0.5000~1.0000 | 0.6250 ± 0.1976<br>범위: 0.3750~0.8750 | 0.6250 ± 0.1976<br>범위: 0.3750~0.8750 | 0.5000 ± 0.1768<br>범위: 0.2500~0.6250 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.7750 ± 0.1630<br>범위: 0.6250~1.0000 | 0.8000 ± 0.1677<br>범위: 0.6250~1.0000 | 0.7000 ± 0.2592<br>범위: 0.3750~1.0000 |
| C_baseline_plus_finger_opening_progress_rate_10 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.5500 ± 0.0685<br>범위: 0.5000~0.6250 | 0.7500 ± 0.0884<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1369<br>범위: 0.6250~0.8750 | 0.6500 ± 0.2236<br>범위: 0.3750~0.8750 | 0.6500 ± 0.2710<br>범위: 0.2500~0.8750 | 0.6500 ± 0.1854<br>범위: 0.3750~0.8750 | 0.5250 ± 0.1369<br>범위: 0.3750~0.6250 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6750 ± 0.1425<br>범위: 0.5000~0.8750 | 0.8500 ± 0.1630<br>범위: 0.6250~1.0000 | 0.7000 ± 0.1425<br>범위: 0.5000~0.8750 |
| D_baseline_plus_pre_opening_finger_speed_10 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7250 ± 0.1046<br>범위: 0.6250~0.8750 | 0.8000 ± 0.1677<br>범위: 0.6250~1.0000 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.5250 ± 0.0559<br>범위: 0.5000~0.6250 | 0.7000 ± 0.0685<br>범위: 0.6250~0.7500 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1250<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1854<br>범위: 0.5000~1.0000 | 0.7250 ± 0.1630<br>범위: 0.5000~0.8750 | 0.5250 ± 0.1369<br>범위: 0.3750~0.6250 | 0.6250 ± 0.0884<br>범위: 0.5000~0.7500 | 0.7750 ± 0.1369<br>범위: 0.6250~0.8750 | 0.7750 ± 0.1046<br>범위: 0.6250~0.8750 | 0.7500 ± 0.1531<br>범위: 0.5000~0.8750 |
| E_baseline_plus_all_finger_features_20 | 0.6250 ± 0.1531<br>범위: 0.5000~0.8750 | 0.5750 ± 0.1896<br>범위: 0.3750~0.8750 | 0.8250 ± 0.1896<br>범위: 0.6250~1.0000 | 0.6500 ± 0.1630<br>범위: 0.5000~0.8750 | 0.6000 ± 0.1046<br>범위: 0.5000~0.7500 | 0.6000 ± 0.1369<br>범위: 0.3750~0.7500 | 0.5750 ± 0.1425<br>범위: 0.3750~0.7500 | 0.6500 ± 0.1046<br>범위: 0.5000~0.7500 | 0.7000 ± 0.2271<br>범위: 0.5000~1.0000 | 0.5750 ± 0.0685<br>범위: 0.5000~0.6250 | 0.5500 ± 0.1118<br>범위: 0.3750~0.6250 | 0.6000 ± 0.1854<br>범위: 0.3750~0.8750 | 0.7000 ± 0.1118<br>범위: 0.6250~0.8750 | 0.8000 ± 0.1425<br>범위: 0.6250~1.0000 | 0.7500 ± 0.2652<br>범위: 0.3750~1.0000 |

## balanced_accuracy

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7150 ± 0.1146<br>범위: 0.5667~0.8333 | 0.6950 ± 0.0960<br>범위: 0.5667~0.8000 | 0.8183 ± 0.1665<br>범위: 0.5667~1.0000 | 0.6250 ± 0.1605<br>범위: 0.5000~0.9000 | 0.6783 ± 0.1178<br>범위: 0.5000~0.8000 | 0.6867 ± 0.0828<br>범위: 0.5667~0.7500 | 0.7200 ± 0.1256<br>범위: 0.5667~0.8750 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.7433 ± 0.1232<br>범위: 0.6250~0.9000 | 0.6700 ± 0.1827<br>범위: 0.4667~0.9000 | 0.5417 ± 0.1158<br>범위: 0.3750~0.6667 | 0.6700 ± 0.1293<br>범위: 0.5000~0.8000 | 0.7783 ± 0.1325<br>범위: 0.5667~0.9000 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.6850 ± 0.2136<br>범위: 0.3750~0.9000 |
| B_baseline_plus_finger_completion_progress_10 | 0.6200 ± 0.1644<br>범위: 0.3750~0.8000 | 0.6200 ± 0.1881<br>범위: 0.3750~0.9000 | 0.6850 ± 0.1732<br>범위: 0.5000~0.9000 | 0.6250 ± 0.1605<br>범위: 0.5000~0.9000 | 0.4750 ± 0.0559<br>범위: 0.3750~0.5000 | 0.5867 ± 0.1326<br>범위: 0.3750~0.7333 | 0.6950 ± 0.1043<br>범위: 0.5667~0.8333 | 0.6983 ± 0.2021<br>범위: 0.5000~1.0000 | 0.6417 ± 0.2139<br>범위: 0.3750~0.9000 | 0.6150 ± 0.1969<br>범위: 0.3750~0.8333 | 0.4650 ± 0.1535<br>범위: 0.2500~0.6333 | 0.5867 ± 0.0989<br>범위: 0.5000~0.7333 | 0.7683 ± 0.1820<br>범위: 0.5667~1.0000 | 0.7933 ± 0.1874<br>범위: 0.5667~1.0000 | 0.7017 ± 0.2630<br>범위: 0.3750~1.0000 |
| C_baseline_plus_finger_opening_progress_rate_10 | 0.7283 ± 0.1341<br>범위: 0.5667~0.9000 | 0.7083 ± 0.1280<br>범위: 0.5667~0.9000 | 0.7483 ± 0.1535<br>범위: 0.5667~0.9000 | 0.6750 ± 0.1505<br>범위: 0.5333~0.9000 | 0.5067 ± 0.0149<br>범위: 0.5000~0.5333 | 0.7533 ± 0.1210<br>범위: 0.5667~0.9000 | 0.7233 ± 0.1630<br>범위: 0.5667~0.9000 | 0.6483 ± 0.2398<br>범위: 0.3750~0.9000 | 0.6567 ± 0.2803<br>범위: 0.2500~0.9000 | 0.6533 ± 0.2050<br>범위: 0.3750~0.9000 | 0.4900 ± 0.1151<br>범위: 0.3750~0.6333 | 0.6100 ± 0.1090<br>범위: 0.5000~0.7500 | 0.6783 ± 0.1666<br>범위: 0.5000~0.9000 | 0.8383 ± 0.1839<br>범위: 0.5667~1.0000 | 0.6817 ± 0.1762<br>범위: 0.4000~0.8333 |
| D_baseline_plus_pre_opening_finger_speed_10 | 0.7283 ± 0.1341<br>범위: 0.5667~0.9000 | 0.7200 ± 0.1011<br>범위: 0.6250~0.8750 | 0.7933 ± 0.1874<br>범위: 0.5667~1.0000 | 0.5983 ± 0.1449<br>범위: 0.4667~0.8333 | 0.4600 ± 0.0548<br>범위: 0.4000~0.5000 | 0.6867 ± 0.0828<br>범위: 0.5667~0.7500 | 0.6867 ± 0.1211<br>범위: 0.5667~0.8750 | 0.7483 ± 0.1535<br>범위: 0.5667~0.9000 | 0.7517 ± 0.2241<br>범위: 0.4000~1.0000 | 0.7150 ± 0.1792<br>범위: 0.5000~0.9000 | 0.4900 ± 0.1151<br>범위: 0.3750~0.6333 | 0.6033 ± 0.1157<br>범위: 0.5000~0.7500 | 0.7733 ± 0.1637<br>범위: 0.5667~0.9000 | 0.7783 ± 0.1325<br>범위: 0.5667~0.9000 | 0.7400 ± 0.1652<br>범위: 0.4667~0.9000 |
| E_baseline_plus_all_finger_features_20 | 0.6333 ± 0.1700<br>범위: 0.5000~0.9000 | 0.5617 ± 0.2013<br>범위: 0.3750~0.9000 | 0.8133 ± 0.2060<br>범위: 0.5667~1.0000 | 0.6500 ± 0.1700<br>범위: 0.5000~0.9000 | 0.5517 ± 0.1055<br>범위: 0.4000~0.6667 | 0.6000 ± 0.1529<br>범위: 0.3750~0.8000 | 0.5667 ± 0.1314<br>범위: 0.3750~0.7333 | 0.6583 ± 0.1367<br>범위: 0.5000~0.8000 | 0.6850 ± 0.2571<br>범위: 0.4000~1.0000 | 0.5800 ± 0.0869<br>범위: 0.5000~0.7000 | 0.5150 ± 0.0958<br>범위: 0.3750~0.6333 | 0.6000 ± 0.1916<br>범위: 0.3750~0.9000 | 0.7033 ± 0.1405<br>범위: 0.5667~0.9000 | 0.7933 ± 0.1652<br>범위: 0.5667~1.0000 | 0.7467 ± 0.2653<br>범위: 0.3750~1.0000 |

## macro_f1

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.7041 ± 0.1146<br>범위: 0.5636~0.8545 | 0.6799 ± 0.0834<br>범위: 0.5636~0.7500 | 0.8086 ± 0.1663<br>범위: 0.5636~1.0000 | 0.5934 ± 0.1618<br>범위: 0.4667~0.8730 | 0.6338 ± 0.1759<br>범위: 0.3333~0.7500 | 0.6765 ± 0.0802<br>범위: 0.5636~0.7333 | 0.7078 ± 0.1208<br>범위: 0.5636~0.8730 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.7398 ± 0.1226<br>범위: 0.6190~0.8730 | 0.6579 ± 0.1827<br>범위: 0.4667~0.8730 | 0.5117 ± 0.1524<br>범위: 0.2727~0.6667 | 0.6561 ± 0.1158<br>범위: 0.5000~0.7500 | 0.7586 ± 0.1274<br>범위: 0.5636~0.8730 | 0.7603 ± 0.1555<br>범위: 0.5636~0.8730 | 0.6779 ± 0.2140<br>범위: 0.3651~0.8730 |
| B_baseline_plus_finger_completion_progress_10 | 0.5951 ± 0.1565<br>범위: 0.3651~0.7500 | 0.6080 ± 0.1813<br>범위: 0.3651~0.8730 | 0.6643 ± 0.1865<br>범위: 0.4667~0.8730 | 0.5934 ± 0.1618<br>범위: 0.4667~0.8730 | 0.3705 ± 0.0224<br>범위: 0.3333~0.3846 | 0.5800 ± 0.1351<br>범위: 0.3651~0.7333 | 0.6813 ± 0.1187<br>범위: 0.5636~0.8545 | 0.6799 ± 0.2062<br>범위: 0.4667~1.0000 | 0.6148 ± 0.2057<br>범위: 0.3651~0.8730 | 0.6000 ± 0.2010<br>범위: 0.3651~0.8545 | 0.4080 ± 0.1809<br>범위: 0.2000~0.6190 | 0.5765 ± 0.1055<br>범위: 0.4667~0.7333 | 0.7578 ± 0.1799<br>범위: 0.5636~1.0000 | 0.7857 ± 0.1859<br>범위: 0.5636~1.0000 | 0.6758 ± 0.2918<br>범위: 0.2727~1.0000 |
| C_baseline_plus_finger_opening_progress_rate_10 | 0.7078 ± 0.1208<br>범위: 0.5636~0.8730 | 0.6705 ± 0.1327<br>범위: 0.5636~0.8730 | 0.7213 ± 0.1548<br>범위: 0.5636~0.8730 | 0.6467 ± 0.1533<br>범위: 0.5000~0.8730 | 0.3872 ± 0.0681<br>범위: 0.3333~0.5000 | 0.7307 ± 0.1102<br>범위: 0.5636~0.8730 | 0.7096 ± 0.1509<br>범위: 0.5636~0.8730 | 0.6349 ± 0.2288<br>범위: 0.3651~0.8730 | 0.6459 ± 0.2687<br>범위: 0.2500~0.8730 | 0.6342 ± 0.1924<br>범위: 0.3651~0.8730 | 0.4226 ± 0.1619<br>범위: 0.2727~0.6190 | 0.5832 ± 0.0975<br>범위: 0.5000~0.7333 | 0.6611 ± 0.1500<br>범위: 0.5000~0.8730 | 0.8340 ± 0.1870<br>범위: 0.5636~1.0000 | 0.6470 ± 0.2040<br>범위: 0.3333~0.8545 |
| D_baseline_plus_pre_opening_finger_speed_10 | 0.7078 ± 0.1208<br>범위: 0.5636~0.8730 | 0.7156 ± 0.1049<br>범위: 0.6190~0.8730 | 0.7747 ± 0.1995<br>범위: 0.5636~1.0000 | 0.5830 ± 0.1593<br>범위: 0.4667~0.8545 | 0.3436 ± 0.0229<br>범위: 0.3333~0.3846 | 0.6765 ± 0.0802<br>범위: 0.5636~0.7333 | 0.6816 ± 0.1235<br>범위: 0.5636~0.8730 | 0.7247 ± 0.1553<br>범위: 0.5636~0.8730 | 0.7379 ± 0.2504<br>범위: 0.3333~1.0000 | 0.7086 ± 0.1726<br>범위: 0.5000~0.8730 | 0.4226 ± 0.1619<br>범위: 0.2727~0.6190 | 0.5568 ± 0.1406<br>범위: 0.3846~0.7500 | 0.7493 ± 0.1695<br>범위: 0.5636~0.8730 | 0.7586 ± 0.1274<br>범위: 0.5636~0.8730 | 0.7322 ± 0.1623<br>범위: 0.4667~0.8730 |
| E_baseline_plus_all_finger_features_20 | 0.6045 ± 0.1612<br>범위: 0.4667~0.8730 | 0.5537 ± 0.1924<br>범위: 0.3651~0.8730 | 0.8001 ± 0.2220<br>범위: 0.5636~1.0000 | 0.6007 ± 0.2090<br>범위: 0.3333~0.8730 | 0.4921 ± 0.1509<br>범위: 0.3333~0.6667 | 0.5834 ± 0.1400<br>범위: 0.3651~0.7500 | 0.5562 ± 0.1370<br>범위: 0.3651~0.7333 | 0.6299 ± 0.1225<br>범위: 0.4667~0.7500 | 0.6651 ± 0.2715<br>범위: 0.3333~1.0000 | 0.5537 ± 0.0691<br>범위: 0.4667~0.6190 | 0.4531 ± 0.1290<br>범위: 0.3333~0.6190 | 0.5731 ± 0.1862<br>범위: 0.3651~0.8730 | 0.6739 ± 0.1349<br>범위: 0.5636~0.8730 | 0.7840 ± 0.1634<br>범위: 0.5636~1.0000 | 0.7435 ± 0.2694<br>범위: 0.3651~1.0000 |

## failure_recall

| 특징 묶음 | lda | linear_svm | rbf_svm | decision_tree | kmeans | logistic_regression | random_forest | extra_trees | gaussian_nb | gradient_boosting | ripper | nu_svm_linear | nu_svm_rbf | knn_3 | knn_5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A_baseline_5 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7500 ± 0.2764<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3708<br>범위: 0.0000~1.0000 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.1826<br>범위: 0.5000~1.0000 | 0.7000 ± 0.2401<br>범위: 0.3333~1.0000 | 0.4333 ± 0.2789<br>범위: 0.0000~0.6667 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 |
| B_baseline_plus_finger_completion_progress_10 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.7500 ± 0.2764<br>범위: 0.3333~1.0000 | 0.0500 ± 0.1118<br>범위: 0.0000~0.2500 | 0.4833 ± 0.1900<br>범위: 0.2500~0.6667 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6333 ± 0.3755<br>범위: 0.2500~1.0000 | 0.6000 ± 0.3084<br>범위: 0.2500~1.0000 | 0.2000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.4833 ± 0.1900<br>범위: 0.2500~0.6667 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.7667 ± 0.3249<br>범위: 0.3333~1.0000 | 0.6333 ± 0.4150<br>범위: 0.0000~1.0000 |
| C_baseline_plus_finger_opening_progress_rate_10 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.7000 ± 0.2981<br>범위: 0.3333~1.0000 | 0.1333 ± 0.2981<br>범위: 0.0000~0.6667 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.2000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.4833 ± 0.3837<br>범위: 0.0000~1.0000 |
| D_baseline_plus_pre_opening_finger_speed_10 | 0.6667 ± 0.3118<br>범위: 0.3333~1.0000 | 0.6500 ± 0.0913<br>범위: 0.5000~0.7500 | 0.6667 ± 0.3584<br>범위: 0.2500~1.0000 | 0.6167 ± 0.2863<br>범위: 0.3333~1.0000 | 0.0000 ± 0.0000<br>범위: 0.0000~0.0000 | 0.5333 ± 0.1394<br>범위: 0.3333~0.6667 | 0.5833 ± 0.1667<br>범위: 0.3333~0.7500 | 0.6667 ± 0.3584<br>범위: 0.2500~1.0000 | 0.6333 ± 0.3755<br>범위: 0.0000~1.0000 | 0.6500 ± 0.2528<br>범위: 0.3333~1.0000 | 0.2000 ± 0.2981<br>범위: 0.0000~0.6667 | 0.4667 ± 0.4023<br>범위: 0.0000~1.0000 | 0.6667 ± 0.3584<br>범위: 0.2500~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6000 ± 0.2528<br>범위: 0.3333~1.0000 |
| E_baseline_plus_all_finger_features_20 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.4833 ± 0.3028<br>범위: 0.2500~1.0000 | 0.6667 ± 0.3584<br>범위: 0.2500~1.0000 | 0.7000 ± 0.2981<br>범위: 0.3333~1.0000 | 0.1833 ± 0.1708<br>범위: 0.0000~0.3333 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.4833 ± 0.1900<br>범위: 0.2500~0.6667 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.6000 ± 0.4183<br>범위: 0.0000~1.0000 | 0.5500 ± 0.2981<br>범위: 0.2500~1.0000 | 0.2500 ± 0.2764<br>범위: 0.0000~0.6667 | 0.5000 ± 0.3281<br>범위: 0.2500~1.0000 | 0.6167 ± 0.3613<br>범위: 0.2500~1.0000 | 0.7167 ± 0.2981<br>범위: 0.3333~1.0000 | 0.6833 ± 0.3249<br>범위: 0.2500~1.0000 |

## K-means Fold별 군집 그림

- A_baseline_5 / kmeans: [fold_1](A_baseline_5/kmeans/fold_1/kmeans_visualization.md), [fold_2](A_baseline_5/kmeans/fold_2/kmeans_visualization.md), [fold_3](A_baseline_5/kmeans/fold_3/kmeans_visualization.md), [fold_4](A_baseline_5/kmeans/fold_4/kmeans_visualization.md), [fold_5](A_baseline_5/kmeans/fold_5/kmeans_visualization.md)
- B_baseline_plus_finger_completion_progress_10 / kmeans: [fold_1](B_baseline_plus_finger_completion_progress_10/kmeans/fold_1/kmeans_visualization.md), [fold_2](B_baseline_plus_finger_completion_progress_10/kmeans/fold_2/kmeans_visualization.md), [fold_3](B_baseline_plus_finger_completion_progress_10/kmeans/fold_3/kmeans_visualization.md), [fold_4](B_baseline_plus_finger_completion_progress_10/kmeans/fold_4/kmeans_visualization.md), [fold_5](B_baseline_plus_finger_completion_progress_10/kmeans/fold_5/kmeans_visualization.md)
- C_baseline_plus_finger_opening_progress_rate_10 / kmeans: [fold_1](C_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_1/kmeans_visualization.md), [fold_2](C_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_2/kmeans_visualization.md), [fold_3](C_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_3/kmeans_visualization.md), [fold_4](C_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_4/kmeans_visualization.md), [fold_5](C_baseline_plus_finger_opening_progress_rate_10/kmeans/fold_5/kmeans_visualization.md)
- D_baseline_plus_pre_opening_finger_speed_10 / kmeans: [fold_1](D_baseline_plus_pre_opening_finger_speed_10/kmeans/fold_1/kmeans_visualization.md), [fold_2](D_baseline_plus_pre_opening_finger_speed_10/kmeans/fold_2/kmeans_visualization.md), [fold_3](D_baseline_plus_pre_opening_finger_speed_10/kmeans/fold_3/kmeans_visualization.md), [fold_4](D_baseline_plus_pre_opening_finger_speed_10/kmeans/fold_4/kmeans_visualization.md), [fold_5](D_baseline_plus_pre_opening_finger_speed_10/kmeans/fold_5/kmeans_visualization.md)
- E_baseline_plus_all_finger_features_20 / kmeans: [fold_1](E_baseline_plus_all_finger_features_20/kmeans/fold_1/kmeans_visualization.md), [fold_2](E_baseline_plus_all_finger_features_20/kmeans/fold_2/kmeans_visualization.md), [fold_3](E_baseline_plus_all_finger_features_20/kmeans/fold_3/kmeans_visualization.md), [fold_4](E_baseline_plus_all_finger_features_20/kmeans/fold_4/kmeans_visualization.md), [fold_5](E_baseline_plus_all_finger_features_20/kmeans/fold_5/kmeans_visualization.md)

## 특징 그룹과 특징 설명

| 그룹 | 입력 특징 (순서대로) |
|---|---|
| A_baseline_5 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed` |
| B_baseline_plus_finger_completion_progress_10 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `opening_complete_finger_progress__hand_index`, `opening_complete_finger_progress__hand_middle`, `opening_complete_finger_progress__hand_pinky`, `opening_complete_finger_progress__hand_ring`, `opening_complete_finger_progress__hand_thumb_p` |
| C_baseline_plus_finger_opening_progress_rate_10 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `opening_mean_finger_progress_rate__hand_index`, `opening_mean_finger_progress_rate__hand_middle`, `opening_mean_finger_progress_rate__hand_pinky`, `opening_mean_finger_progress_rate__hand_ring`, `opening_mean_finger_progress_rate__hand_thumb_p` |
| D_baseline_plus_pre_opening_finger_speed_10 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `pre_opening_mean_finger_speed__hand_index`, `pre_opening_mean_finger_speed__hand_middle`, `pre_opening_mean_finger_speed__hand_pinky`, `pre_opening_mean_finger_speed__hand_ring`, `pre_opening_mean_finger_speed__hand_thumb_p` |
| E_baseline_plus_all_finger_features_20 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed`, `opening_complete_finger_progress__hand_index`, `opening_complete_finger_progress__hand_middle`, `opening_complete_finger_progress__hand_pinky`, `opening_complete_finger_progress__hand_ring`, `opening_complete_finger_progress__hand_thumb_p`, `opening_mean_finger_progress_rate__hand_index`, `opening_mean_finger_progress_rate__hand_middle`, `opening_mean_finger_progress_rate__hand_pinky`, `opening_mean_finger_progress_rate__hand_ring`, `opening_mean_finger_progress_rate__hand_thumb_p`, `pre_opening_mean_finger_speed__hand_index`, `pre_opening_mean_finger_speed__hand_middle`, `pre_opening_mean_finger_speed__hand_pinky`, `pre_opening_mean_finger_speed__hand_ring`, `pre_opening_mean_finger_speed__hand_thumb_p` |

| 특징 | 계산 의미·구간·단위 |
|---|---|
| `pre_opening_arm_speed` | 개방 시작 직전 2.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `pre_opening_mean_finger_speed` | 개방 시작 직전 2.0초, 설정된 손가락 5개(hand_index, hand_middle, hand_pinky, hand_ring, hand_thumb_p)의 관절별 시간 가중 평균 절댓값 속력을 동일 가중치로 평균. 단위: rad/s. |
| `tracking_error_mae` | 개방 시작~완료 샘플에서 팔의 action − state 절댓값 평균. 단위: rad. |
| `post_opening_wrist_speed` | 개방 완료 후 1.0초, 손목 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `post_opening_arm_speed` | 개방 완료 후 1.0초, 팔 관절별 시간 가중 평균 절댓값 속력의 관절 간 평균. 단위: rad/s. |
| `opening_complete_finger_progress__hand_index` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_index의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_middle` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_middle의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_pinky` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_pinky의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_ring` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_ring의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_complete_finger_progress__hand_thumb_p` | 전체 손가락 개방 완료 유지 구간의 시작 시각에서 hand_thumb_p의 (위치−닫힘)/(열림−닫힘). 무차원, 0~1로 자르지 않음. |
| `opening_mean_finger_progress_rate__hand_index` | hand_index: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `opening_mean_finger_progress_rate__hand_middle` | hand_middle: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `opening_mean_finger_progress_rate__hand_pinky` | hand_pinky: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `opening_mean_finger_progress_rate__hand_ring` | hand_ring: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `opening_mean_finger_progress_rate__hand_thumb_p` | hand_thumb_p: [r(완료)−r(시작)]/개방 시간, r=(위치−닫힘)/(열림−닫힘). 부호 유지, 역방향은 음수, 단위 1/s. 평균 절댓값 각속력과 다름. |
| `pre_opening_mean_finger_speed__hand_index` | 개방 시작 직전 2.0초, hand_index 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_middle` | 개방 시작 직전 2.0초, hand_middle 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_pinky` | 개방 시작 직전 2.0초, hand_pinky 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_ring` | 개방 시작 직전 2.0초, hand_ring 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |
| `pre_opening_mean_finger_speed__hand_thumb_p` | 개방 시작 직전 2.0초, hand_thumb_p 관절의 시간 가중 평균 절댓값 속력. 관찰 구간과 겹치는 기록 구간의 시간만 반영합니다. 단위: rad/s. |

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

### B_baseline_plus_finger_completion_progress_10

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

### C_baseline_plus_finger_opening_progress_rate_10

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

### D_baseline_plus_pre_opening_finger_speed_10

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

### E_baseline_plus_all_finger_features_20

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
- 시작 시각: 2026-11-29T18:10:32+09:00
- 종료 시각: 2026-11-29T18:14:26+09:00
- 전체 소요 시간: 234.33초 (3.91분)
- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.

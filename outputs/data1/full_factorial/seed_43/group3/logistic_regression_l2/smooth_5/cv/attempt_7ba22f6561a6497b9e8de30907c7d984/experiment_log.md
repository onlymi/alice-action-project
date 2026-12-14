
========================================
Fold 1
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

[Fold 1 Valid]
accuracy: 0.8750
balanced_accuracy: 0.8333
macro_f1: 0.8545
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [0 5]]

========================================
Fold 2
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9688

[Fold 2 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5667
macro_f1: 0.5636
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [1 4]]

========================================
Fold 3
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.8750

[Fold 3 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6333
macro_f1: 0.6190
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [2 3]]

========================================
Fold 4
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

[Fold 4 Valid]
accuracy: 0.8750
balanced_accuracy: 0.8750
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[4 0]
 [1 3]]

========================================
Fold 5
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.8438

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [2 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.7250 ± 0.1369
balanced_accuracy: 0.7067 ± 0.1379
macro_f1: 0.7059 ± 0.1461
failure_recall: 0.6833 ± 0.2386

[Development 전체 OOF]
accuracy: 0.7250
balanced_accuracy: 0.7225
macro_f1: 0.7206
failure_recall: 0.7059
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[12  5]
 [ 6 17]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group3/logistic_regression_l2/smooth_5/cv/attempt_7ba22f6561a6497b9e8de30907c7d984

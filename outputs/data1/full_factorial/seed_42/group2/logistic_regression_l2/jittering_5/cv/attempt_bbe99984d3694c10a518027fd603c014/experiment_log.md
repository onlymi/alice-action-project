
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.8750

[Fold 1 Valid]
accuracy: 0.8750
balanced_accuracy: 0.9000
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [1 4]]

========================================
Fold 2
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.7812

[Fold 2 Valid]
accuracy: 1.0000
balanced_accuracy: 1.0000
macro_f1: 1.0000
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [0 5]]

========================================
Fold 3
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.8125

[Fold 3 Valid]
accuracy: 1.0000
balanced_accuracy: 1.0000
macro_f1: 1.0000
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [0 5]]

========================================
Fold 4
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

[Fold 4 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7500
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [1 3]]

========================================
Fold 5
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.8500 ± 0.1630
balanced_accuracy: 0.8550 ± 0.1643
macro_f1: 0.8484 ± 0.1650
failure_recall: 0.8500 ± 0.2236

[Development 전체 OOF]
accuracy: 0.8500
balanced_accuracy: 0.8465
macro_f1: 0.8465
failure_recall: 0.8235
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[14  3]
 [ 3 20]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_42/group2/logistic_regression_l2/jittering_5/cv/attempt_bbe99984d3694c10a518027fd603c014

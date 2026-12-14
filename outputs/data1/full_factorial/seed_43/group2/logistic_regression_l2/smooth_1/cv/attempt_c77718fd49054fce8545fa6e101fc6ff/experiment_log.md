
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8750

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
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8438

[Fold 2 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7333
macro_f1: 0.7333
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [1 4]]

========================================
Fold 3
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9062

[Fold 3 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7333
macro_f1: 0.7333
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [1 4]]

========================================
Fold 4
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8750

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
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8750

[Fold 5 Valid]
accuracy: 0.8750
balanced_accuracy: 0.8750
macro_f1: 0.8730
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [0 4]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.8250 ± 0.0685
balanced_accuracy: 0.8100 ± 0.0720
macro_f1: 0.8134 ± 0.0735
failure_recall: 0.7500 ± 0.1443

[Development 전체 OOF]
accuracy: 0.8250
balanced_accuracy: 0.8171
macro_f1: 0.8195
failure_recall: 0.7647
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[13  4]
 [ 3 20]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group2/logistic_regression_l2/smooth_1/cv/attempt_c77718fd49054fce8545fa6e101fc6ff

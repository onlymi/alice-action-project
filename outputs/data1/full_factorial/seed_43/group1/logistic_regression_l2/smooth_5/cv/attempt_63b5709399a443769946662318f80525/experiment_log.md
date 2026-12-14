
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.6875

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
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.7812

[Fold 2 Valid]
accuracy: 0.0000
balanced_accuracy: 0.0000
macro_f1: 0.0000
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [5 0]]

========================================
Fold 3
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.6875

[Fold 3 Valid]
accuracy: 0.8750
balanced_accuracy: 0.8333
macro_f1: 0.8545
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [0 5]]

========================================
Fold 4
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.8438

[Fold 4 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [1 3]]

========================================
Fold 5
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.8125

[Fold 5 Valid]
accuracy: 0.3750
balanced_accuracy: 0.3750
macro_f1: 0.3651
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [3 1]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.5500 ± 0.3708
balanced_accuracy: 0.5333 ± 0.3528
macro_f1: 0.5386 ± 0.3627
failure_recall: 0.4667 ± 0.2739

[Development 전체 OOF]
accuracy: 0.5500
balanced_accuracy: 0.5396
macro_f1: 0.5396
failure_recall: 0.4706
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 8  9]
 [ 9 14]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group1/logistic_regression_l2/smooth_5/cv/attempt_63b5709399a443769946662318f80525


========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8125

[Fold 1 Valid]
accuracy: 0.7500
balanced_accuracy: 0.6667
macro_f1: 0.6667
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [0 5]]

========================================
Fold 2
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8750

[Fold 2 Valid]
accuracy: 0.5000
balanced_accuracy: 0.6000
macro_f1: 0.4667
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [4 1]]

========================================
Fold 3
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8125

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
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8750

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
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.8750

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.5636
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[4 0]
 [3 1]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6750 ± 0.1425
balanced_accuracy: 0.6700 ± 0.0944
macro_f1: 0.6341 ± 0.1439
failure_recall: 0.7000 ± 0.2981

[Development 전체 OOF]
accuracy: 0.6750
balanced_accuracy: 0.6790
macro_f1: 0.6732
failure_recall: 0.7059
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[12  5]
 [ 8 15]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group1/rbf_svm/jittering_1/cv/attempt_2c72d57f3269495aa0b7b1a8d1e5b3cc

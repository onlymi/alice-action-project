
========================================
Fold 1
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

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
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 2 Valid]
accuracy: 0.3750
balanced_accuracy: 0.3667
macro_f1: 0.3651
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [3 2]]

========================================
Fold 3
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 3 Valid]
accuracy: 0.8750
balanced_accuracy: 0.9000
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [1 4]]

========================================
Fold 4
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.9688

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
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [2 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6750 ± 0.2092
balanced_accuracy: 0.6700 ± 0.2095
macro_f1: 0.6661 ± 0.2082
failure_recall: 0.6500 ± 0.2528

[Development 전체 OOF]
accuracy: 0.6750
balanced_accuracy: 0.6714
macro_f1: 0.6698
failure_recall: 0.6471
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[11  6]
 [ 7 16]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group3/rbf_svm/local_time_warp_3/cv/attempt_d1b6131edab84a90ae46e1d6f9e0ad6d

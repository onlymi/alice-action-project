
========================================
Fold 1
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 32 = 64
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
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9688

[Fold 2 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6333
macro_f1: 0.6190
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [2 3]]

========================================
Fold 3
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9688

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
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9688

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
Train: (32, 10)
Valid: (8, 10)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9688

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [2 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.7500 ± 0.1250
balanced_accuracy: 0.7483 ± 0.1211
macro_f1: 0.7431 ± 0.1226
failure_recall: 0.7667 ± 0.1369

[Development 전체 OOF]
accuracy: 0.7500
balanced_accuracy: 0.7519
macro_f1: 0.7475
failure_recall: 0.7647
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[13  4]
 [ 6 17]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group3/rbf_svm/jittering_1/cv/attempt_eeea2727486544a498fcc5a4fc35524a

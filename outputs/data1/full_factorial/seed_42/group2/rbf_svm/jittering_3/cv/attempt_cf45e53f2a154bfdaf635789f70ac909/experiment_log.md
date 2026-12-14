
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.9375

[Fold 1 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5667
macro_f1: 0.5636
failure_recall: 0.3333
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 2]
 [1 4]]

========================================
Fold 2
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.9375

[Fold 2 Valid]
accuracy: 0.8750
balanced_accuracy: 0.9000
macro_f1: 0.8730
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [1 4]]

========================================
Fold 3
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.8750

[Fold 3 Valid]
accuracy: 0.7500
balanced_accuracy: 0.8000
macro_f1: 0.7500
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [2 3]]

========================================
Fold 4
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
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
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 1.0000

[Fold 5 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.4667
failure_recall: 0.2500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 3]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.7000 ± 0.1425
balanced_accuracy: 0.7033 ± 0.1660
macro_f1: 0.6807 ± 0.1629
failure_recall: 0.6667 ± 0.3584

[Development 전체 OOF]
accuracy: 0.7000
balanced_accuracy: 0.6931
macro_f1: 0.6931
failure_recall: 0.6471
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[11  6]
 [ 6 17]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_42/group2/rbf_svm/jittering_3/cv/attempt_cf45e53f2a154bfdaf635789f70ac909

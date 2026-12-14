
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9375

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
Train accuracy: 0.9062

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
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9688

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
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

[Fold 4 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.4667
failure_recall: 0.2500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[1 3]
 [1 3]]

========================================
Fold 5
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

[Fold 5 Valid]
accuracy: 0.5000
balanced_accuracy: 0.5000
macro_f1: 0.5000
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [2 2]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.7000 ± 0.1896
balanced_accuracy: 0.6933 ± 0.1862
macro_f1: 0.6855 ± 0.1926
failure_recall: 0.6167 ± 0.2739

[Development 전체 OOF]
accuracy: 0.7000
balanced_accuracy: 0.6854
macro_f1: 0.6875
failure_recall: 0.5882
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[10  7]
 [ 5 18]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_43/group2/rbf_svm/smooth_5/cv/attempt_ff8fd6166fc14457a1c92010fbd0f71a

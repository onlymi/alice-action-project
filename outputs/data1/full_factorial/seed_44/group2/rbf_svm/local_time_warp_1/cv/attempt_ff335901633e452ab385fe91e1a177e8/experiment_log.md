
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9375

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
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9375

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
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 32 = 64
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
Train 증강: 원본 32 + 증강 32 = 64
Train accuracy: 0.9375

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
balanced_accuracy: 0.8183 ± 0.1051
macro_f1: 0.8071 ± 0.0949
failure_recall: 0.7667 ± 0.2726

[Development 전체 OOF]
accuracy: 0.8250
balanced_accuracy: 0.8171
macro_f1: 0.8195
failure_recall: 0.7647
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[13  4]
 [ 3 20]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_44/group2/rbf_svm/local_time_warp_1/cv/attempt_ff335901633e452ab385fe91e1a177e8

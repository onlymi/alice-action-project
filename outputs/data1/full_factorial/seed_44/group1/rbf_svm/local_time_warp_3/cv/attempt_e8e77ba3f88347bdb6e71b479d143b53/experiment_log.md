
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.9375

[Fold 1 Valid]
accuracy: 0.6250
balanced_accuracy: 0.5000
macro_f1: 0.3846
failure_recall: 0.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[0 3]
 [0 5]]

========================================
Fold 2
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.9062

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
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.9375

[Fold 3 Valid]
accuracy: 0.6250
balanced_accuracy: 0.7000
macro_f1: 0.6190
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [3 2]]

========================================
Fold 4
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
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
Train 증강: 원본 32 + 증강 96 = 128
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
accuracy: 0.6500 ± 0.0559
balanced_accuracy: 0.6367 ± 0.0899
macro_f1: 0.5950 ± 0.1276
failure_recall: 0.5333 ± 0.3613

[Development 전체 OOF]
accuracy: 0.6500
balanced_accuracy: 0.6343
macro_f1: 0.6354
failure_recall: 0.5294
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 9  8]
 [ 6 17]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_44/group1/rbf_svm/local_time_warp_3/cv/attempt_e8e77ba3f88347bdb6e71b479d143b53

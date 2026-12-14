
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.8438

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
Train accuracy: 0.7812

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
Train accuracy: 0.7500

[Fold 3 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6333
macro_f1: 0.6190
failure_recall: 0.6667
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 1]
 [2 3]]

========================================
Fold 4
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.7500

[Fold 4 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7333
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [0 4]]

========================================
Fold 5
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 96 = 128
Train accuracy: 0.7812

[Fold 5 Valid]
accuracy: 0.6250
balanced_accuracy: 0.6250
macro_f1: 0.6190
failure_recall: 0.5000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[2 2]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.6750 ± 0.0685
balanced_accuracy: 0.6617 ± 0.0776
macro_f1: 0.6537 ± 0.0762
failure_recall: 0.5333 ± 0.1394

[Development 전체 OOF]
accuracy: 0.6750
balanced_accuracy: 0.6560
macro_f1: 0.6577
failure_recall: 0.5294
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[ 9  8]
 [ 5 18]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_3/cv/attempt_2192490f0d234cfdbe9dc3dfb4f6a85c

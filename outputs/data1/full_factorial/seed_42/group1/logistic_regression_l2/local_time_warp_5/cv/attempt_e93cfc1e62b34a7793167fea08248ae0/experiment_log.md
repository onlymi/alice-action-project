
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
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
Train 증강: 원본 32 + 증강 160 = 192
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
Train 증강: 원본 32 + 증강 160 = 192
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
Train 증강: 원본 32 + 증강 160 = 192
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
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.7812

[Fold 5 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7500
failure_recall: 0.7500
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 1]
 [1 3]]

[5-fold 평균 ± 표본 표준편차]
accuracy: 0.7000 ± 0.0685
balanced_accuracy: 0.6867 ± 0.0828
macro_f1: 0.6799 ± 0.0834
failure_recall: 0.5833 ± 0.1667

[Development 전체 OOF]
accuracy: 0.7000
balanced_accuracy: 0.6854
macro_f1: 0.6875
failure_recall: 0.5882
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[10  7]
 [ 5 18]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_42/group1/logistic_regression_l2/local_time_warp_5/cv/attempt_e93cfc1e62b34a7793167fea08248ae0

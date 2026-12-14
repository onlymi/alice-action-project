
========================================
Fold 1
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9688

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
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9688

[Fold 2 Valid]
accuracy: 0.7500
balanced_accuracy: 0.8000
macro_f1: 0.7500
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[3 0]
 [2 3]]

========================================
Fold 3
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9062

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
Train 증강: 원본 32 + 증강 160 = 192
Train accuracy: 0.9375

[Fold 4 Valid]
accuracy: 0.7500
balanced_accuracy: 0.7500
macro_f1: 0.7333
failure_recall: 1.0000
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[4 0]
 [2 2]]

========================================
Fold 5
Train: (32, 5)
Valid: (8, 5)
Train 증강: 원본 32 + 증강 160 = 192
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
accuracy: 0.7750 ± 0.0559
balanced_accuracy: 0.7783 ± 0.0767
macro_f1: 0.7546 ± 0.0746
failure_recall: 0.8167 ± 0.2911

[Development 전체 OOF]
accuracy: 0.7750
balanced_accuracy: 0.7813
macro_f1: 0.7737
failure_recall: 0.8235
혼동행렬: 행=실제, 열=예측 / 순서=[실패, 성공]
[[14  3]
 [ 6 17]]

Development OOF 결과 저장 위치: /Users/smint/Documents/한양대학교(ERICA)/3학년 2학기/기계학습/project/alice_action_project/outputs/data1/full_factorial/seed_44/group2/rbf_svm/smooth_5/cv/attempt_c6c7e123721b42d49f192544e48882b3

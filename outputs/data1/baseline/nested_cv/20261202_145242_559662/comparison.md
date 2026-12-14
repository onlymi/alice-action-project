# 중첩 CV 결과

안쪽 선택 지표는 balanced_accuracy입니다. 동점이면 설정 순서에서 앞선 후보를 선택합니다.

| 바깥 Fold | 선택 그룹 | 선택 모델 | 안쪽 평균 | 바깥 정답 |
|---|---|---|---:|---:|
| 1 | D_pre_post_speeds_tracking_error_finger_progress_rates_post_yaw_11 | nu_svm_rbf | 0.9125 | 5/8 |
| 2 | E_pre_post_speeds_tracking_error_phase_motion_10 | nu_svm_rbf | 0.8562 | 8/8 |
| 3 | E_pre_post_speeds_tracking_error_phase_motion_10 | nu_svm_rbf | 0.8250 | 7/8 |
| 4 | F_phase_tracking_grip_closure_palm_motion_5 | logistic_regression_l2 | 0.8854 | 6/8 |
| 5 | F_phase_tracking_grip_closure_palm_motion_5 | extra_trees | 0.8521 | 5/8 |

## 바깥 Fold별 모든 지표

| Fold | 정확도 | 균형 정확도 | Macro F1 | 실패 Recall |
|---|---:|---:|---:|---:|
| 1 | 0.6250 | 0.5667 | 0.5636 | 0.3333 |
| 2 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| 3 | 0.8750 | 0.9000 | 0.8730 | 1.0000 |
| 4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 |
| 5 | 0.6250 | 0.6250 | 0.5636 | 0.2500 |
- [바깥 Fold 1 안쪽 전체 후보](outer_1/candidate_comparison.md)
- [바깥 Fold 2 안쪽 전체 후보](outer_2/candidate_comparison.md)
- [바깥 Fold 3 안쪽 전체 후보](outer_3/candidate_comparison.md)
- [바깥 Fold 4 안쪽 전체 후보](outer_4/candidate_comparison.md)
- [바깥 Fold 5 안쪽 전체 후보](outer_5/candidate_comparison.md)

## 바깥 OOF 지표

- accuracy = 0.7750
- balanced_accuracy = 0.7583
- macro_f1 = 0.7630
- failure_recall = 0.6471

평가 대상은 안쪽 CV로 후보를 고르는 절차 전체입니다. 고정 Test는 사용하지 않습니다.

## Development 전체로 학습한 최종 모델

선택 그룹은 E_pre_post_speeds_tracking_error_phase_motion_10, 모델은 knn_3입니다.

구성 선택용 CV 점수는 0.8767입니다. 성능 평가에는 위 바깥 OOF 지표를 사용합니다.

최종 모델은 final/model.joblib에 저장했습니다.

[최종 선택용 전체 후보 지표](final/candidate_comparison.md)

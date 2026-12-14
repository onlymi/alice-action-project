# 중첩 CV 결과

안쪽 선택 지표는 balanced_accuracy입니다. 동점이면 설정 순서에서 앞선 후보를 선택합니다.

| 바깥 Fold | 선택 그룹 | 선택 모델 | 안쪽 평균 | 바깥 정답 |
|---|---|---|---:|---:|
| 1 | phase_motion_and_speeds_10 | rbf_svm_C1 | 0.8083 | 6/8 |
| 2 | phase_motion_and_speeds_10 | rbf_svm_C1 | 0.8146 | 8/8 |
| 3 | phase_motion_and_speeds_10 | rbf_svm_C1 | 0.8083 | 7/8 |
| 4 | phase_motion_and_speeds_10 | rbf_svm_C1 | 0.7042 | 6/8 |
| 5 | phase_motion_and_speeds_10 | rbf_svm_C1 | 0.7792 | 7/8 |

## 바깥 Fold별 모든 지표

| Fold | 정확도 | 균형 정확도 | Macro F1 | 실패 Recall |
|---|---:|---:|---:|---:|
| 1 | 0.7500 | 0.7333 | 0.7333 | 0.6667 |
| 2 | 1.0000 | 1.0000 | 1.0000 | 1.0000 |
| 3 | 0.8750 | 0.9000 | 0.8730 | 1.0000 |
| 4 | 0.7500 | 0.7500 | 0.7500 | 0.7500 |
| 5 | 0.8750 | 0.8750 | 0.8730 | 0.7500 |
- [바깥 Fold 1 안쪽 전체 후보](outer_1/candidate_comparison.md)
- [바깥 Fold 2 안쪽 전체 후보](outer_2/candidate_comparison.md)
- [바깥 Fold 3 안쪽 전체 후보](outer_3/candidate_comparison.md)
- [바깥 Fold 4 안쪽 전체 후보](outer_4/candidate_comparison.md)
- [바깥 Fold 5 안쪽 전체 후보](outer_5/candidate_comparison.md)

## 바깥 OOF 지표

- accuracy = 0.8500
- balanced_accuracy = 0.8465
- macro_f1 = 0.8465
- failure_recall = 0.8235

평가 대상은 안쪽 CV로 후보를 고르는 절차 전체입니다. 고정 Test는 사용하지 않습니다.

## Development 전체로 학습한 최종 모델

선택 그룹은 phase_motion_and_speeds_10, 모델은 rbf_svm_C1입니다.

구성 선택용 CV 점수는 0.8517입니다. 성능 평가에는 위 바깥 OOF 지표를 사용합니다.

최종 모델은 final/model.joblib에 저장했습니다.

[최종 선택용 전체 후보 지표](final/candidate_comparison.md)

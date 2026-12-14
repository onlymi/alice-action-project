# 중첩 CV 결과

안쪽 선택 지표는 balanced_accuracy입니다. 동점이면 설정 순서에서 앞선 후보를 선택합니다.

| 바깥 Fold | 선택 그룹 | 선택 모델 | 안쪽 평균 | 바깥 정답 |
|---|---|---|---:|---:|
| 1 | G1_grasp_orientation | rbf_svm | 0.8083 | 4/7 |
| 2 | G3_rotation_release | logistic_l2 | 0.7833 | 5/7 |
| 3 | G2_rotational_motion | rbf_svm | 0.7229 | 6/7 |
| 4 | G1_grasp_orientation | rbf_svm | 0.8542 | 5/7 |
| 5 | G3_rotation_release | linear_svm | 0.7625 | 4/7 |

## 바깥 Fold별 모든 지표

| Fold | 정확도 | 균형 정확도 | Macro F1 | 실패 Recall |
|---|---:|---:|---:|---:|
| 1 | 0.5714 | 0.5833 | 0.5714 | 0.5000 |
| 2 | 0.7143 | 0.6667 | 0.6500 | 1.0000 |
| 3 | 0.8571 | 0.8750 | 0.8571 | 0.7500 |
| 4 | 0.7143 | 0.5000 | 0.4167 | 1.0000 |
| 5 | 0.5714 | 0.7000 | 0.5714 | 0.4000 |
- [바깥 Fold 1 안쪽 전체 후보](outer_1/candidate_comparison.md)
- [바깥 Fold 2 안쪽 전체 후보](outer_2/candidate_comparison.md)
- [바깥 Fold 3 안쪽 전체 후보](outer_3/candidate_comparison.md)
- [바깥 Fold 4 안쪽 전체 후보](outer_4/candidate_comparison.md)
- [바깥 Fold 5 안쪽 전체 후보](outer_5/candidate_comparison.md)

## 바깥 OOF 지표

- accuracy = 0.6857
- balanced_accuracy = 0.6713
- macro_f1 = 0.6684
- failure_recall = 0.7273

평가 대상은 안쪽 CV로 후보를 고르는 절차 전체입니다. 고정 Test는 사용하지 않습니다.

## Development 전체로 학습한 최종 모델

선택 그룹은 G3_rotation_release, 모델은 rbf_svm입니다.

구성 선택용 CV 점수는 0.7683입니다. 성능 평가에는 위 바깥 OOF 지표를 사용합니다.

최종 모델은 final/model.joblib에 저장했습니다.

[최종 선택용 전체 후보 지표](final/candidate_comparison.md)

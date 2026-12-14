# Data2 classification comparison

Development 35개만 사용; Fail 22, Success 13. 증강 비활성화. Test 평가 없음.
공통 5-fold 결과는 설정 선택에 사용한 값이며, nested outer OOF는 후보 선택 절차의 평가입니다.

| 그룹 | 모델 | Fold balanced accuracy 평균 ± 표본 SD | 전체 OOF accuracy | 전체 OOF balanced accuracy | 전체 OOF macro F1 |
|---|---|---:|---:|---:|---:|
| G1_grasp_orientation | logistic_l2 | 0.688 ± 0.155 | 0.714 | 0.710 | 0.702 |
| G1_grasp_orientation | linear_svm | 0.688 ± 0.155 | 0.714 | 0.710 | 0.702 |
| G1_grasp_orientation | rbf_svm | 0.700 ± 0.223 | 0.743 | 0.717 | 0.720 |
| G2_rotational_motion | logistic_l2 | 0.693 ± 0.147 | 0.686 | 0.703 | 0.682 |
| G2_rotational_motion | linear_svm | 0.693 ± 0.147 | 0.686 | 0.703 | 0.682 |
| G2_rotational_motion | rbf_svm | 0.708 ± 0.219 | 0.743 | 0.733 | 0.729 |
| G3_rotation_release | logistic_l2 | 0.683 ± 0.195 | 0.657 | 0.680 | 0.655 |
| G3_rotation_release | linear_svm | 0.683 ± 0.195 | 0.657 | 0.680 | 0.655 |
| G3_rotation_release | rbf_svm | 0.768 ± 0.170 | 0.771 | 0.771 | 0.762 |

선택 후보: G3_rotation_release × rbf_svm. Development 선택용 평균 balanced accuracy 0.768. 같은 데이터로 선택했으므로 독립적인 최종 성능 추정치가 아닙니다.
선택 후보 전체 OOF confusion matrix (실제 행, 예측 열, Fail/Success): [[17, 5], [3, 10]].
Nested outer OOF accuracy 0.686, balanced accuracy 0.671, macro F1 0.668; confusion matrix [[16, 6], [5, 8]].

## 선택 후보 오분류

- episode_000014.csv: 실제 0, 예측 1, Fold 1
- episode_000037.csv: 실제 0, 예측 1, Fold 1
- episode_000041.csv: 실제 0, 예측 1, Fold 1
- episode_000006.csv: 실제 1, 예측 0, Fold 2
- episode_000048.csv: 실제 1, 예측 0, Fold 2
- episode_000018.csv: 실제 0, 예측 1, Fold 4
- episode_000052.csv: 실제 1, 예측 0, Fold 4
- episode_000022.csv: 실제 0, 예측 1, Fold 5

각 조합과 nested의 클래스별 precision/recall, 혼동행렬 및 Fold별 지표는 fold_and_oof_metrics.csv에, 평균과 표본 표준편차는 fold_mean_std.csv에 있습니다.
episode_tail 보정은 각 에피소드 종료 시각을 사용하므로 오프라인 계산입니다. FK 기울기는 물체의 직접 자세가 아니며 물체 고정 가정 및 실제 좌우 손의 동등성은 미검증입니다.

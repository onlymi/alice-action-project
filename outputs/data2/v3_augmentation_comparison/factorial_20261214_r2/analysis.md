# Data2 V3 증강 비교

원본 35개를 동일 Development Fold에 배정하고 시계열 증강본 3개를 Train에만 사용했습니다. 검증 입력은 원본만 사용했습니다.
증강 캐시는 동일 seed·원본·복제 번호에서 결정되며 해당 원본이 Train일 때만 사용합니다.

## G2 Logistic OOF

| 증강 | Accuracy | Balanced Accuracy | Macro F1 | BA 변화 |
|---|---:|---:|---:|---:|
| A0 | 0.8286 | 0.8322 | 0.8214 | +0.0000 |
| A1 | 0.8286 | 0.8322 | 0.8214 | +0.0000 |
| A2 | 0.7429 | 0.7640 | 0.7395 | -0.0682 |
| A3 | 0.8286 | 0.8322 | 0.8214 | +0.0000 |

Nested OOF accuracy 0.7429, BA 0.7483, macro F1 0.7351, 혼동행렬 [[16, 6], [3, 10]]. 선택 절차를 평가한 결과입니다.

| Outer Fold | 그룹 | 모델 | 증강 | Inner 평균 BA | Outer BA |
|---|---|---|---|---:|---:|
| 1 | G3 | rbf_svm | A3 | 0.8771 | 0.6250 |
| 2 | G1 | logistic | A0 | 0.7479 | 0.8750 |
| 3 | G2 | rbf_svm | A1 | 0.7937 | 1.0000 |
| 4 | G2 | logistic | A0 | 0.9062 | 0.4000 |
| 5 | G2 | linear_svm | A3 | 0.8438 | 0.6500 |

## 누적 자전량 변화

| 증강 | 평균 변화 rad | 평균 절대 변화 rad | 변화 표준편차 rad | 증가 비율 |
|---|---:|---:|---:|---:|
| A1 | 0.003983 | 0.008425 | 0.010212 | 61.9% |
| A2 | 0.053174 | 0.053374 | 0.030375 | 98.1% |
| A3 | 0.000272 | 0.001142 | 0.002437 | 23.8% |

원본 대비 전체 특징의 평균·표준편차·사분위수는 feature_change_summary.csv에 있습니다. 파지 시작·개방 시작·release 변화는 boundary_change_summary.csv, 개별 증강본은 augmented_feature_changes.csv에 있습니다.
기록된 시각 변화만으로 동일한 물리적 파지 주기가 선택됐다고 확정할 수 없습니다. Local Time Warping은 삽입 위치 이후의 시간축을 늘립니다.
증강 계획에서 시간 삽입을 역으로 보정한 파지 시작·release 시각을 원본과 비교한 `cycle_selection_alignment.csv`도 저장했습니다. 10 Hz 격자와 삽입 후 보간 오차를 고려해 0.11초 초과 차이를 주기 변경 의심으로 표시한 결과 A1/A2/A3 모두 0/105개였습니다. 이 표시는 선택 경계의 근접성 검사이며 영상으로 같은 물체 접촉을 검증한 결과는 아닙니다.
기존 Local Time Warping은 include_fingers=false여도 시간축 삽입을 모든 관절 채널에 공통 적용하고 보간합니다. include_fingers는 smooth·jittering 관절 잡음 대상에 적용됩니다.
각 조합 지표와 오분류 변화는 oof_metrics.csv, fold_mean_std.csv, oof_prediction_changes.csv, prediction_change_summary.csv에 있습니다.
V3 구간은 팀원 방식의 재현 후보이며 독립 물체 자세·실제 행동 경계는 검증되지 않았습니다. episode_tail 보정은 오프라인 에피소드 종료 시각을 사용합니다.

# data2 무증강과 Smooth Noise 증강 비교

Smooth Noise로 원본당 3개를 추가하면 RBF SVM의 Development 검증 성능이 개선되는지 비교했습니다.

## 실험 구성

- 동일한 data2 Development 35개(실패 22개, 성공 13개)를 5개 Fold로 나눴습니다. Fold마다 Train 28개, Valid 7개이며, Valid 원본 특징과 정답은 두 실행에서 일치했습니다. 평가 범위는 Development OOF입니다.
- 두 실행 모두 StandardScaler와 RBF SVM(C=1.0, gamma=scale, random_state=42), 오른손 state 기반 동작 특징 10개를 사용했습니다. 열림 검출에는 엄지 굽힘의 관측 변화 부족으로 검지·중지·약지·소지를 공통 적용했습니다. 에피소드 종료 전 0.5초 중앙값으로 열림을 보정하고 마지막 완료된 개방을 선택했습니다.
- 증강 실행은 Fold마다 원본 Train 28개에 84개를 추가해 112개로 학습했습니다. 손목과 팔의 action/state에 동일한 Smooth Noise(최대 ±0.005 rad, 기준점 간격 0.5초, seed 42)를 적용했습니다. 손가락과 timestamp는 유지했습니다.
- 기록된 실행 시간은 무증강 5.20초, 증강 20.17초입니다.

## Development 전체 OOF

| 지표 | 무증강 | Smooth Noise ×3 | 변화(%p) |
|---|---:|---:|---:|
| 정확도 | 62.86% | 57.14% | -5.71 |
| 균형 정확도 | 53.15% | 53.32% | +0.17 |
| Macro F1 | 49.50% | 53.33% | +3.83 |
| 실패 재현율 | 90.91% | 68.18% | -22.73 |

혼동행렬(행 실제, 열 예측, 실패 → 성공 순)은 무증강 `[[20, 2], [11, 2]]`, 증강 `[[15, 7], [8, 5]]`입니다. 전체를 실패로 예측하면 정확도 62.86%, 실패 재현율 100%, 균형 정확도 50%이고, 전체를 성공으로 예측하면 각각 37.14%, 0%, 50%입니다.

## Fold 검증 통계

각 셀은 평균 ± 표본 표준편차 [최소–최대]이며 단위는 %입니다.

| 지표 | 무증강 | Smooth Noise ×3 |
|---|---:|---:|
| 정확도 | 62.86 ± 7.82 [57.14–71.43] | 57.14 ± 14.29 [42.86–71.43] |
| 균형 정확도 | 53.83 ± 6.50 [50.00–65.00] | 53.50 ± 15.21 [41.67–80.00] |
| Macro F1 | 46.55 ± 12.43 [36.36–65.00] | 46.44 ± 13.83 [36.36–70.83] |
| 실패 재현율 | 91.00 ± 12.45 [75.00–100.00] | 67.00 ± 32.71 [25.00–100.00] |

## 에피소드별 예측 변화

| 구분 | 무증강 | Smooth Noise ×3 |
|---|---|---|
| 놓친 실패 | `data2/fail/episode_000013.csv`, `data2/fail/episode_000022.csv` | `data2/fail/episode_000011.csv`, `data2/fail/episode_000013.csv`, `data2/fail/episode_000019.csv`, `data2/fail/episode_000022.csv`, `data2/fail/episode_000029.csv`, `data2/fail/episode_000037.csv`, `data2/fail/episode_000041.csv` |
| 성공 오경보 | `data2/success/episode_000003.csv`, `data2/success/episode_000006.csv`, `data2/success/episode_000007.csv`, `data2/success/episode_000024.csv`, `data2/success/episode_000027.csv`, `data2/success/episode_000031.csv`, `data2/success/episode_000033.csv`, `data2/success/episode_000036.csv`, `data2/success/episode_000048.csv`, `data2/success/episode_000049.csv`, `data2/success/episode_000052.csv` | `data2/success/episode_000003.csv`, `data2/success/episode_000007.csv`, `data2/success/episode_000027.csv`, `data2/success/episode_000033.csv`, `data2/success/episode_000036.csv`, `data2/success/episode_000048.csv`, `data2/success/episode_000049.csv`, `data2/success/episode_000052.csv` |

- 증강 후 실패 추가 탐지 0개. 해당 없음
- 증강 후 실패 추가 오분류 5개. `data2/fail/episode_000011.csv`, `data2/fail/episode_000019.csv`, `data2/fail/episode_000029.csv`, `data2/fail/episode_000037.csv`, `data2/fail/episode_000041.csv`
- 증강 후 성공 추가 탐지 3개. `data2/success/episode_000006.csv`, `data2/success/episode_000024.csv`, `data2/success/episode_000031.csv`
- 증강 후 성공 추가 오분류 0개. 해당 없음

증강은 성공 3개를 더 맞혔지만 실패 5개를 더 놓쳤습니다. OOF 균형 정확도 차이는 +0.17%p이며, 실패를 놓치지 않는 것이 우선이면 이번 두 설정에서는 무증강이 더 적합합니다. 동일 분할의 Development CV 비교이므로 판단 범위는 이 실험 조건에 한정됩니다.

## 입력 특징과 계산 기준

오른손 팔은 어깨 3축과 팔꿈치, 손목은 3축입니다. 자동 단계는 실제 timestamp, 손바닥 높이와 네 손가락의 정규화 닫힘 신호로 추정합니다.

| 코드 | 계산 기준 |
|---|---|
| `pre_opening_arm_speed` | 개방 시작 전 2초의 팔 평균 각속력(rad/s) |
| `pre_opening_mean_finger_speed` | 개방 시작 전 2초의 네 손가락 시간 가중 평균 각속력(rad/s) |
| `tracking_error_mae` | 개방 시작부터 완료까지 손목 action−state 절댓값 평균(rad) |
| `post_opening_wrist_speed` | 개방 완료 후 1초의 손목 평균 각속력(rad/s) |
| `post_opening_arm_speed` | 개방 완료 후 1초의 팔 평균 각속력(rad/s) |
| `approach_tracking_error_std` | 접근 단계 팔·손목 7관절 action−state L2 오차의 표준편차(rad) |
| `grasp_lift_thumb_finger_gap_mean` | 잡기·들기에서 엄지 두 축 절댓값 평균과 나머지 네 손가락 절댓값 평균의 차이(rad) |
| `lift_hand_closure_slope` | 들기 단계 여섯 손 관절 절댓값 평균의 시간 회귀 기울기(rad/s) |
| `post_release_palm_angular_speed_max` | 개방 완료 후 0.4초에 걸친 손바닥 최대 회전 각속력(rad/s) |
| `transport_palm_y_velocity_mean` | 잡기 유지 종료부터 개방 시작 전까지 몸통 기준 손바닥 Y 속도 평균(m/s) |

## 원본 결과

- 무증강 [실행 로그](../../data2/baseline/custom/10_features/rbf_svm/cv_20261212_201740_477895/experiment_log.md) · [OOF 예측](../../data2/baseline/custom/10_features/rbf_svm/cv_20261212_201740_477895/oof_predictions.csv)
- Smooth Noise ×3 [실행 로그](../../data2/baseline/custom/10_features/rbf_svm/cv_20261212_202543_393471/experiment_log.md) · [OOF 예측](../../data2/baseline/custom/10_features/rbf_svm/cv_20261212_202543_393471/oof_predictions.csv)

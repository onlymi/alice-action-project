# Data2 V3 Boundary 비교

Development 35개 (Fail 22, Success 13)를 사용했습니다. 학습한 경계와 중앙값은 해당 Train에서만 계산했고, Validation에는 원본만 사용했습니다. Test와 증강은 실행하지 않았습니다.

## 원본 특징의 물리적 정의

팀원 matrix.csv에는 여섯 특징값이 있으나 해당 여섯 특징의 실제 계산식을 확인할 팀원 구현은 찾지 못했습니다. 아래는 요청을 바탕으로 이 실험에 사용한 명시적 해석입니다. 값이 팀원 특징과 같다고 가정하지 않습니다.

- state 팔·손목 FK, torso 기준, V3 파지 시작과 개방 시작을 사용합니다.
- approach_speed_maxabs는 첫 기록부터 V3 파지 시작까지 손바닥 위치의 timestamp 기반 중심 차분 속력 최댓값 (m/s)입니다.
- cube_speed_tail_max는 V3 개방 시작부터 0.5초 동안 손바닥 속력 최댓값 (m/s)입니다.
- cube_upright_angle_release는 개방 시 torso +Z와 손바닥 로컬 +Z의 각 (rad)입니다. 손바닥을 사용하므로 물체의 직접 자세는 아닙니다.
- pre_tilt_speed는 동일 수직각의 실제 timestamp 기반 중심 차분에 대한 개방 전 0.5초 시간 RMS (rad/s)입니다.
- release_residual_w는 인접 회전의 공간 회전벡터 크기 / 실제 dt를 개방 시점에 보간한 값 (rad/s)입니다.
- hold_elbow_wrist는 V3 파지~개방 시 팔꿈치 관절 각속도 절댓값과 손목 세 관절 각속도 L2 노름의 Pearson 상관계수입니다. 이름의 운반은 이 전체 구간에 대한 근사이며 독립적으로 검증된 운반 단계가 아닙니다.
- 구간 경계는 선형 보간하고, 관찰 부족·상관계수 계산 불가 시 오류를 반환합니다.

팀원 matrix와 같은 ID를 대조한 값의 평균 절대 차이 및 Pearson 상관은 다음과 같습니다. 단위나 축 등 원인이 확정되었다는 뜻은 아닙니다.

| 특징 | 평균 절대 차이 | 최대 절대 차이 | Pearson r |
|---|---:|---:|---:|
| approach_speed_maxabs | 0.00758 | 0.11861 | 0.9774 |
| cube_speed_tail_max | 0.01003 | 0.03634 | 0.6763 |
| cube_upright_angle_release | 0.11289 | 0.29148 | 0.3693 |
| pre_tilt_speed | 0.04609 | 0.10475 | 0.5743 |
| release_residual_w | 0.00853 | 0.04483 | 0.9373 |
| hold_elbow_wrist | 0.12634 | 0.52095 | 0.9040 |

## 기존 Fold OOF

| 방법 | Accuracy | Balanced Accuracy | Macro F1 | Fail Recall | Success Recall | 혼동행렬 |
|---|---:|---:|---:|---:|---:|---|
| B0 | 0.8286 | 0.8322 | 0.8214 | 0.8182 | 0.8462 | [[18, 4], [2, 11]] |
| B1 | 0.4857 | 0.5909 | 0.4493 | 0.1818 | 1.0000 | [[4, 18], [0, 13]] |
| B2 | 0.8571 | 0.8549 | 0.8493 | 0.8636 | 0.8462 | [[19, 3], [2, 11]] |
| B3 | 0.8571 | 0.8706 | 0.8528 | 0.8182 | 0.9231 | [[18, 4], [1, 12]] |
| nested_outer | 0.8286 | 0.8322 | 0.8214 | 0.8182 | 0.8462 | [[18, 4], [2, 11]] |

혼동행렬은 행 실제·열 예측이며 Fail 0, Success 1 순서입니다. B0의 OOF 35개 예측과 Fold는 기존 V3 분석과 전부 일치합니다.

## 반복 Stratified 5-fold 10회

| 방법 | Fold BA 평균 | 표본 표준편차 | 최소 | 최대 |
|---|---:|---:|---:|---:|
| B0 | 0.8288 | 0.0991 | 0.5417 | 1.0000 |
| B1 | 0.5970 | 0.0938 | 0.5000 | 0.8000 |
| B2 | 0.8513 | 0.1010 | 0.5417 | 1.0000 |
| B3 | 0.8655 | 0.0961 | 0.6500 | 1.0000 |

위 50개 Fold는 같은 35개를 반복해 나눈 결과이며 서로 독립적인 새로운 데이터 검증이 아닙니다. 각 반복의 OOF 예측은 episode_predictions.csv에 있습니다.

## 오분류 변화 및 경계 민감도

- B1의 고정 OOF에서 B0 대비 개선 3개, 악화 15개. 각 에피소드는 fixed_prediction_changes.csv에 있습니다.
- B2의 고정 OOF에서 B0 대비 개선 1개, 악화 0개. 각 에피소드는 fixed_prediction_changes.csv에 있습니다.
- B3의 고정 OOF에서 B0 대비 개선 2개, 악화 1개. 각 에피소드는 fixed_prediction_changes.csv에 있습니다.

- Train 에피소드 하나를 제거한 경계 민감도 840개 항목 중 경계 생성 여부가 바뀐 항목은 11개입니다. 원본 및 제거 후 모두 존재한 경계 중 최대 변화량은 0.1814입니다. 특징별 단위가 다르므로 전체 최댓값을 다른 특징과 직접 비교하지 않습니다.
- 성공 복원 중앙값은 제거 한 개당 최대 0.0157 변했습니다. 특징별 값과 단위는 median_leave_one_out.csv를 확인하세요.
- 각 Fold의 성공 범위, 범위 밖 실패 건수, 생성된 경계와 중앙값은 train_boundaries.csv에 있습니다. 실패 경계와 성공 중앙값의 고정 Fold 분포 그림 6개도 저장했습니다.

## Nested CV 및 해석

바깥 5개 Fold마다 안쪽 4-fold 평균 BA로 B0~B3를 선택했습니다. 동점은 B0, B1, B2, B3 순서입니다. 각 Fold의 선택과 점수는 nested_selection.csv에 있습니다. 전체 Nested OOF 값은 위 표의 nested_outer 행입니다.
기존 Fold에서 B3의 BA가 가장 높았지만 여섯 입력 특징은 팀원 계산식과 동일성이 확인되지 않았으며, 일부는 팀원 matrix와 상관이 낮았습니다. 따라서 이 값들은 명시한 계산 정의에 대한 탐색 비교이며 배포용 최종 방식을 확정할 근거로 쓰지 않습니다.

## 검증 및 재현

verification.json에는 240개 경계 기록에 대해 Train ID와 해당 Validation ID의 교집합이 없음을 확인한 결과를 저장했습니다. Nested CV의 각 안쪽 Fold에서도 별도로 경계를 학습했습니다.

```bash
ALICE_EXPERIMENT_CONFIG=experiment.data2.v3_augmentation.local.json .venv/bin/python scripts/compare_data2_boundaries.py --output outputs/data2/boundary_comparison_rerun
```

산출물에는 에피소드별 경계 조건·투표 수·복원 조건·예측, 세부 지표, 경계 생성 근거, 이상치 민감도 및 팀원 값 비교가 포함됩니다.

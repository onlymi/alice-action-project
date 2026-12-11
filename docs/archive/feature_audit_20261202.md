# 특징 계산 구현 검수 — 2026-12-02

> 날짜가 있는 보관 기록입니다. 아래 수치·미실험 목록·설정·검증 개수는 해당 확인 시점 기준이며 현재 최고 성능이나 최신 구현 전체를 뜻하지 않습니다. [문서 안내](../README.md)에서 현재 사용법으로 이동할 수 있습니다.


## 엄지와 네 손가락 차이의 부호

`grasp_lift_thumb_finger_gap_mean`은 각 샘플에서 다음 값을 구한 뒤 잡기·들기 샘플을 동일 가중치로 평균합니다.

`mean(abs(thumb_y), abs(thumb_p)) − mean(abs(index), abs(middle), abs(pinky), abs(ring))`

두 항은 각각 0 이상이지만 차이는 음수일 수 있습니다. 엄지 평균 0.3 rad, 네 손가락 평균 1.0 rad이면 −0.7 rad입니다. 차이에 다시 절댓값을 씌우면 방향 정보가 사라지므로 계산은 유지하고 README와 결과 보고서 설명을 명확히 했습니다.

## 발견하여 수정한 문제

| 위치 | 문제 | 수정 및 영향 |
|---|---|---|
| `phases._smooth` | 이동평균의 기록 밖을 0으로 채워 일정한 닫힘·높이도 양끝에서 감소 | 양끝 샘플 값을 연장. 자동 단계 경계가 바뀔 수 있어 단계 기반 5개 특징에 영향 |
| `phase_features` 손바닥 각속력 | 반대칭 행렬 근사는 회전각 θ 대신 sin(θ)를 사용하여 큰 회전을 과소계산 | 상대 회전의 최단 회전각 / 실제 시간 간격 사용 |
| 같은 특징의 시간 구간 | 이전 간격 속력을 현재 샘플에 배치해 release 직전 간격이 포함되고 마지막 겹침 간격이 빠질 수 있음 | `[release, release + 설정 길이]`와 양의 시간만큼 겹치는 간격만 선택 |

기존 결과 파일과 저장 모델은 수정하지 않았습니다. 수정된 정의로 비교하려면 해당 특징을 사용하는 CV를 다시 실행해야 합니다. 자동 단계 5개를 포함하지 않는 기존 기준 5개 계산은 이번 수정으로 바뀌지 않습니다. 이미 저장된 모델은 당시 계산 정의로 학습되었으므로, 수정된 단계 특징을 재추출하여 기존 모델에 넣은 평가를 동일 조건의 평가로 해석하면 안 됩니다.

## 전체 구현 검토 범위

| 특징 계열 | 검토한 계산·해석 |
|---|---|
| 개방 검출·지속 시간 | 닫힘 관측 → 시작 기준 초과 → 전체 완료 유지. 실제 샘플 시각, 보간 없음 |
| 관절·손가락 평균 속력 | 구간 차분 절댓값의 겹침 시간 가중평균. 0 이상 |
| 위치·손목 각도·높이 | 부호 유지. FK 높이는 몸통 기준이므로 음수 가능 |
| 순 개방 진행속도·차이 | 끝점 진행도 차이/시간. 절댓값 속력과 구별하며 음수 허용 |
| 최대 속력·누적 이동량 | 전체 관절·구간 최대 절댓값과 관절별 이동량 평균을 구별. 평균 속력과 이동량의 중복 선택 방지 |
| 가속도 | 관찰 구간 안에 온전히 포함된 구간 속도를 중점 시각으로 차분. 실제 dt, 평균은 시간 가중 |
| IQR·속도 표준편차 | IQR은 기록 간격 동일 가중치의 관절별 Q75−Q25 평균. 표준편차는 시간 가중. 의도된 서로 다른 집계 |
| 추종 오차 | action−state 절댓값의 평균/최대. 접근 단계 특징은 7관절 L2 오차의 표준편차 |
| 되돌림·완료 시차 | 진행도 누적 감소 합과 최대 낙폭을 구별. 완료 시차는 부호 유지 |
| 낮은 손목 이동 | 높이·수평 속력 기준을 만족한 마지막 연속 구간. 미검출 시 길이 0, 지연 −1 |
| 단계 특징 | 단계별 샘플 통계, 실제 초 기준 회귀 기울기, 몸통 좌표계의 부호 있는 Y 속도 |
| stage 라벨 시간 | 해당 라벨의 샘플부터 다음 샘플까지 실제 시간 합 |
| 통계 모드 | 선택 관절의 에피소드 전체 mean/std/min/max, std는 ddof=0 |
| state/action/both | both는 운동 특징을 별도 열로 유지. 일반 개방 특징은 state 공통 개방 시각. 자동 단계 특징은 각 입력에서 단계 재추정, 추종 오차는 state 단계 |

## 검증 결과와 한계

- Development 40개 × state/action 2종 × 89개 특징의 추출을 확인했습니다. 모두 유한한 값이었고 추출 오류는 없었습니다. 평균 속력과 이동량은 중복 선택 금지 정책에 따라 별도로 추출했습니다.
- 검수용 설정은 현재 FEATURE_CONFIG를 기반으로 peak 구간 0.2초, 정지 속력 0.01, 낮은 손목 높이 −0.3m, 최소 수평 속력 0.01m/s를 명시했습니다. 이 값은 실행 가능성 검사용이며 실험 설정 추천이나 튜닝 결과가 아닙니다. experiment.local.json은 수정하지 않았습니다.
- 엄지 회전 `hand_thumb_y` 진행속도는 현재 열림·닫힘 보정값이 없어 실제 데이터 추출 검증에서 제외했습니다. 별도 보정값을 지정해야 합니다.
- `stage_duration_s__*` 4개는 원본 stage 주석이 필요하므로 합성 라벨을 사용하는 기존 단위 테스트로 확인했습니다. 영상 기준 단계의 타당성을 검증했다는 의미는 아닙니다.
- 일정 입력의 양끝 평활화, 음수 엄지 차이, 큰 상대 회전각, release 앞·뒤 간격 선택에 회귀 테스트를 추가했습니다. 기존 특징·FK·both·구간 부족 검증도 전체 테스트에 포함됩니다.
- 계산 정의와 구현의 일치 및 데이터 추출을 확인한 검수입니다. FK와 실제 로봇의 대응, 손가락 보정값, 영상의 물체 분리·접촉 시점까지 확정한 검수는 아닙니다.

전체 단위 테스트 99개 통과, `git diff --check` 통과. Test 원본에 대한 새 성능 평가는 실행하지 않았습니다.

## 특징별 실제 추출 범위

아래는 검수용 설정으로 state/action을 합친 80회 추출의 최소~최대입니다. 분류 성능이나 정상/비정상 판정 기준이 아닙니다.

| 특징 | 최솟값 | 최댓값 |
|---|---:|---:|
| `approach_tracking_error_std` | 0.021856841 | 0.055914256 |
| `grasp_lift_thumb_finger_gap_mean` | -0.61861318 | -0.2572729 |
| `lift_hand_closure_slope` | -0.10118846 | 0.12725398 |
| `post_release_palm_angular_speed_max` | 0.23162983 | 6.5387293 |
| `transport_palm_y_velocity_mean` | -0.14965458 | 0.011697681 |
| `pre_opening_wrist_speed` | 0.039643821 | 0.30149898 |
| `pre_opening_arm_speed` | 0.065973179 | 0.3038701 |
| `pre_opening_joint_speed` | 0.065973179 | 0.3038701 |
| `pre_opening_mean_finger_speed` | 0.02447163 | 0.56964165 |
| `pre_opening_mean_finger_speed__hand_index` | 0.0135644 | 0.56568057 |
| `pre_opening_mean_finger_speed__hand_middle` | 0 | 0.51662435 |
| `pre_opening_mean_finger_speed__hand_pinky` | 0 | 0.55235395 |
| `pre_opening_mean_finger_speed__hand_ring` | 0 | 0.54617595 |
| `pre_opening_mean_finger_speed__hand_thumb_p` | 0.085150735 | 0.7324113 |
| `pre_opening_mean_finger_position__hand_index` | 1.5155815 | 1.5624332 |
| `pre_opening_mean_finger_position__hand_middle` | 1.522958 | 1.5707964 |
| `pre_opening_mean_finger_position__hand_pinky` | 1.519118 | 1.5707964 |
| `pre_opening_mean_finger_position__hand_ring` | 1.4971712 | 1.5707964 |
| `pre_opening_mean_finger_position__hand_thumb_p` | 0.8265438 | 1.2323264 |
| `pre_opening_still_duration_s` | 0 | 0 |
| `pre_opening_tracking_error_mae` | 0.023571549 | 0.075532914 |
| `pre_opening_tracking_error_max_abs` | 0.079138933 | 0.25511656 |
| `pre_opening_low_wrist_motion_duration_s` | 0 | 0.16666667 |
| `pre_opening_low_wrist_motion_to_opening_delay_s` | -1 | 0.033333333 |
| `pre_opening_mean_abs_acceleration__arm` | 0.87163345 | 8.7237435 |
| `pre_opening_max_abs_acceleration__arm` | 4.616298 | 81.45252 |
| `pre_opening_mean_abs_acceleration__wrist` | 0.71844388 | 9.4906909 |
| `pre_opening_max_abs_acceleration__wrist` | 3.214206 | 116.12301 |
| `pre_opening_mean_abs_acceleration__finger` | 1.0340703 | 17.034919 |
| `pre_opening_max_abs_acceleration__finger` | 10.564623 | 1086.6752 |
| `pre_opening_mean_abs_acceleration__hand_index` | 0.59782881 | 16.968427 |
| `pre_opening_max_abs_acceleration__hand_index` | 2.1465 | 969.41318 |
| `pre_opening_mean_abs_acceleration__hand_middle` | 0 | 15.561645 |
| `pre_opening_max_abs_acceleration__hand_middle` | 0 | 877.17987 |
| `pre_opening_mean_abs_acceleration__hand_pinky` | 0 | 16.180871 |
| `pre_opening_max_abs_acceleration__hand_pinky` | 0 | 903.23046 |
| `pre_opening_mean_abs_acceleration__hand_ring` | 0 | 16.001596 |
| `pre_opening_max_abs_acceleration__hand_ring` | 0 | 868.93146 |
| `pre_opening_mean_abs_acceleration__hand_thumb_p` | 2.8618659 | 23.220888 |
| `pre_opening_max_abs_acceleration__hand_thumb_p` | 10.564623 | 1086.6752 |
| `opening_start_elbow_height_m` | -0.22374501 | -0.19483191 |
| `opening_start_wrist_height_m` | -0.30171069 | -0.19914427 |
| `opening_start_wrist_position__wr_y` | 0.071949586 | 0.48201275 |
| `opening_start_wrist_position__wr_p` | -0.61086524 | -0.27548748 |
| `opening_start_wrist_position__wr_r` | -0.14630342 | 0.16230716 |
| `opening_duration_s` | 0.033333333 | 0.93333333 |
| `opening_elbow_linear_speed_m_s` | 0.0016202672 | 0.15149957 |
| `opening_wrist_linear_speed_m_s` | 0.016437537 | 0.2770592 |
| `opening_wrist_height_change_m` | -0.030948366 | 0.025441897 |
| `opening_mean_finger_progress_rate__hand_index` | 1.0576536 | 22.98323 |
| `opening_mean_finger_progress_rate__hand_middle` | 1.0330643 | 24.340766 |
| `opening_mean_finger_progress_rate__hand_pinky` | 1.0460905 | 26.526718 |
| `opening_mean_finger_progress_rate__hand_ring` | 1.0140422 | 24.76727 |
| `opening_mean_four_finger_progress_rate` | 1.0377126 | 24.654496 |
| `opening_thumb_minus_four_finger_progress_rate` | -12.231427 | -0.13766181 |
| `thumb_initial_opening_duration_s` | 0 | 0.3 |
| `thumb_opening_max_reversal` | 0 | 0.27654219 |
| `thumb_completion_delay_s` | -0.63333333 | 0.083333333 |
| `opening_mean_finger_progress_rate__hand_thumb_p` | -0 | 12.423069 |
| `opening_wrist_speed` | 0.034035025 | 1.3075303 |
| `opening_wrist_speed_iqr` | 0 | 1.1147702 |
| `opening_arm_speed_iqr` | 0 | 0.42130922 |
| `opening_arm_speed` | 0.024807338 | 0.53860692 |
| `tracking_error_mae` | 0.0078063955 | 0.051843838 |
| `tracking_error_max_abs` | 0.02242895 | 0.12284717 |
| `opening_progress_reversal` | 0 | 0.064656035 |
| `opening_complete_wrist_height_m` | -0.30995829 | -0.20140776 |
| `opening_complete_wrist_position__wr_y` | 0.059870724 | 0.6108252 |
| `opening_complete_wrist_position__wr_p` | -0.5928596 | -0.2877803 |
| `opening_complete_wrist_position__wr_r` | -0.13414575 | 0.15466233 |
| `opening_complete_finger_progress__hand_index` | 0.90019526 | 1 |
| `opening_complete_finger_progress__hand_middle` | 0.90090753 | 1 |
| `opening_complete_finger_progress__hand_pinky` | 0.91691577 | 1 |
| `opening_complete_finger_progress__hand_ring` | 0.90541217 | 1 |
| `opening_complete_finger_progress__hand_thumb_p` | 0.90169568 | 1 |
| `finger_completion_spread_s` | 0 | 0.63333333 |
| `post_opening_wrist_angle_change__wr_r` | -0.24837883 | 0.10815763 |
| `post_opening_wrist_angle_change__wr_y` | -0.10512562 | 0.51052698 |
| `post_opening_thumb_max_reversal` | 0 | 0.18651585 |
| `post_opening_wrist_speed` | 0.12716862 | 0.60457454 |
| `post_opening_arm_speed` | 0.099121508 | 0.45385508 |
| `post_opening_joint_speed` | 0.099121508 | 0.45385508 |
| `post_opening_peak_wrist_speed` | 0.148125 | 6.0021093 |
| `post_opening_peak_arm_speed` | 0.1251159 | 1.995648 |
| `post_opening_max_joint_speed` | 0.375348 | 3.743445 |
| `post_opening_joint_travel` | 0.099121508 | 0.45385508 |
| `post_opening_mean_abs_acceleration` | 1.176023 | 15.162951 |
| `post_opening_max_abs_acceleration` | 6.298974 | 92.18178 |
| `opening_joint_velocity_std` | 0.1053592 | 0.41468907 |

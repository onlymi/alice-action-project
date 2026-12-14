# Data1 (Real) 행동 군집화 방법과 결과

Data1 Development 원본 40개에서 11개 행동 특징을 추출해 36개 군집화 후보를 비교했습니다. 최고 Silhouette은 **0.4568**이었고 해당 K=2 후보들은 **37개와 3개**로 나뉘었습니다. 이 결과는 자동 단계 경계와 탐색용 순기구학(FK)에 기반합니다. 독립적으로 검증된 경계로 적합한 최종 모델은 확인되지 않았습니다.

## 데이터와 특징 추출

- 대상은 기존 Development 40개(성공 23, 실패 17)입니다. 기존 Test 8개는 제외했고 Development와 ID가 겹치지 않았습니다. 증강본은 사용하지 않았습니다. 성공·실패 라벨, 데이터셋 구분, 에피소드 ID는 군집화 입력에서 제외했습니다.
- 저장 설정은 `source=state`, `timestamp`(초, 변환 배율 1.0), 관절 각도 rad를 사용합니다. CSV의 `observation.state.*`를 설정에 따라 내부 `state.*` 열로 매핑했습니다. 기록된 대표 샘플링 주파수는 30 Hz입니다. 손가락 움직임으로 자동 판별한 작업 손은 40개 모두 왼손입니다.
- 작업 손의 어깨 3축, 팔꿈치 1축, 손목 3축으로 몸통 기준 손바닥 XYZ를 계산했습니다. `legacy_samples` 휴리스틱으로 접근 → 파지 → 들기 → 운반 → 놓기·개방 → 후퇴를 구분했습니다. 40개 모두 여섯 단계가 할당됐고, 기록상 fallback 적용은 4개입니다. 단계 할당과 실제 행동 경계의 독립 검증은 별개입니다.
- 구간 경계의 XYZ를 선형 보간하고 실제 타임스탬프 차로 속도를 계산했습니다. 평균과 표준편차는 각 구간의 시간 폭을 가중치로 사용했습니다.

| 단계 | 특징 | 계산과 단위 |
|---|---|---|
| 접근 | `approach_duration` | 종료−시작 시간 (s) |
| 접근 | `approach_palm_speed_mean` | 3차원 손바닥 속력 평균 (m/s) |
| 들기 | `lift_duration` | 종료−시작 시간 (s) |
| 들기 | `lift_vertical_velocity_mean` | Z축 부호 있는 속도 평균 (m/s) |
| 들기 | `lift_vertical_acceleration_std` | 인접 Z축 속도 차를 중점 간 시간으로 나눈 가속도의 표준편차 (m/s²) |
| 운반 | `transport_duration` | 종료−시작 시간 (s) |
| 운반 | `transport_horizontal_speed_mean` | XY 평면 손바닥 속력 평균 (m/s) |
| 운반 | `transport_straightness` | 시작–끝 3차원 직선거리 ÷ 3차원 경로 길이 (무차원) |
| 놓기·개방 | `placement_vertical_velocity_mean` | Z축 부호 있는 속도 평균 (m/s) |
| 후퇴 | `retreat_duration` | 종료−시작 시간 (s) |
| 후퇴 | `retreat_path_length` | 3차원 손바닥 경로 길이 합 (m) |

파지 단계는 구분했지만 손가락 관절 대응과 단위 검증이 필요한 협응·동기화 특징은 입력에서 보류했습니다.

## 전처리와 모델 비교

탐색 행렬은 **40 × 11, 결측 0건**입니다. 결측률 25% 초과, 상수, 완전 중복 특징을 제외하는 기준을 적용했으며 11개 특징과 40개 행이 모두 유지됐습니다. 전처리는 중앙값 대체와 RobustScaler(중앙값 중심화, IQR 스케일링)로 구성됐습니다. 실제 대체가 필요한 셀은 없었습니다. 군집화는 스케일링한 11개 축에서 수행했습니다. 저장 산점도는 처음 두 특징을 그린 것으로 PCA가 아닙니다.

K=2–5에서 K-Means 초기화 2종(`k-means++`, `random`), GMM 공분산 4종(`full`, `tied`, `diag`, `spherical`), 계층적 군집 연결법 3종(`ward`, `complete`, `average`)을 비교했습니다. 기준 seed는 42입니다. 전처리를 고정한 상태에서 seed 변경과 80% 비복원 재표본 추출(32개)을 각각 10회 적용했습니다. ARI는 기준 군집과 반복 군집의 일치도이며, 재표본 ARI는 같은 에피소드끼리 비교했습니다. K-Means와 GMM의 재표본 반복에서는 seed도 바뀝니다. 계층적 군집에는 seed ARI가 적용되지 않습니다.

## 결과 해석

- **K=2**는 여러 알고리즘에서 최고 Silhouette(0.4568)과 최고 Calinski–Harabasz(12.7605)를 기록했습니다. GMM `tied`와 계층적 `complete`·`average`의 재표본 ARI는 1.0000이었습니다. 이 세 후보와 K-Means `k-means++`의 3개짜리 군집은 모두 실패 28번, 성공 31번·42번으로 같았습니다. 이 구성은 저장된 군집 배정에 라벨을 사후 대조한 결과입니다.
- **K=3**의 K-Means `k-means++`는 30/3/7개로 나뉘었고 Silhouette 0.2942, 재표본 ARI 0.9772였습니다. K=2보다 분리도는 낮지만 이 초기화 방식에서는 재표본 안정성이 높았습니다.
- **지표별 최저 후보는 달랐습니다.** Davies–Bouldin 최저는 계층적 `average` K=5(0.5898)이며 1개짜리 군집이 세 개였습니다. GMM AIC/BIC 최저는 `full` K=5(AIC −60.49, BIC 596.49)지만 Silhouette 0.1225, 재표본 ARI 0.3658이었습니다. 저장 결과에서 최종 K나 행동 이름이 확정된 근거는 확인하지 못했습니다.

## 실행별 범위와 검증 상태

| 저장 실행 | 확인한 결과 |
|---|---|
| `development_phase_audit` | 독립 검증 입력이 없어 40개 × 11개 특징이 모두 결측으로 기록됐고 Data1 모델 비교가 중단됐습니다. |
| `development_motion` | 자동 경계와 탐색용 FK로 40개 × 11개를 확보해 36개 후보 비교, 군집 배정 및 그림을 저장했습니다. 이 문서의 모든 모델 지표는 이 실행에서 가져왔습니다. |
| `development_four_fingers` | 검지·중지·약지·소지 적용 후 Data1은 40개 모두 여섯 단계와 11개 특징이 유효했습니다. 접근·파지·들기 경계는 각각 10개, 놓기·개방과 후퇴는 각각 2개에서 바뀌었습니다. 특징 추출 전용 실행이어서 갱신된 행렬의 모델 비교 결과는 없습니다. |

단계 기록과 FK 좌표는 실제 행동 및 물리 좌표에 대한 독립 검증이 남아 있습니다. 내부 지표와 재표본 ARI는 Development에서 관찰된 군집 구조를 보여주는 값입니다. 저장 결과에 실행 소요 시간은 기록되어 있지 않습니다.

## 전체 지표

Silhouette·Calinski–Harabasz·ARI는 높을수록, Davies–Bouldin과 GMM AIC/BIC는 낮을수록 유리합니다. 군집 크기는 저장된 군집 번호 순서입니다. 대시는 해당 지표가 적용되지 않음을 뜻합니다.

| 알고리즘 | K | 설정 | 크기 | Silhouette | Davies–Bouldin | Calinski–Harabasz | Seed ARI | 재표본 ARI | BIC | AIC |
|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| kmeans | 2 | k-means++ | 37 / 3 | 0.4568 | 0.9132 | 12.7605 | 1.0000 | 0.6821 | — | — |
| kmeans | 2 | random | 3 / 37 | 0.4568 | 0.9132 | 12.7605 | 0.9291 | 0.5351 | — | — |
| kmeans | 3 | k-means++ | 30 / 3 / 7 | 0.2942 | 1.2898 | 12.5936 | 0.9906 | 0.9772 | — | — |
| kmeans | 3 | random | 30 / 3 / 7 | 0.2942 | 1.2898 | 12.5936 | 0.9811 | 0.8749 | — | — |
| kmeans | 4 | k-means++ | 13 / 3 / 17 / 7 | 0.1714 | 1.4214 | 11.9693 | 0.9500 | 0.8467 | — | — |
| kmeans | 4 | random | 7 / 17 / 13 / 3 | 0.1714 | 1.4214 | 11.9693 | 0.8991 | 0.7831 | — | — |
| kmeans | 5 | k-means++ | 1 / 11 / 3 / 19 / 6 | 0.1807 | 1.2074 | 10.4376 | 0.8264 | 0.8049 | — | — |
| kmeans | 5 | random | 3 / 18 / 6 / 1 / 12 | 0.1737 | 1.2274 | 10.3824 | 0.7583 | 0.7292 | — | — |
| gmm | 2 | full | 10 / 30 | 0.3086 | 1.7136 | 10.6596 | 0.8182 | 0.8987 | 1069.33 | 807.55 |
| gmm | 2 | tied | 37 / 3 | 0.4568 | 0.9132 | 12.7605 | 1.0000 | 1.0000 | 1225.14 | 1074.83 |
| gmm | 2 | diag | 14 / 26 | 0.2281 | 1.9172 | 9.0901 | 0.9043 | 0.4583 | 1184.23 | 1108.23 |
| gmm | 2 | spherical | 27 / 13 | 0.2529 | 2.1373 | 7.4718 | 0.8952 | 0.3993 | 1185.18 | 1142.96 |
| gmm | 3 | full | 30 / 3 / 7 | 0.2942 | 1.2898 | 12.5936 | 0.9906 | 0.6380 | 812.23 | 418.72 |
| gmm | 3 | tied | 30 / 3 / 7 | 0.2942 | 1.2898 | 12.5936 | 0.6160 | 0.9299 | 1228.35 | 1057.77 |
| gmm | 3 | diag | 18 / 19 / 3 | 0.1550 | 1.7423 | 10.5957 | 0.4935 | 0.4346 | 1178.73 | 1063.89 |
| gmm | 3 | spherical | 3 / 27 / 10 | 0.2619 | 1.5377 | 11.8750 | 0.8089 | 0.7118 | 1169.10 | 1104.93 |
| gmm | 4 | full | 8 / 22 / 7 / 3 | 0.1487 | 1.6358 | 10.2881 | 0.5657 | 0.3734 | 656.21 | 130.97 |
| gmm | 4 | tied | 8 / 22 / 7 / 3 | 0.1326 | 1.7307 | 10.0106 | 0.4700 | 0.4708 | 1243.28 | 1052.43 |
| gmm | 4 | diag | 1 / 26 / 1 / 12 | 0.1612 | 1.3656 | 5.9098 | 0.4304 | 0.4034 | 1024.97 | 871.29 |
| gmm | 4 | spherical | 1 / 27 / 1 / 11 | 0.1761 | 1.4831 | 5.4535 | 0.4783 | 0.4853 | 940.91 | 854.78 |
| gmm | 5 | full | 3 / 5 / 14 / 9 / 9 | 0.1225 | 1.6176 | 8.8944 | 0.3271 | 0.3658 | 596.49 | -60.49 |
| gmm | 5 | tied | 2 / 29 / 1 / 1 / 7 | 0.2503 | 1.0404 | 8.2064 | 0.7149 | 0.4837 | 1224.36 | 1013.25 |
| gmm | 5 | diag | 13 / 1 / 17 / 1 / 8 | 0.1068 | 1.3287 | 7.1154 | 0.8149 | 0.6975 | 1026.12 | 833.59 |
| gmm | 5 | spherical | 2 / 27 / 1 / 1 / 9 | 0.2300 | 1.1659 | 7.9220 | 0.4838 | 0.6024 | 930.19 | 822.10 |
| hierarchical | 2 | ward | 37 / 3 | 0.4568 | 0.9132 | 12.7605 | — | 0.8482 | — | — |
| hierarchical | 2 | complete | 37 / 3 | 0.4568 | 0.9132 | 12.7605 | — | 1.0000 | — | — |
| hierarchical | 2 | average | 37 / 3 | 0.4568 | 0.9132 | 12.7605 | — | 1.0000 | — | — |
| hierarchical | 3 | ward | 31 / 3 / 6 | 0.2970 | 1.2588 | 12.0686 | — | 0.8899 | — | — |
| hierarchical | 3 | complete | 7 / 3 / 30 | 0.2942 | 1.2898 | 12.5936 | — | 0.7521 | — | — |
| hierarchical | 3 | average | 36 / 3 / 1 | 0.3519 | 0.7561 | 8.7077 | — | 0.9380 | — | — |
| hierarchical | 4 | ward | 6 / 3 / 18 / 13 | 0.1657 | 1.4490 | 11.4776 | — | 0.6879 | — | — |
| hierarchical | 4 | complete | 30 / 3 / 6 / 1 | 0.2747 | 1.0427 | 9.8592 | — | 0.6810 | — | — |
| hierarchical | 4 | average | 3 / 35 / 1 / 1 | 0.3197 | 0.6712 | 7.5266 | — | 0.9243 | — | — |
| hierarchical | 5 | ward | 18 / 3 / 5 / 13 / 1 | 0.1732 | 1.2293 | 10.1820 | — | 0.7064 | — | — |
| hierarchical | 5 | complete | 3 / 24 / 6 / 1 / 6 | 0.1851 | 1.1606 | 9.7787 | — | 0.7559 | — | — |
| hierarchical | 5 | average | 35 / 2 / 1 / 1 / 1 | 0.3016 | 0.5898 | 6.5507 | — | 0.7882 | — | — |

## 원본 자료

- [실행 설정](../../clustering/development_motion/experiment_config.json)
- [추출 집계](../../clustering/development_motion/feature_extraction_summary.json)
- [탐색 특징 행렬](../../clustering/development_motion/clustering_features_data1_exploratory.csv)
- [단계별 기록](../../clustering/development_motion/phase_segmentation_results.csv)
- [전체 모델 지표](../../clustering/development_motion/data1/clustering_metrics.csv)
- [에피소드별 군집 배정과 GMM 소속 확률](../../clustering/development_motion/data1/episode_cluster_assignments.csv)
- [전처리 객체](../../clustering/development_motion/data1/preprocessing_pipeline.joblib)
- [GMM tied K=2 산점도](../../clustering/development_motion/data1/candidates/gmm_tied_k2/cluster_visualization.png)
- [계층적 complete K=2 덴드로그램](../../clustering/development_motion/data1/candidates/hierarchical_complete_k2/dendrogram.png)
- [네 손가락 적용 후 검증 기록](../../clustering/development_four_fingers/validation_report.md)
- [독립 검증 입력의 비교 중단 기록](../../clustering/development_phase_audit/clustering_results_data1.json)
- [특징 명세](../../../src/features/clustering/README.md)

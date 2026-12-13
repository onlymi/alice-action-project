# Data1 전체 조합 실험 설계

## 입력과 고정 조건

Data1 프로필의 `experiment.data1.local.json`을 기준으로 변환본 `data/raw/data1_sim`, 열 매핑 `config/sim_column_mapping.json`, 왼손·state·rad·수동 고정 개방 보정 및 기존 특징 정의를 사용합니다. 아래 순서대로 모델에 입력합니다. 현재 설정으로 각 그룹의 이름과 최종 입력 순서를 검증했습니다.

| 그룹 | 입력 순서 |
| --- | --- |
| Group 1 | `pre_opening_arm_speed`, `pre_opening_mean_finger_speed`, `tracking_error_mae`, `post_opening_wrist_speed`, `post_opening_arm_speed` |
| Group 2 | `approach_tracking_error_std`, `grasp_lift_thumb_finger_gap_mean`, `lift_hand_closure_slope`, `post_release_palm_angular_speed_max`, `transport_palm_y_velocity_mean` |
| Group 3 | Group 1의 5개 뒤에 Group 2의 5개 |

| 모델 | 고정값 |
| --- | --- |
| Logistic Regression L2 | Data1의 기존 배치 설정 `C=1.0`, `solver=lbfgs`, `l1_ratio=0.0`, `max_iter=5000`, `class_weight=null`. 모델 seed는 기존 lbfgs와 함께 모든 실행에서 42로 명시합니다. 기존 구성에서 이 필드는 null이었습니다. |
| RBF-SVM | Data1 설정의 빈 파라미터가 기존 팩토리에서 `C=1.0`, `gamma="scale"`, `kernel="rbf"`, `random_state=42`로 해석됩니다. `scale`은 고정 규칙이며 실제 수치 gamma는 변환된 학습 행의 분산과 특징 수로 결정됩니다. |

로컬 scikit-learn 1.9.1에서 기존 모델 생성 및 기본값 해석을 fit 없이 확인했습니다. 실행 시 요청값과 해석된 파라미터, scikit-learn 버전 및 입력 순서를 저장합니다.

| 증강 조건 | 상세 설정 | 복제 수 |
| --- | --- | --- |
| Baseline | 증강 비활성 | 0 |
| Jittering | `amplitude_rad=0.005`, `include_fingers=false` | 1, 3, 5 |
| Smooth | `amplitude_rad=0.05`, `knot_spacing_seconds=0.5`, `include_fingers=false` | 1, 3, 5 |
| Local Time Warp | Data1 로컬에 전용 오버라이드가 없어 실행 코드의 기본값 `warp_segments_range=[1,1]`, `warp_rows_range=[1,3]`, `max_gap_seconds=null` 사용. 기존 Quintic Hermite 구현이 손가락을 포함한 좌우 Action/State에 공동 시간축을 적용합니다. | 1, 3, 5 |

양수 복제는 `seed=42`, `save_timeseries=true`입니다. Jittering과 Smooth는 같은 관절의 Action/State에 동일한 잡음을 더하므로 해당 프레임의 두 값 차이는 부동소수점 오차 범위에서 보존됩니다. 모든 방식에서 복제본은 원본 라벨을 상속합니다. 변형 후 물리적 라벨 보존은 이 단계에서 실증하지 않았습니다. 결과에는 방식별 고정 설정의 비교로 기록합니다.

## 분할과 누수 검증

- 변환본 48개에서 Success 27개와 Failure 21개, 파일 SHA-256 48개가 모두 고유함을 확인했습니다. 라벨은 Success=1, Failure=0입니다. Seed 42는 `data/splits_data1_sim`의 실제 manifest 12개를 사용합니다. 각 manifest의 순서와 원본 에피소드 ID·라벨이 `data/splits_data1`의 대응 manifest와 일치했습니다.
- Seed 43·44는 기존 splitter의 클래스별 파일 정렬, 단일 seed 기반 클래스별 셔플, 클래스당 Test 4개 선취, Development의 클래스 순서 연속 순환 배정으로 검증했습니다. 두 분할은 메모리에서만 생성했습니다. 실행용 manifest와 원본 SHA-256 목록은 구현 단계에서 전용 Seed 경로에 저장합니다.
- 세 Seed 모두 Development 40개(23/17), Test 8개(4/4), Fold Train 32개 및 Valid 8개를 확인했습니다. Fold 1~3은 Train 18/14, Valid 5/3이며 Fold 4~5는 Train 19/13, Valid 4/4입니다. 정규화한 원본 에피소드 ID로 Development/Test와 각 Train/Valid의 교집합이 비어 있고, 각 Development 에피소드가 Valid에 정확히 한 번 들어가는 것을 확인했습니다. 같은 Seed의 모든 조건은 동일한 manifest를 공유합니다.
- Seed 간 Test는 42–43, 42–44, 43–44에서 각각 2개씩 겹칩니다. 다른 Seed에서 Test였던 에피소드가 해당 Seed의 Development에 포함됩니다. Seed 42의 Test 8개는 기존 Group 3 RBF-SVM Test 예측 파일의 평가 대상 8개와 일치했습니다. 기존 특징·모델 설정의 선정 이력이 새 분할의 평가 행에 걸쳐 있을 수 있으므로 선정 편향을 기록합니다. Seed 간 집계는 기술통계로 사용하고, 조건은 첫 실행 전에 고정합니다.
- 기존 CV는 원본 Train·Valid 특징을 각각 에피소드 단위로 계산한 뒤 Train에만 증강을 붙입니다. 모델 팩토리의 `StandardScaler → classifier` 전체가 학습 행에 적합되고 Valid는 원본 특징으로 예측합니다. 최종 Test는 모든 Seed의 CV가 완료된 뒤 각 동일 조건을 Development 전체(증강 조건은 해당 파생본 포함)에 새로 적합하고 원본 Test만 예측합니다.
- 캐시 조회와 학습 직전에 `dataset + 원본 episode_id`를 기준으로 허용 집합을 확인합니다. 변환본·파생본은 같은 원본으로 추적합니다. 각 증강 행의 원본 ID가 해당 Train 또는 최종 Development에 속하고 Valid/Test에는 속하지 않으며 라벨이 원본과 일치해야 합니다. Data1 경로도 `data/raw/data1_sim`으로 검사합니다. 현재 공통 manifest 로더의 Data1 경로 예외 때문에 이 검사가 필요합니다.

## 조합, 저장 및 실행 검증 기준

- 조합을 열거해 Seed당 `3 × 2 × (1 + 3 × 3) = 60`개의 고유 조건을 확인했습니다. Seed당 baseline 6개, 증강 54개이며 세 Seed에서 CV 180건과 Test 180건입니다. 학습 예산은 Fold CV 900회와 최종 Test 180회로 총 1,080회입니다. 개별 검증은 실제 배치 키를 사용하는 CV 조건을 먼저 실행하고 검증된 결과를 배치에서 재사용합니다. 단일 최종 Test 경로 점검도 전체 CV 완료 이후 실제 키로 실행합니다. 성공한 조건의 재실행을 학습 예산에 포함하지 않으며 중단 후 재시도로 추가 fit이 발생하면 실측 횟수에 기록합니다.
- 시계열은 원본 ID·원본 바이트 해시·방식의 전체 설정·증강 seed·복제 번호·변환 코드 버전 및 입력 매핑을 식별자로 삼습니다. RNG가 원본 ID와 복제 번호 기준이므로 동일 조건의 1·3개 복제는 5개 조건의 앞부분을 사용할 수 있습니다. Time Warp는 이전 복제의 삽입 계획을 반영하므로 같은 에피소드의 복제를 1부터 순차 생성하고 계획을 보존합니다. fold/Seed/모델 간 공유는 현재 학습 manifest로 허용된 행을 고른 뒤 수행합니다. 캐시 준비도 허용된 학습 집합 안에서 요청된 복제까지만 수행합니다.
- 특징 캐시는 시계열 식별자에 Data1 특징 설정·매핑·특징 코드 및 입력 목록을 결합합니다. 특징 그룹 간 열 재사용은 그룹별 추출과 같음을 확인한 경우에 적용합니다. 선택 벡터의 유한성을 검사하고, 원본과 동일한 특징 복제본도 원본 ID와 함께 `feature_unchanged=true`로 감사 파일에 기록한 뒤 학습 행에 포함합니다. 검출 실패는 해당 조건과 원본/복제 ID를 기록하고 완료 처리하지 않습니다. scaler나 적합된 모델은 서로 다른 학습 집합에서 공유하지 않습니다.
- Data1 변환 CSV는 총 8,519,800바이트이며 최대 파일은 269,005바이트입니다. 캐시를 Seed 간 공유하면 시계열은 최대 `48 × 3 × 5 = 720`개, 원본 크기 환산 약 128 MB입니다. 모든 조건·Fold·최종 학습에서 개별 복제본을 저장할 경우 `3 Seed × 6 모델·그룹 × 3 방식 × (1+3+5) × (5×32+40) = 16,200`개, 평균 원본 크기 환산 약 2.88 GB입니다. 관측 최대 원본 크기로 환산하면 약 4.36 GB입니다. 이는 CSV 직렬화·추가 행, 특징·모델·로그 이전의 추정치입니다. 점검 시 가용 공간은 66 GiB였습니다. 실제 저장량은 승인된 개별 실행에서 확인합니다.
- 기존 `batch-cv`는 공통 증강 상세 설정 한 세트와 그룹별 활성화만 지원합니다. 증강 설정 생성자는 copies=0을 허용하지 않으므로 조합의 0을 비활성 설정으로 변환합니다. 기존 Test 진입점은 증강 활성 시 중단하므로 전용 비교 경로에서 최종 Development 학습 증강을 지원해야 합니다. 기존 진입점을 보존하며 개별/Batch가 동일한 조건 ID와 실행 로직을 사용하도록 설계합니다.
- 전용 결과 루트 `outputs/data1/full_factorial/`에서 Seed와 조건별로 manifest, 설정 스냅샷, 실제 모델 메타데이터, 결과, 로그와 상태를 저장합니다. 재사용 전에 분할과 원본 해시, 설정, 입력 순서, 코드·의존성 버전과 필수 결과의 완결성을 확인합니다. 완료 표식은 모든 필수 파일이 저장된 뒤 확정하고 실패·중단 기록도 보존합니다. 다른 설정이나 기존 결과는 별도 경로를 사용합니다.
- 구현 후에는 합성 데이터로 조합 수, 원본/변환본/증강본의 경계 위반 차단, 학습 행과 scaler 적합 범위, cache key 및 재개 동작을 확인합니다. 승인된 개별 실행에서 baseline과 세 증강 경로 및 두 모델을 확인한 뒤 전체 CV 배치를 진행합니다. 기존 지표·로그 형식에 맞춰 Fold별 지표와 표본 표준편차, OOF 및 Test 예측, Success/Failure 지표·혼동행렬, 완료/실패 상태와 소요 시간 및 결과 경로를 남깁니다. 보고서는 `seed_42.md`, `seed_43.md`, `seed_44.md`, `experiment_summary.md`로 작성하며 종합 평균·표준편차는 같은 조건의 Seed별 CV와 Test를 각각 집계합니다.

이번 검증은 기존 분할과 원본 파일, 설정 해석 및 코드 경로, Seed 43·44의 메모리상 분할에 한정했습니다. 구현 후 실행 경로, 실제 산출물 크기와 증강 특징 가용성은 후속 검증 항목입니다.

실제 실행 시 Local Time Warp가 생성한 일부 복제본의 선택 특징이 원본과 같아 개별 CV가 중단됐습니다. 사용자 지시에 따라 해당 복제본을 제외하지 않고 학습에 포함하도록 처리했으며, `feature_unchanged` 값을 CV 및 Test 증강 감사 파일에 기록합니다. 증강 알고리즘과 조건은 바꾸지 않았습니다.

## 전용 실행 경로

프로젝트 루트에서 Data1 로컬 설정을 지정합니다. 아래 명령은 실제 데이터에서 특징 계산·증강·학습·평가를 실행하므로 해당 실행 단계의 명시적 허가가 필요합니다. 각 개별 CV 조건은 배치에서 같은 조건으로 재사용됩니다.

```bash
export ALICE_EXPERIMENT_CONFIG=experiment.data1.local.json
export PYTHONPATH=src

.venv/bin/python -m training.full_factorial individual-cv --seed 42 --group group1 --model logistic_regression_l2 --method none --copies 0
.venv/bin/python -m training.full_factorial individual-cv --seed 42 --group group1 --model rbf_svm --method jittering --copies 1
.venv/bin/python -m training.full_factorial individual-cv --seed 42 --group group1 --model rbf_svm --method smooth --copies 1
.venv/bin/python -m training.full_factorial individual-cv --seed 42 --group group1 --model rbf_svm --method local_time_warp --copies 1
.venv/bin/python -m training.full_factorial batch-cv

.venv/bin/python -m training.full_factorial individual-test --seed 42 --group group1 --model logistic_regression_l2 --method none --copies 0
.venv/bin/python -m training.full_factorial batch-test
```

개별 CV에서 네 증강 조건과 두 모델을 확인한 후 배치 CV를 시작합니다. 모든 Seed의 CV 결과 180개에 대해 입력 및 결과 파일 무결성 확인이 끝난 뒤 개별 Test를 실행하고, 개별 Test 완료 후 배치 Test를 시작합니다. 실패하면 해당 시도 로그와 상태를 보존하고 중단합니다. 같은 명령을 다시 실행하면 일치하는 완료 결과를 검사해 재사용하고 미완료 조건에서 시작합니다.

`outputs/data1/full_factorial/plan.json`에는 고정 조합, 입력 지문 및 예상 fit 횟수가 저장됩니다. 원본·분할·특징 설정·URDF·코드·설치된 패키지가 달라져 저장된 계획과 일치하지 않으면 중단합니다. 각 조건의 `attempt_*/experiment_config.json`, `experiment_log.md`, `runtime.json`과 결과 파일, 완료 표식을 보존합니다. `fit_events.jsonl`은 시도별 fit 시작을 기록합니다. Fold별 및 최종 `fit_parameters.json`에는 실제 scaler 통계와 RBF gamma 수치를 저장합니다.

시계열 캐시는 원본 해시·원본 ID·증강 설정·특징 설정·코드 및 환경을 기준으로 공유합니다. 특징 캐시는 해당 시계열과 요청 특징 목록을 기준으로 검증합니다. 복제 수가 증가하면 기존 순번의 시계열을 재사용하며 Time Warp의 이전 삽입 계획을 복원합니다. 생성 및 조회 전 현재 학습 집합과 Valid/Test의 원본 ID를 확인합니다. 결과 재사용 시 결과 파일과 해당 결과가 참조한 캐시 파일의 해시를 확인합니다.

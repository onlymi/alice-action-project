# alice-action-project
### 추가 동작 특징 선택

`src/features/config.py`의 `FEATURE_NAMES`에 아래 이름을 원하는 순서로 넣으면
`train_baseline.py`가 해당 특징만 추출합니다. 빈 튜플은 기존 통계 모드를 유지합니다.
동작 특징에는 `train_baseline.py`의 `FEATURE_CONFIG`에 손가락별 닫힘·열림 기준값이 필요합니다.

```python
FEATURE_NAMES = (
    "post_opening_wrist_speed",  # 개방 완료 후 손목 3개 관절의 평균 절댓값 속도
    "post_opening_arm_speed",  # 개방 완료 후 어깨 3개·팔꿈치 1개 관절의 평균 절댓값 속도
    "opening_duration_s",  # 손가락 개방 시작부터 완료까지 걸린 시간(초)
    "pre_opening_joint_speed",  # 개방 직전 선택한 부위의 평균 절댓값 속도
    "post_opening_max_joint_speed",  # 개방 완료 후 선택한 부위의 최대 절댓값 속도
    # "post_opening_joint_travel",  # 개방 완료 후 관절별 누적 이동량의 평균
    "finger_completion_spread_s",  # 손가락별 개방 완료 시각의 최대 차이(초)
    "opening_progress_reversal",  # 개방 중 다시 닫히는 진행도 감소량의 손가락별 평균
    "pre_opening_still_duration_s",  # 개방 직전 선택한 모든 관절이 정지 기준을 유지한 시간(초)
    "post_opening_mean_abs_acceleration",  # 개방 완료 후 선택한 부위의 평균 절댓값 가속도
    "post_opening_max_abs_acceleration",  # 개방 완료 후 선택한 부위의 최대 절댓값 가속도
    "tracking_error_mae",  # 개방 중 명령(action)과 상태(state)의 평균 절댓값 오차
    "tracking_error_max_abs",  # 개방 중 명령(action)과 상태(state)의 최대 절댓값 오차
    "opening_joint_velocity_std",  # 개방 전후 관절 속도 표준편차의 관절별 평균
)
```

| 이름 | 계산 규칙 |
|---|---|
| `post_opening_wrist_speed` | 완료 후 창에서 손목 관절 3개의 시간 가중 평균 절댓값 속도를 관절 간 평균 |
| `post_opening_arm_speed` | 완료 후 창에서 어깨 3개·팔꿈치 1개의 시간 가중 평균 절댓값 속도를 관절 간 평균 |
| `post_opening_joint_speed` | 완료 후 창에서 `post_velocity_group`으로 선택한 부위의 평균 절댓값 속도 |
| `pre_opening_joint_speed` | 시작 전 창에서 시간 가중 평균 절댓값 속도, 관절 간 평균 |
| `post_opening_max_joint_speed` | 완료 후 창에 걸치는 시간 간격과 모든 관절의 최대 절댓값 속도 |
| `post_opening_joint_travel` | 완료 후 창에서 절댓값 속도×겹침 시간의 합, 관절 간 평균 |
| `finger_completion_spread_s` | 시작 이후 손가락별 완료 기준·유지 시간을 처음 충족한 구간 시작 시각의 범위 |
| `opening_progress_reversal` | 개방 시작~완료 샘플에서 진행도 감소량의 합, 손가락 간 평균 |
| `pre_opening_still_duration_s` | 시작 직전 모든 관절 속력이 기준 이하인 연속 구간 길이; 에피소드 시작까지 탐색 |
| `post_opening_mean_abs_acceleration` | 구간 속도를 시간 중점에 놓고 차분; 중점 사이 시간으로 가중 평균 후 관절 간 평균 |
| `post_opening_max_abs_acceleration` | 위 가속도의 모든 관절·시간 최대 절댓값 |
| `tracking_error_mae` / `tracking_error_max_abs` | 개방 시작~완료 샘플에서 같은 관절의 action−state 절댓값 평균 / 최대 |
| `opening_joint_velocity_std` | 시작 전 창~완료 후 창의 부호 있는 속도에 대한 시간 가중 모집단 표준편차, 관절 간 평균 |
| `stage_duration_s__단계이름` | CSV 단계 주석이 해당 이름인 시간 간격의 길이 합; 재시도 구간도 합산 |

일반 운동·추종 특징은 모두 `post_velocity_group` 설정을 따릅니다.
`"wrist"`는 손목 3개, `"arm"`은 어깨 3개·팔꿈치 1개, `"wrist_and_arm"`은 7개 전체입니다.
`post_opening_wrist_speed`와 `post_opening_arm_speed`는 일반 설정과 관계없이 이름에 지정한 부위를 각각 계산합니다.
따라서 두 특징을 함께 선택하면 손목과 팔의 움직임을 구분할 수 있습니다.

같은 부위의 고정 관찰 구간에서는 **누적 이동량 = 관찰 시간 × 평균 절댓값 속도**입니다.
`post_opening_joint_speed`와 `post_opening_joint_travel`은 둘 중 하나만 선택하세요.
이동량의 선택 부위가 손목 또는 팔이면 해당 부위의 이름 있는 속력 특징과 함께 선택하는 것도 오류로 처리합니다.
이전 실험에서 이동량은 설정과 달리 7개 전체를 사용했습니다. 수정 후에는 설정을 따르므로 이전 결과와 의미가 달라질 수 있습니다.
실험의 특징 버전을 `motion_v3`로 변경했으며, 이전 결과는 그대로 보관됩니다.
전후 창은 각각 `pre_opening_window_seconds`, `post_opening_window_seconds`로 정하며 기본값은 0.5초입니다.
관절 위치는 샘플 사이에서 선형으로 변한다고 가정합니다. 위치 단위가 동일한 관절끼리 집계해야 합니다.
가속도는 완료 후 창에 온전히 들어오는 시간 간격이 최소 2개 필요합니다.
실제 관절 단위·샘플링 노이즈에 따라 해석이 달라지므로 단위와 필터링 조건을 확인하세요.

정지 시간을 선택할 때는 `FEATURE_CONFIG`에 `still_speed_threshold`를 지정하세요.
기준 단위는 관절 위치 단위/초이며 임의의 기본 임계값은 사용하지 않습니다.

작업 단계 시간은 관절값만으로 접근·잡기·들기를 추정하지 않습니다.
CSV에 `stage` 같은 단계 주석 컬럼을 추가하고 다음과 같이 설정합니다.

```python
# train_baseline.py의 FEATURE_CONFIG에 추가
stage_column="stage",
stage_names=("approach", "grasp", "lift", "release"),
# config.py의 FEATURE_NAMES에는 원하는 항목 추가
# "stage_duration_s__approach",  # 접근 단계의 총 소요 시간(초)
# "stage_duration_s__grasp",     # 잡기 단계의 총 소요 시간(초)
# "stage_duration_s__lift",      # 들기 단계의 총 소요 시간(초)
# "stage_duration_s__release",   # 놓기 단계의 총 소요 시간(초)
```

각 행의 단계는 해당 시각부터 다음 행 시각까지 적용됩니다. 마지막 행 이후 시간은 계산하지 않습니다.
요청한 단계가 없거나 주석·관절 데이터가 누락되거나 관찰 창이 부족하면 오류를 반환합니다.
`action`과 `state`는 같은 시각에 정렬되고 같은 단위여야 하며, 추종 오차에 별도 지연 보정은 적용하지 않습니다.
직접 호출할 때는 `extract_episode_features(path, config, feature_names=(...))`로 선택합니다.
`feature_names`를 생략하면 기존 두 특징을 반환합니다.

검증: `.venv/bin/python -m unittest discover -s tests -v`

### 로봇 관절 사양과 기준값

관절 하한·상한, 속도·effort, 회전축과 mimic 관계는 `src/robot/joints.py`에서 URDF를 읽어 제공합니다.
범위 검사 활성화 및 URDF 끝점 개방 기준 선택 방법은 [robot README](src/robot/README.md)를 참고하세요.
실험 결과에는 `robot_joint_info.json`이 추가되며 최종 모델에도 사양이 저장됩니다.
기본 수동 모드의 파지 기준값은 실제 데이터에서 지정해야 합니다.

### 특징 수별 결과 폴더

선택한 특징 수에 따라 결과를 분리합니다. 특징 수는 실제 모델 입력인 `ACTIVE_FEATURE_NAMES`의 길이입니다.

```text
outputs/baseline/
├── custom/
│   ├── 1_features/
│   │   └── lda/cv_실행시각/
│   └── 2_features/
│       ├── lda/cv_실행시각/
│       └── lda/test_실행시각/
└── statistics/
    └── 104_features/
        └── lda/cv_실행시각/
```

각 실행 폴더에는 기존처럼 로그·지표·예측·특징값 등이 저장됩니다.
같은 개수의 다른 특징 조합도 실행 시각별로 분리되며, 사용한 특징 이름은 로그에서 확인할 수 있습니다.
기존 결과 폴더는 이동하지 않고 이후 실행부터 새 구조를 사용합니다.

### 모델 선택: LDA / SVM / 결정트리 / KNN / K-means

`src/models/config.py`의 `MODEL_CONFIG.name`을 `lda`, `linear_svm`, `nu_svm`, `rbf_svm`, `decision_tree`, `knn`, `kmeans` 중 하나로 설정합니다.
`parameters`로 해당 모델의 하이퍼파라미터를 지정할 수 있습니다. 특징 선택은 기존 `FEATURE_NAMES`를 사용합니다.

```sh
.venv/bin/python src/train_baseline.py cv --model linear_svm
.venv/bin/python src/train_baseline.py cv --model nu_svm
.venv/bin/python src/train_baseline.py cv --model rbf_svm
.venv/bin/python src/train_baseline.py cv --model decision_tree
.venv/bin/python src/train_baseline.py cv --model knn
.venv/bin/python src/train_baseline.py cv --model kmeans
```

`--model`을 생략하면 설정 파일의 이름·파라미터를 사용하고, 지정하면 해당 모델의 기본값을 사용합니다.
결과는 `outputs/baseline/{특징 모드}/{특징 수}_features/{모델명}/{실행 모드}_실행시각/`에 저장됩니다.
실제 모델 설정은 `model_config.json`에 남깁니다.
모델별 설명, 최종 Test 실행, 새 모델 등록 방법은 [models README](src/models/README.md)를 참고하세요.

> 독립 증강은 지정한 Fold Train에 적용됩니다. 실제 데이터 증강과 학습 실행에는 별도 실행 허가가 필요합니다.

# 관절 시계열 잡음 증강

`experiment.local.json`의 `augmentation`으로 설정합니다. 생략하면 비활성입니다.
`experiment.example.json`에도 같은 항목이 있으며, 예제는 자동 증강을 피하도록 `enabled: false`로 제공합니다.
실제 실행 여부와 방식은 현재 local 설정을 확인합니다.

```json
"augmentation": {
  "enabled": true,
  "method": "smooth",
  "save_timeseries": true,
  "include_fingers": true,
  "copies_per_original": 1,
  "amplitude_rad": 0.005,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

- `method`: `"smooth"`는 기존 코사인 보간 잡음, `"jittering"`은 프레임·관절별 독립 균등 잡음입니다. 생략하면 기존 실행과 동일한 smooth입니다. 알 수 없는 이름은 오류입니다.
- `save_timeseries`: `true`면 증강 시계열 CSV를 보존하고, `false`면 특징 계산 후 임시 파일을 삭제합니다. 생략 시 `true`입니다. CV와 미리보기에 동일 적용됩니다. 특징 CSV와 증강 설정 JSON은 두 경우 모두 저장합니다.
- `amplitude_rad`: 위치 잡음의 절댓값 상한(표준편차가 아님). 0.005 rad는 약 0.29도인 초기 후보입니다.
- `knot_spacing_seconds`: smooth에서만 사용하는 값입니다. jittering에서는 결과에 영향을 주지 않습니다. 잡음 기준점을 뽑는 시간 간격. 관절별 독립 균등 잡음 기준점을 코사인으로 보간해 위치와 1차 미분이 부드럽게 이어지도록 합니다. 값이 작을수록 속력 변형이 커집니다.
- `include_fingers`: `true`면 `finger_joint_suffixes`의 손가락도 같은 크기의 선택한 방식 잡음으로 변형합니다. `false` 또는 생략 시 손목·팔만 변형합니다.
- `copies_per_original`: 각 클래스의 모든 Train 원본에 같은 개수의 증강본을 추가합니다.
- 고정 손 설정을 따르거나 자동 판정 시 원본 state에서 고른 손을 사용합니다. 선택한 손목·팔에 적용합니다. `include_fingers=true`면 설정된 손가락에도 적용하며 timestamp는 유지합니다. 목록에 없는 손가락(현재 엄지 회전 등)은 변형하지 않습니다.
- 동일 관절의 action/state에 동일 잡음을 더하므로 샘플별 action−state 차이는 유지됩니다. 손가락을 유지하면 개방 시점과 추종 오차 특징도 수치 오차를 제외하면 유지됩니다. 손가락을 변형하면 개방 시점을 다시 검출하므로 특징 관찰 구간과 추종 오차 평균값도 달라질 수 있습니다. 개방 검출 실패 시 원본으로 대체하거나 건너뛰지 않고 오류로 종료합니다.
- 이 설정은 센서 잡음의 실측 추정값이 아닙니다. 라벨 보존과 성능 향상이 입증된 설정도 아닙니다.

## 학습과 분리해 증강 CSV 저장

선택한 Fold의 `train.csv`를 기준으로 원본 에피소드별 증강본을 생성합니다. Fold Train과 Valid가 Development를 구성하고 Test와 겹치지 않는지 확인합니다.
고정 Test 목록은 중복 확인에 사용하며 Test 시계열에는 잡음을 적용하지 않습니다.
프로젝트 루트에서 원하는 방식을 지정합니다.

```bash
./augment default smooth --fold 1
./augment data2 jittering --fold 1
./augment data2 local_time_warp --development
./augment data2 local_time_warp --test
```

`default`는 `experiment.local.json`을 읽습니다. `combined`, `data1`, `data2`는
각각 `experiment.<프로필>.local.json`을 읽습니다. 명령마다 프로필을 지정하며 터미널에
설정 선택이 남지 않습니다.

진폭·복제 수·손가락 포함 여부·seed·smooth 기준점 간격은 실험 JSON의
`augmentation`을 사용합니다. 명령이 잡음 방식을 선택하고 CSV를 항상 저장하므로
이 명령을 쓰기 위해 `enabled`나 `save_timeseries`를 바꿀 필요는 없습니다.
`feature_config`의 관절 매핑과 작업 손 설정을 사용하며, 자동 모드는 원본에서 작업 손을 정합니다.

`--development`는 모든 Fold Train과 전체 Development의 증강본을 각각 생성합니다.
`--test`는 팀 공유용으로 현재 Test 원본만 증강해 별도 `test/`에 저장합니다.
이 출력은 이 연구의 학습이나 평가에 사용하지 않습니다. Test 평가는 원본으로 수행합니다.
출력 설정에는 `source_split: test`, `purpose: external_sharing_only`가 기록됩니다.
Development 증강본은 최종 Development 학습용이며 Fold 검증에는 해당 Fold Train 결과만 사용합니다.
저장 위치는 `data/augmentation/<데이터셋>/<방식>/fold_<번호>/` 및 `development/`입니다.
동일 위치를 다시 생성하면 CSV와 기록 파일이 교체됩니다. 기존 실행시각 폴더는 유지됩니다.
`fail/`, `success/` 아래 CSV와 `augmentation_manifest.csv`, `augmentation_config.json`을
저장합니다. 목록에서 원본 ID·경로, 증강본 상대경로, 라벨, 복제 번호와 작업 손을 확인할 수 있습니다.
이 명령은 특징 계산과 모델 학습·평가를 수행하지 않습니다. 저장본을 나중에 학습에 연결할 때는
각 Fold에서 원본과 증강본을 함께 묶고 해당 Fold의 Train 원본에서 나온 증강본만 학습에 넣습니다.

## 첫 확인: Fold 1 Train 미리보기

프로젝트 루트에서:

```bash
PYTHONPATH=src .venv/bin/python -m augmentation.preview
```

`outputs/data1/analysis/augmentation_preview/생성시각/`에 성공·실패 각 1개의 손목·팔 시계열 PNG,
Fold 1 Train 32개 전체의 원본·증강 특징과 차이를 기록한 `feature_changes.csv`, 설정 JSON을 저장합니다.
`save_timeseries=true`이면 미리보기의 증강 시계열도 `augmented_timeseries/`에 보존하고 `feature_changes.csv`의 `augmented_path`로 연결합니다.
미리보기는 학습을 수행하지 않으며 Valid·Test를 읽지 않습니다.

## CV 실행

```bash
.venv/bin/python src/train_baseline.py cv
```

각 Fold Train의 원본 시계열을 일시 복사해 잡음을 추가한 뒤 기존 추출기로 특징을 재계산합니다.
원본 32개 + 증강 (32 × copies_per_original)개로 StandardScaler와 모델을 학습합니다. Valid 8개는 원본 그대로,
OOF도 원본 40개만 평가합니다. Train accuracy는 원본 Train에 대한 점수입니다.
원본 CSV와 분할은 변경하지 않습니다. `save_timeseries=true`이면 증강 시계열은 각 Fold의 `augmented_timeseries/`에 CSV로 보존하며, 해당 파일에서 특징을 재계산합니다.
`save_timeseries=false`이면 임시 시계열에서 같은 특징을 계산한 뒤 시계열은 삭제하고, `augmented_path`는 빈 값으로 기록합니다. 동일 seed에서 저장 여부는 특징값과 학습 입력에 영향을 주지 않습니다.
원본과 수치상 같은 특징만 생성하면 복제로 학습하지 않고 오류로 종료합니다.

결과 폴더의 `augmentation_config.json`과 Fold별 `augmented_train_features.csv`에 설정,
원본 경로·증강 파일 상대경로(`augmented_path`)·라벨·복제 번호·증강 특징값·원본 대비 차이를 기록합니다.
같은 seed와 Fold·원본 순서로 재현됩니다. 저장한 설정과 원본으로 증강 시계열을 다시 생성할 수 있습니다. 저장된 CSV는 확인용이며, 다음 실행에서 자동 재사용하지는 않습니다.

증강 없이 비교하려면 `enabled`만 `false`로 바꾸고 같은 CV를 실행하세요.
batch-cv에서도 공통 증강 설정이 각 조합 Train에 적용됩니다.
증강이 켜져 있으면 `test` 실행은 차단합니다. 기존 Test 결과를 다시 평가하지 않습니다.

## 파일

- `config.py`: 설정 검증
- `transforms.py`: 부드러운 잡음·Jittering과 action/state 공통 변형
- `generate.py`: 학습과 분리한 증강 CSV 생성 및 출처 기록
- `training.py`: Train 전용 특징 재계산과 출처 기록
- `preview.py`: 원본·증강 비교 그림과 특징 변화표
- `alice_augmentation_plan_and_results.md`: 이전 설계와 실험 기록 양식

## batch 그룹별 증강 켜기·끄기

그룹을 `{"features": ["특징명"], "augmentation_enabled": true}` 형식으로 지정하면
공통 `enabled`보다 그룹의 사용 여부가 우선합니다. 잡음 강도·개수·seed는 공통입니다.
[로컬 설정 문서](../../docs/experiment_guide.md)의 A/B 예시를 참고하세요.
기존 특징 배열 형식은 공통 사용 여부를 따릅니다.

## 프레임별 독립 잡음 Jittering

```json
"augmentation": {
  "enabled": true,
  "method": "jittering",
  "save_timeseries": false,
  "include_fingers": true,
  "copies_per_original": 3,
  "amplitude_rad": 0.001,
  "knot_spacing_seconds": 0.5,
  "seed": 42
}
```

`q_aug(t,j) = q(t,j) + epsilon(t,j)`이며, epsilon은 각 프레임과 관절마다 독립적으로 `Uniform(-amplitude_rad, +amplitude_rad)`에서 뽑습니다. 이번 구현은 Gaussian Jittering이 아닙니다. `amplitude_rad`의 기존 의미인 **최대 절댓값**을 유지하고 표준편차로 바꾸지 않았습니다. 0.001rad는 약 0.057도인 작은 시작 후보이며, 센서에서 실측한 값이나 최적값이 아닙니다.

동일 관절의 action/state에는 같은 epsilon을 적용해 해당 시각의 추종 오차를 유지합니다. 따라서 action/state 사이까지 독립 잡음을 넣는 방식은 아닙니다. 선택한 손과 관절에만 적용하고 원본·timestamp·Valid·Test는 유지합니다. Train 증강 시계열에서 특징을 다시 계산하는 기존 흐름과 저장 옵션을 그대로 사용합니다. batch/nested에서도 공통 method와 강도를 사용하고 그룹별 증강 여부가 우선합니다.

프레임 사이 독립 잡음은 `(epsilon(t+1)-epsilon(t))/dt`로 속도에 반영됩니다. 같은 amplitude의 smooth보다 속력·가속도가 크게 흔들릴 수 있어 이전 0.3/0.5rad를 그대로 사용하지 않습니다. 손가락까지 변형하면 개방 시점·50% 통과 시각이 달라지거나 검출이 실패할 수 있습니다. 해당 오류를 원본 대체나 에피소드 제외로 숨기지 않습니다.

현재 로컬 설정은 method=jittering, amplitude_rad=0.001로 준비했습니다. 나머지 증강 사용 여부·손가락 포함·복제 수·저장 여부·seed 및 특징·모델은 기존 값을 유지했습니다. `knot_spacing_seconds`는 향후 smooth 전환을 위해 남겨두되 jittering에서는 사용하지 않는다고 실행 로그에 표시합니다. 실제 적용 method는 실행 로그, augmentation_config.json, batch/nested의 설정 스냅샷에 기록됩니다.

기존 방식으로 돌아가려면 `method`를 `"smooth"`로 바꾸면 됩니다. 같은 seed라도 방식이 달라지면 다른 잡음이 생성됩니다. 같은 방식·seed·Fold·원본 순서·설정에서는 재현됩니다. CV 실행 명령은 기존과 같습니다.

### Quintic Hermite Local Time Warping

설정의 `augmentation`에 아래 값을 지정하면 Fold Train 증강에 적용됩니다.
Smooth Noise는 기존처럼 `method: "smooth"`로 선택합니다.

```json
{
  "enabled": true,
  "method": "local_time_warp",
  "copies_per_original": 1,
  "warp_segments_range": [1, 2],
  "warp_rows_range": [1, 3],
  "seed": 42,
  "save_timeseries": false,
  "max_gap_seconds": null
}
```

두 범위는 끝값을 포함합니다. 구간은 원본 인접 행 쌍 중 중복 없이 선택합니다.
상한은 에피소드의 구간 수까지 제한되고, 하한을 충족할 수 없으면 오류가 납니다.
`max_gap_seconds`에 양수를 지정하면 그보다 큰 원본 간격을 오류로 처리합니다.
손가락은 항상 포함되며, CSV에 있는 좌우 Action/State 관절 위치에 공동 시간축을 적용합니다.
그 밖의 컬럼은 삽입 구간의 왼쪽 행 값을 복사합니다.

실제 초 단위 간격이 `h`인 구간에서 위치·속도·가속도를 경계조건으로 사용합니다.
보간 좌표는 0~1이며, 중간 위치는 `k/(n+1)`에서 계산합니다.
CSV에는 각 위치를 `h` 간격으로 배치해 에피소드가 `n×h` 늘어납니다.
기존 특징 추출은 증강 CSV의 위치와 Timestamp를 읽습니다.
비교용 속도·가속도·Jerk도 증강 시간축에서 직접 계산합니다.

`augmentation.time_warp.plot_comparison`은 선택한 관절의 원본/증강 위치와 세 미분 그래프를 반환합니다.
기존 미리보기에서 이 방식을 선택하면 Action/State 그래프와 구간별 진단을 저장합니다.
진단은 삽입된 표본의 양 끝 위치 범위 초과량과 원본 대비 양 끝 행의 미분 변화량을 기록합니다.
표본 사이의 연속 극값과 물리적 허용 여부는 별도로 판단해야 합니다.
보간식은 원본 시간축에서 경계조건을 만족하지만, 늘어난 구간의 미분은 주변 원본 구간과 달라질 수 있습니다.

복제별 난수는 기본 seed(기본값 42), 정규화한 원본 경로의 SHA-256 값, 1부터 시작하는 복제 번호로 SeedSequence를 만듭니다. Fold 번호와 처리 순서에는 의존하지 않습니다. 원본 경로가 프로젝트 밖이면 절대 경로가 식별자이므로 이동 시 결과가 달라집니다. 같은 원본의 앞선 복제본과 삽입 계획이 같으면 해당 복제본의 난수 스트림에서 재추첨하며, 가능한 계획이 부족하거나 10000회 재추첨에 실패하면 오류로 중단합니다. 앞선 복제본은 복제 수를 늘려도 바뀌지 않습니다.

Fold 결과의 augmented_train_features.csv에는 episode_identity, seed_entropy, insertion_plan, duration_increase_seconds, plan_retries가 기록됩니다. insertion_plan의 original_edge는 0부터 시작하는 원본 인접 행 구간이며 inserted_rows는 추가 행 수입니다. `warp_rows_range`는 1~3 안에서 설정합니다.

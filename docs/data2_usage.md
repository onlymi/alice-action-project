# data2 전용 실험 설정과 실행

기존 데이터 설정·특징·모델·분할을 유지하면서 새 데이터만 별도로 실행합니다. data2에서 실제 모델 학습이나 Test 평가는 아직 실행하지 않았습니다.

## 1. 독립된 설정과 저장 위치

| 항목 | 기존 데이터 | data2 |
|---|---|---|
| 설정 파일 | `experiment.local.json` | `experiment.data2.local.json` |
| 공유 템플릿 | `experiment.example.json` | `experiment.data2.example.json` |
| 원본 CSV | `data/raw/data1/{success,fail}` | `data/raw/data2/{success,fail}` |
| 분할 | `data/splits/` | `data/splits_data2/` |
| 결과 루트 | `outputs/baseline/` | `outputs/data2/` |
| 표본 수 | 48 | 43 |
| Development / Test | 40 / 8 | 35 / 8 |
| 5-fold Train / Valid | 32 / 8 | 28 / 7 |

새 파일은 기본 모델·특징을 선택하지 않은 상태입니다. 모델·특징을 선택하지 않으면 안내 후 종료합니다. 기존 선택 목록을 새 데이터에 자동 복사하거나 LDA로 대체하지 않습니다. 설정 파일은 자동 병합되지 않습니다.

`dataset`에는 원본·분할·출력 경로, 클래스 개수, Test 개수, Fold 수와 seed를 지정합니다. 기존 설정에 이 항목이 없으면 기존 data1 경로와 개수를 사용합니다. 새로운 데이터셋은 기존 분할·결과 루트에 쓰지 못하도록 검사합니다.

## 2. data2 설정 선택

프로젝트 루트에서 다음 환경변수를 설정하면 이후 명령은 data2 설정을 읽습니다.

```bash
export ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json
```

기존 데이터로 돌아가려면 다음을 실행합니다.

```bash
unset ALICE_EXPERIMENT_CONFIG
```

환경변수를 바꾸고 **새 Python 프로세스에서** 실행해야 합니다. 같은 프로세스에서 이미 import한 전역 설정은 환경변수 변경만으로 갱신되지 않습니다.

local이 없는 다른 환경에서는 아래 명령으로 준비할 수 있습니다.

```bash
cp -n experiment.data2.example.json experiment.data2.local.json
```

## 3. 별도 분할

2026-12-06에 data2 전용 분할을 생성했습니다. 원본 파일을 변경하지 않고 경로·라벨만 목록으로 저장했습니다.

- 전체: 성공 17, 실패 26.
- Test: 성공 4, 실패 4, 총 8개.
- Development: 성공 13, 실패 22, 총 35개.
- seed 42, 5-fold. 모든 Development 에피소드는 Valid에 한 번씩 포함됩니다.
- Fold 1~3 Valid: 성공 3·실패 4. Fold 4~5 Valid: 성공 2·실패 5.
- `episode_id`는 `data2/success/episode_000003.csv`처럼 데이터셋 이름을 포함합니다. 기존 데이터의 같은 번호와 구분합니다.

새 경로에서 처음 분할을 생성하는 명령은 다음과 같습니다.

```bash
ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json PYTHONPATH=src .venv/bin/python -m dataset_split
```

현재 `data/splits_data2/`는 이미 생성되어 있어 같은 경로에 재실행하면 보호 오류가 납니다. 다른 seed나 보관 개수로 실험하려면 `dataset.split_dir`를 새 경로로 바꾸세요. 기존 분할을 삭제하거나 덮어쓰지 않습니다.

## 4. 보정 전에는 선택 관절 통계 특징으로 실행 가능

새 설정의 `feature_config.statistics_joint_suffixes`는 어깨·팔꿈치·손목 7개 관절입니다. `statistics`는 이 목록의 **좌우 관절 모두**에서 mean/std/min/max를 계산합니다. state 한 종류이면 14관절 × 4통계 = 56개이며, both이면 state/action을 별도 열로 유지해 112개입니다. `hand="right"`는 개방 기반 특징에 적용되며 통계 특징을 오른손만으로 제한하지는 않습니다.

원본 단위는 아직 확인하지 않아 `position_unit="unconfirmed"`로 두었습니다. 통계 특징은 원시 기록 단위로 계산하며 FK나 개방 보정이 필요하지 않습니다. 통계 모드에서 물리적 의미까지 검증됐다는 뜻은 아닙니다.

사용자가 통계 기준 모델을 선택하려면 **data2 local**의 아래 두 항목을 수정합니다. 예시이며 자동 적용하지 않았습니다.

```json
"model": {
  "name": "extra_trees",
  "parameters": {"n_estimators": 100, "random_state": 42}
},
"feature_names": ["statistics"]
```

선택 후 단독 CV를 실행합니다.

```bash
ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json .venv/bin/python src/train_baseline.py cv
```

결과는 `outputs/data2/statistics/56_features/extra_trees/cv_실행시각/`에 저장됩니다. 모델과 실제 특징 수에 따라 하위 경로가 달라집니다.

## 5. batch에서 독립적인 특징·모델 선택

data2 local의 `batch.feature_groups`와 `batch.models`는 기존 local이나 단독 선택과 독립적입니다. 아래는 한 통계 그룹과 두 모델을 비교하는 예시입니다.

```json
"batch": {
  "feature_groups": {
    "arm_wrist_statistics_56": {
      "features": ["statistics"],
      "augmentation_enabled": false
    }
  },
  "models": {
    "extra_trees": {"name": "extra_trees", "parameters": {"random_state": 42}},
    "lda": {"name": "lda", "parameters": {}}
  }
}
```

```bash
ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json .venv/bin/python src/train_baseline.py batch-cv
```

단독 `model`·`feature_names`가 비어 있어도 batch의 그룹·모델이 완비되면 실행됩니다. 통계 특징의 시계열 증강은 기존처럼 지원하지 않습니다. 통계 관절 목록은 공통 `feature_config`에서 선택하며 batch 그룹마다 다르게 덮어쓰는 기능은 이번에 추가하지 않았습니다.

`nested_cv`도 data2 파일의 별도 후보 목록과 data2 분할·출력 경로를 사용합니다. 안쪽 분할 수가 각 바깥 Train의 클래스 표본 수보다 크지 않아야 합니다.

## 6. 기존 개방·FK 특징을 data2에 사용하는 준비

기존 특징 구현을 삭제하거나 이름을 바꾸지 않았습니다. 데이터셋별로 `feature_config`와 선택 목록만 분리했습니다.

- `column_mapping`은 공통 이름을 원본 CSV 이름에 연결합니다. 로더는 메모리에서 이름을 맞추며 원본을 다시 저장하지 않습니다.
- 예: `state.r_sh_p → observation.state.r_sh_p`, `state.r_hand_index → observation.state.right_index`.
- 알려진 팔·손목·네 손가락의 좌우 state/action 44개 이름 대응만 템플릿에 넣었습니다. 단위나 물리적 매핑을 확정했다는 의미는 아닙니다.
- `right_thumb`, `right_thumb_aux`를 기존 `hand_thumb_p/y`에 임의로 연결하지 않았습니다. 엄지 특징을 쓰려면 수집 코드·영상으로 대응을 확인한 뒤 매핑을 추가해야 합니다.
- data2의 손가락 검출 목록은 네 손가락이고 `closed_positions`, `open_positions`는 비워두었습니다. 기존 왼손 물병 보정이 상속되지 않도록 명시했습니다.
- 개방 기반 특징을 선택하면 새 열림·닫힘 보정이 필요하다고 오류로 안내합니다. 오른손 보정값을 확인해서 입력해야 합니다.
- FK는 단위와 시뮬레이션 모델·URDF 대응을 확인한 뒤 `position_unit="rad"`로 선택합니다. 확인 전에는 `finger_mapping_confirmed=false`, `validate_urdf_limits=false`를 유지합니다.
- 약 9.3Hz 기록에서 기존 샘플 수 기반 자동 단계 검출이 타당한지도 별도로 대조해야 합니다.

보정 후에는 기존 특징 이름을 data2의 `feature_names`, `batch` 또는 `nested_cv`에 선택하면 됩니다. 같은 수식을 공유해도 서로 다른 데이터의 정의·보정·입력 분포가 완전히 같다고 해석하지 않습니다.

## 7. 산점도·증강·저장 모델

- 같은 data2 설정으로 산점도를 실행하면 `outputs/data2/batch_cv/`에서 선택 그룹·모델의 최신 결과를 찾습니다. `--csv`로 입력 파일을 명시할 수도 있습니다.
- 증강은 매핑된 **원본 컬럼**에 적용합니다. action/state 동일 잡음, Train 전용, 원본·Valid·Test 유지 정책은 같습니다. 단위 확인과 custom 특징 보정 후 사용해야 합니다.
- data2 증강 미리보기는 data2의 Fold 1 Train을 사용하고 `outputs/data2/analysis/augmentation_preview/`에 저장합니다.
- CV·batch·nested 설정 스냅샷에는 데이터셋과 특징 매핑을 남깁니다. 저장 모델에도 특징 설정과 통계 입력 열을 보존합니다.
- 일반 `test`는 Development 전체로 학습한 뒤 Test를 평가합니다. `saved-test`는 저장된 모델과 매핑으로 재학습 없이 평가합니다. data2의 기본 Test 목록은 `data/splits_data2/test.csv`입니다.
- Test 평가 명령을 실행하기 전에 모델·특징을 확정하세요. 단순 CV 준비 과정에서 Test 점수를 확인하지 않습니다.

## 8. 이번 검증 범위

기존 데이터 분할의 파일 해시가 그대로임을 확인했습니다. data2 원본을 수정하지 않았고, 실제 data2 모델 학습은 수행하지 않았습니다. 데이터셋 경로·입력 매핑·분할 보호와 CV/batch/nested/saved-test 연결은 임시 합성 데이터로 검증합니다. 실제 data2에서는 통계 입력의 로딩·특징 추출을 확인합니다.

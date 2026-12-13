# 실험 설정부터 최종 평가까지

실험은 사용할 데이터셋과 설정 파일을 고른 뒤, 하나의 구성을 평가하거나 여러 후보를 비교하는 순서로 진행합니다. 이 문서의 JSON은 해당 항목을 수정하는 예시입니다. 현재 개인 설정이나 최적 파라미터를 뜻하지 않습니다.

## 1. 데이터셋과 설정 파일 선택

프로젝트 루트에서 기존 가상환경을 사용합니다. 원본은 데이터셋별로 보관하며, 설정·분할·결과도 서로 분리합니다.

| 항목 | data1 | data2 | 통합 |
|---|---|---|---|
| 실험 입력 | `data/raw/data1_sim/` | `data/raw/data2/` | `data/raw/combine/` |
| 개인 설정 | `experiment.data1.local.json` | `experiment.data2.local.json` | `experiment.local.json` |
| 공유 템플릿 | `experiment.data1.example.json` | `experiment.data2.example.json` | `experiment.example.json` |
| 분할 목록 | `data/splits_data1_sim/` | `data/splits_data2/` | `data/splits_combined/` |
| 결과 루트 | `outputs/data1/baseline/` | `outputs/data2/baseline/` | `outputs/combined_data/baseline/` |
| Development / Test | 40 / 8 | 35 / 8 | 75 / 16 |
| 5-fold Train / Valid | 32 / 8 | 28 / 7 | 60 / 15 |

개인 파일이 없는 환경에서만 템플릿을 복사합니다. 기존 파일은 덮어쓰지 않습니다.

```bash
cp -n experiment.example.json experiment.local.json
cp -n experiment.data1.example.json experiment.data1.local.json
cp -n experiment.data2.example.json experiment.data2.local.json
```

개인 JSON과 원본 데이터·영상·실험 결과는 Git 제외 대상이며, example과 분할 목록은 Git으로 관리합니다. JSON은 큰따옴표를 사용하고 주석과 마지막 쉼표를 허용하지 않습니다.

이후 명령에 적용할 설정 파일을 선택합니다.

```bash
export ALICE_EXPERIMENT_CONFIG=experiment.local.json
# data1 단독 설정을 사용할 때
export ALICE_EXPERIMENT_CONFIG=experiment.data1.local.json
# data2를 사용할 때
export ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json
```

파일은 자동 병합되지 않습니다. 환경변수에 지정한 파일 하나를 읽으며, 파일이 없으면 오류입니다. 설정을 편집하거나 환경변수를 바꾼 뒤 새 Python 프로세스를 실행하세요. `unset ALICE_EXPERIMENT_CONFIG`는 기본 통합 local 선택으로 돌아갑니다. [data2 준비 사항](data2_guide.md)을 확인한 뒤 새 데이터에 맞는 특징을 선택하세요.

data1 실험도 data2와 같은 CSV 열 이름을 사용하며, 변환본과 그 분할 목록을 읽습니다.

프로젝트 루트에서 `./run <프로필> <실행 방식>`으로도 실행할 수 있습니다.
`default`는 `experiment.local.json`을 읽고, `combined`, `data1`, `data2`는
각각 `experiment.<프로필>.local.json`을 읽습니다.

```bash
./run data2 cv
./run combined batch-cv
./run combined nested-cv
./run combined test
./run combined saved-test --model-file /path/to/model.joblib
```

`cv`는 Development 교차검증, `test`는 새 모델로 고정 Test 평가,
`saved-test`는 이미 저장한 모델로 Test 평가를 실행합니다. 기존 옵션은 뒤에 그대로 붙입니다.

## 2. 입력과 계산 기준 설정

설정 파일은 다음 역할로 나뉩니다. 모델·특징에는 기본 선택이 없으므로 사용할 모드의 목록이 비어 있으면 학습 전에 종료합니다.

| 항목 | 역할 |
|---|---|
| `dataset` | 원본·분할·출력 경로, 클래스 개수, Test 개수, Fold 수와 seed |
| `feature_config` | 입력 source·작업 손·컬럼 대응·단위·개방 보정·관찰 길이 |
| `model`, `feature_names` | 단독 CV와 일반 최종 학습의 모델·특징 순서 |
| `batch` | 일괄 비교의 특징 그룹과 모델 후보 |
| `nested_cv` | 중첩 CV의 독립 후보 목록과 안쪽 선택 조건 |
| `augmentation` | 공통 증강 방식·크기·복제 수·seed·저장 여부 |
| `scatter` | 저장된 결과에서 시각화할 그룹·모델 |
| `oof_reference_csv` | 새 OOF와 에피소드별로 비교할 기준 결과. 비우면 비교 생략 |

`feature_config`는 공통 계산 조건이며 세 모드의 후보 선택은 서로 독립적입니다. 단독 목록이 비어 있어도 batch 또는 nested 후보가 완비되면 해당 모드는 실행할 수 있습니다. `closed_positions` 같은 사전은 전체 교체되므로 필요한 관절값을 모두 적습니다.

`source="state"`는 기록 상태, `"action"`은 명령 궤적입니다. `"both"`는 운동 특징을 `state__특징명`, `action__특징명`이라는 별도 열로 추출합니다. 평균해서 합치지 않습니다. 일반 개방 특징은 state의 공통 시작·완료를 사용하고, 개방 시간·명시적 단계 시간·추종 오차 같은 공통 특징은 한 열만 사용합니다. 자동 단계 특징의 단계는 각 source에서 다시 추정하며 추종 오차는 state 단계를 씁니다.

both에서 한 입력만 사용하려면 `state__pre_opening_arm_speed`처럼 접두사를 붙입니다. 접두사 없는 운동 특징은 두 열로 확장됩니다. 보정값은 두 source에 공통 적용되므로 데이터별 스케일 확인이 필요합니다. 저주기 데이터의 `phase_segmentation_mode`·초 단위 설정과 에피소드별 개방 보정은 데이터별로 명시하며, 기본 fixed/first/legacy_samples는 기존 동작을 보존합니다. 특징별 경계·단위·필수 설정은 [특징 가이드](feature_guide.md)와 [계산 정의](../src/features/README.md)를 참고하세요.

## 3. 한 구성으로 CV 실행

다음 예시는 개방 전 팔·손가락 평균 각속력, 개방 중 추종 오차, 개방 후 손목·팔 평균 각속력을 RBF SVM에 입력합니다.

```json
"model": {
  "name": "rbf_svm",
  "parameters": {"C": 1.0, "gamma": "scale", "class_weight": null}
},
"feature_names": [
  "pre_opening_arm_speed",
  "pre_opening_mean_finger_speed",
  "tracking_error_mae",
  "post_opening_wrist_speed",
  "post_opening_arm_speed"
]
```

```bash
.venv/bin/python src/train_baseline.py cv
```

`parameters: {}`는 선택한 모델의 기본 파라미터를 사용합니다. 통계 특징은 `["statistics"]`로 선택하며, 선택된 관절의 좌우 mean/std/min/max를 사용합니다. 기본 13관절이면 source 하나에 104열, both에 208열이고 data2의 팔·손목 7관절 설정이면 56열·112열입니다.

코드의 계산 기본값보다 JSON 지정값이 우선하고, 명시한 CLI 선택이 그보다 우선합니다. 단, `--model rbf_svm`은 local의 모델 파라미터를 이어받지 않고 그 모델의 기본값을 사용합니다. local의 파라미터를 쓰려면 `--model` 없이 실행하세요. 모델 종류·3-NN/5-NN·ν-SVM linear/RBF·로지스틱 회귀의 L1/L2/Elastic Net은 [모델 사용법](../src/models/README.md)에 있습니다.

### 클래스별 가중치

지원하는 모델의 `parameters.class_weight`에 `null`, `"balanced"` 또는 가중치 객체를 넣습니다. 아래는 실패(0) 클래스의 오류에 성공(1)보다 2배 가중치를 적용하는 예시입니다.

```json
"class_weight": {"0": 2, "1": 1}
```

JSON 키는 모델 생성 시 정수로 변환되며 값은 양의 유한한 숫자여야 합니다. `requested_parameters`는 입력값, `resolved_parameters`는 변환과 기본값을 포함한 실제 적용값입니다. 모델마다 지원 여부가 다르므로 모델 사용법을 확인하세요.

## 4. 특징 그룹과 모델을 일괄 비교

단독 구성의 계산이 확인되면 `batch`에 특징 N그룹과 모델 M설정을 등록해 N×M개 CV를 비교합니다. 모든 후보는 같은 Development Fold를 사용하고 고정 Test를 사용하지 않습니다.

```json
"batch": {
  "feature_groups": {
    "A_pre_arm_post_wrist_arm_3": {
      "features": ["pre_opening_arm_speed", "post_opening_wrist_speed", "post_opening_arm_speed"],
      "augmentation_enabled": false
    },
    "B_pre_arm_post_wrist_arm_3_aug": {
      "features": ["pre_opening_arm_speed", "post_opening_wrist_speed", "post_opening_arm_speed"],
      "augmentation_enabled": true
    }
  },
  "models": {
    "rbf_C1": {"name": "rbf_svm", "parameters": {"C": 1.0, "gamma": "scale"}},
    "knn_3": {"name": "knn", "parameters": {"n_neighbors": 3}},
    "knn_5": {"name": "knn", "parameters": {"n_neighbors": 5}}
  }
}
```

같은 모델도 키를 다르게 등록하면 서로 다른 파라미터의 후보가 됩니다.

```bash
.venv/bin/python src/train_baseline.py batch-cv
.venv/bin/python src/train_baseline.py batch-cv \
  --feature-groups A_pre_arm_post_wrist_arm_3 --models rbf_C1 knn_3
```

그룹과 모델 키는 JSON에 등록한 이름과 일치해야 합니다.

2그룹 × 3모델이면 6개 CV, 5-fold에서는 총 30개 Fold입니다. 키에는 영문·숫자·밑줄·하이픈을 사용하고, 특징 배열의 순서는 실제 입력 순서입니다. 같은 특징을 중복 등록하지 않습니다. batch의 일부 모델 선택에는 `--models`를 사용합니다.

### 증강 효과를 분리해 비교

객체 형식의 그룹은 `features`와 `augmentation_enabled`를 모두 지정합니다. 그룹의 사용 여부가 공통 `augmentation.enabled`보다 우선하고, 잡음 방식·진폭·간격·복제 수·손가락 포함·seed·저장 여부는 공통 설정을 따릅니다. 기존 배열 형식의 그룹은 공통 사용 여부를 따릅니다.

| 조건 | 특징 | 증강 | 비교 |
|---|---|---|---|
| A | 기준 | 없음 | 기준 |
| B | A와 같은 순서 | 있음 | B−A: 증강 효과 |
| C | 기준 + 후보 | 없음 | C−A: 특징 효과 |
| D | C와 같은 순서 | 있음 | D−C: 확장 특징의 증강 효과 |

원본 Train 시계열만 변형하고 특징을 다시 계산해 Train에 합칩니다. scaler와 모델은 해당 Train에서만 학습하고 Valid/Test는 원본입니다. `smooth`는 부드러운 잡음, `jittering`은 프레임·관절별 독립 균등 잡음이며 `amplitude_rad`는 최대 절댓값입니다. 통계 특징의 시계열 증강은 지원하지 않습니다. 세부 정책·시계열 저장과 미리보기는 [증강 사용법](../src/augmentation/README.md)을 참고하세요.

## 5. 비교 결과와 오류 읽기

결과 루트 아래 `batch_cv/실행시각/`에서 전체 비교를 확인하고, 그 아래 `그룹/모델설정/`에서 개별 CV를 봅니다.

| 결과 파일 | 확인할 내용 |
|---|---|
| `comparison.md` | 지표 표, 특징 설명, 계산 기준, 모델 실제 파라미터, 증강과 전체 시간 |
| `summary.csv` | 조합별 상태·오류, Fold 평균/SD, OOF 지표, 증강 여부와 예측 변화 건수 |
| `matrix_지표.csv` | 특징 그룹 × 모델 설정의 Fold 평균 ± SD |
| `batch_config.json` | 당시 후보·계산 조건·데이터셋. `group_augmentation`은 실제 그룹별 정책 |
| `batch_runtime.json` | 시작·종료 시각, `elapsed_seconds`, 종료 상태 |
| 개별 `cv_metrics.csv`, `oof_metrics.csv` | Fold별 점수와 전체 OOF 점수 |
| 개별 `oof_predictions.csv` | 원본 Development의 특징값·정답·예측·Fold |
| 개별 `fold_번호/` | Train·Valid 특징, 모델, 활성화 시 증강 특징·원본 시계열 |

`accuracy`는 정답 비율, `balanced_accuracy`는 클래스별 Recall 평균, `macro_f1`은 클래스별 F1 평균, `failure_recall`은 실패(0) 중 찾은 비율입니다. 실패를 성공으로 놓친 수와 성공 오경보도 함께 확인합니다.

Markdown의 `0.7250 ± 0.1369`는 Fold 평균 ± **표본 표준편차(ddof=1)**입니다. 그 아래 `범위: 0.5000~0.8750`은 실제 Fold 최저~최고이며 평균±SD로 만든 범위나 미래 성능 보장 구간이 아닙니다. 범위 줄은 Markdown에만 있고 matrix CSV는 평균±SD를 유지합니다. 전체 OOF는 Development 예측을 합쳐 계산하므로 Fold 평균과 다를 수 있습니다.

전체 시간에는 검증·조합 실행·보고서 생성이 포함됩니다. 모두 완료하면 `success`와 종료 코드 0, 일부 조합 실패면 `partial_failure`와 코드 1입니다. 실패 조합의 로그를 남기고 나머지는 계속합니다. 중단은 `interrupted`, 그 밖의 예외는 결과 폴더가 있으면 `failed`로 기록합니다. 결과 폴더 생성 전 오류나 강제 종료는 시간 기록이 없을 수 있습니다.

각 조합 뒤 보고서를 갱신하며 미실행 셀은 `미실행`입니다. 자동 재개는 없으므로 필요한 그룹·모델만 새 실행으로 선택하세요. 관찰 시간 부족·개방 미검출·불가능한 ν 값은 원본과 설정을 확인하며, 오류를 피하려고 기준을 자동 완화하지 않습니다. 과거 결과는 local을 편집해도 바뀌지 않습니다.

## 6. 후보 선택 절차를 중첩 CV로 평가

여러 후보 중 최고 점수를 고르는 과정까지 평가하려면 `nested_cv`를 별도로 설정합니다. 단독·batch 후보를 자동 참조하지 않습니다. 한 그룹·한 모델만 넣어 단일 후보로도 실행할 수 있습니다.

```json
"nested_cv": {
  "inner_splits": 4,
  "selection_metric": "balanced_accuracy",
  "seed": 42,
  "feature_groups": {
    "pre_arm_1": {"features": ["pre_opening_arm_speed"], "augmentation_enabled": false},
    "pre_arm_post_wrist_2": {"features": ["pre_opening_arm_speed", "post_opening_wrist_speed"], "augmentation_enabled": false}
  },
  "models": {
    "rbf_C1": {"name": "rbf_svm", "parameters": {"C": 1.0, "gamma": "scale"}},
    "rbf_C3": {"name": "rbf_svm", "parameters": {"C": 3.0, "gamma": "scale"}}
  }
}
```

```bash
.venv/bin/python src/train_baseline.py nested-cv
```

바깥 Fold의 Train 안에서만 안쪽 CV를 수행합니다. 예를 들어 data1은 바깥 Train 32개·Valid 8개이고, data2는 28개·7개입니다.

1. 선택 데이터셋의 기존 바깥 Fold를 읽고 Train 내부에 계층화·셔플한 안쪽 분할을 만듭니다. 모든 후보가 같은 안쪽 분할을 공유합니다.
2. 안쪽 Train마다 scaler와 모델을 새로 학습합니다. 증강도 해당 Train에만 적용합니다.
3. 안쪽 평균 선택 지표가 가장 높은 조합을 고릅니다. 동점이면 JSON에서 먼저 나온 그룹·모델을 선택합니다.
4. 선택 조합을 바깥 Train 전체로 다시 학습해 바깥 Valid를 한 번 평가합니다. 바깥 Fold마다 다른 후보가 선택될 수 있으며 랜덤 선택이 아닙니다.
5. 바깥 예측을 모아 OOF를 계산한 뒤, Development 전체의 CV로 최종 조합을 다시 선택하고 Development 전체로 새 모델 하나를 학습합니다.

선택 지표는 `accuracy`, `balanced_accuracy`, `macro_f1`, `failure_recall`입니다. 안쪽 Fold 수는 각 바깥 Train의 클래스별 표본 수 이하여야 합니다. 안쪽 seed를 바꾸어도 기존 바깥 분할은 바뀌지 않습니다. 안쪽 후보 실패는 기록 후 제외하고, 성공 후보가 없는 바깥 Fold나 바깥 재학습·평가 실패는 실행을 중단합니다.

### 중첩 결과의 위치와 의미

결과 루트의 `nested_cv/실행시각/`를 읽습니다.

| 위치 | 내용 |
|---|---|
| `nested_config.json`, `runtime.json` | 후보·계산 조건·데이터셋, 전체 실행 시간과 상태 |
| `inner_candidates.csv` | 바깥 Fold별 모든 후보의 안쪽 평균과 실패 사유 |
| `outer_metrics.csv`, `comparison.md` | 선택 조합, 바깥 정답 수, 네 지표와 전체 OOF |
| `oof_predictions.csv`, `oof_metrics.csv` | 바깥 평가를 합친 예측과 지표 |
| `outer_번호/` | 바깥 Train·Valid, 안쪽 분할, 선택 구성과 바깥 Train 재학습 모델 |
| `outer_번호/candidate_번호/` | 해당 후보의 안쪽 학습·평가 자료 |
| `outer_번호/candidate_comparison.md` | 그 바깥 Train 안에서 모든 후보의 안쪽 지표 비교 |
| `final/selection_candidates.csv` | Development 전체에서 최종 구성을 고른 CV 점수 |
| `final/candidate_comparison.md` | 최종 선택용 후보별 네 지표, 평균±SD와 실제 Fold 범위 |
| `final/selected_config.json` | 최종 특징 순서·모델 실제 파라미터·증강·데이터셋 |
| `final/development_manifest.csv`, `final/model.joblib` | 최종 학습 원본 목록과 Development 전체로 새로 학습한 모델 |

**바깥 OOF는 선택 절차의 평가**, `final`의 CV 최고점은 최종 구성 선택용입니다. 둘을 같은 성능으로 보고하지 않습니다. 최종 모델은 가장 많이 선택된 후보나 Fold 모델의 결합이 아닙니다. 이전에 Development 전체를 보며 후보 특징을 정한 영향까지 중첩 CV가 제거하지는 않습니다. 이 모드는 고정 Test와 기준 OOF 비교 기능을 사용하지 않습니다.

## 7. 오분류를 에피소드별로 비교

일반·배치 CV에서 `oof_reference_csv`에 기준 `oof_predictions.csv`를 지정하면, 새 실행마다 `oof_episode_comparison.csv`와 요약 JSON을 저장합니다. 한 번만 다른 기준을 쓰려면 `--oof-reference 경로`를 지정합니다. 상대 경로는 프로젝트 루트 기준입니다.

에피소드 ID·실제 라벨·Fold가 같아야 비교합니다. 데이터셋이 다른 같은 번호를 합치지 않습니다. 새로 탐지한 실패, 새로 놓친 실패, 새 성공 오경보, 해소된 성공 오경보를 나눠 기록하므로 혼동행렬이 같아도 틀리는 대상이 달라졌는지 확인할 수 있습니다. 이 설정은 산점도의 입력 결과를 선택하지 않습니다. 점을 고르는 방법은 [시각화 가이드](visualization_guide.md), 시계열·영상 확인 순서는 [실패 진단](analysis/failure_diagnosis.md)에 있습니다.

## 8. 최종 학습과 저장 모델 평가

후보 선택을 마쳤다면 일반 `test` 명령은 선택한 단독 설정으로 Development 전체를 새로 학습한 뒤 고정 Test를 평가하고 모델을 저장합니다.

```bash
.venv/bin/python src/train_baseline.py test
```

Fold 모델을 고르거나 합치지 않습니다. 이 명령은 현재 증강이 켜져 있으면 차단됩니다. 반면 중첩 CV의 `final/model.joblib`은 최종 학습이 끝난 모델이므로 `saved-test`로 재학습 없이 평가할 수 있습니다.

```bash
.venv/bin/python src/train_baseline.py saved-test \
  --model-file outputs/data1/baseline/nested_cv/실행시각/final/model.joblib
```

자신이 생성한 신뢰하는 joblib을 사용합니다. 저장된 특징 순서·FeatureConfig·scaler·모델로 예측하며, 기본 Test는 선택 데이터셋의 `split_dir/test.csv`입니다. 다른 목록은 `--test-manifest`로 지정합니다. 클래스별 Test 개수는 해당 데이터셋 설정을 따르고, 학습 manifest가 있으면 평가 목록과 중복도 확인합니다.

결과 폴더의 `evaluation_config.json`을 열면 실행 모드(`protocol`), 평가 분할
(`evaluation_split`), 모델 출처(`model_source`), 실제 목록 파일(`manifest_path`)을 확인할 수 있습니다.

| 실행 | 결과 폴더 | 평가 분할 | 모델 출처 |
|---|---|---|---|
| `cv` | `cv_실행시각/` | `development_oof` | `fold_refit` · Fold마다 새로 학습 |
| `nested-cv` | `nested_cv/실행시각/` | `development_oof` · 바깥 Fold | `outer_fold_refit` · 안쪽에서 선택하고 바깥 Train으로 학습 |
| `test` | `test_실행시각/` | `fixed_test` | `development_refit` · 현재 설정으로 Development 전체 학습 |
| `saved-test` | 모델 옆 `saved_test_실행시각/` | `fixed_test` 또는 별도 목록 사용 시 `provided_test` | `saved_model` · 기존 `model.joblib` 사용 |

배치 CV는 각 후보 폴더에 일반 CV와 같은 평가 정보를 기록합니다.
모델 옆 `saved_test_실행시각/`에 `test_metrics.csv`, `test_predictions.csv`, `test_features.csv`, `evaluation_config.json`을 저장하며 원본 모델 SHA-256도 기록합니다. data2를 평가할 때는 data2 환경변수를 선택하고 data2에서 학습한 모델을 지정하세요.

이미 본 Test 결과를 기준으로 특징·파라미터를 고른 뒤 같은 Test 점수를 독립 최종 성능으로 보고하지 않습니다. 개선 비교는 Development에서 진행하고, 추가 독립 데이터가 없다면 기존 Test 결과와 후속 CV를 구분해 기록합니다. 결과 PDF는 `outputs/reports/날짜_시간/`에 보관합니다.

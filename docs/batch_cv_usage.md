# 특징 그룹 × 모델 일괄 CV 사용법

> 실험 설정은 이제 Git에서 제외되는 `experiment.local.json`에서 변경할 수 있습니다. [로컬 실험 설정 사용법](local_experiment_config.md)을 먼저 참고하세요. 아래 코드 config 설명은 로컬 파일에서 생략한 항목의 기본값에 해당합니다.

특징 묶음 N개와 모델 설정 M개를 선택하면 모든 N×M 조합을 평가합니다.
각 조합은 기존 분할을 사용하는 5-fold CV이며 고정 Test 데이터는 사용하지 않습니다.
기존 `cv`·`test` 모드는 그대로 사용할 수 있습니다.

## 1. 빠르게 실행하기

모든 명령은 프로젝트 루트에서 실행합니다. 기존 가상환경과 `data/splits/`의 분할 CSV,
분할 CSV에 기록된 원본 데이터가 준비되어 있어야 합니다.

```bash
.venv/bin/python src/train_baseline.py batch-cv
```

기본 선택 목록은 없습니다. 아래 예시처럼 특징 4그룹 × 모델 8설정을 등록하면 **32개 실험, 총 160개 Fold**입니다.
실험은 순서대로 실행됩니다.

## 2. 어떤 파일에서 무엇을 설정하나요?

| 설정 파일 | 역할 |
|---|---|
| `src/comparison/config.py`의 `FEATURE_GROUPS` | 일괄 실행에 사용할 특징 묶음 |
| `src/comparison/config.py`의 `MODEL_VARIANTS` | 일괄 실행에 사용할 모델과 파라미터 |
| `src/features/config.py`의 `FEATURE_CONFIG` | 공통 계산 조건: 손, action/state, 단위, 개방 기준, 관찰 길이 |
| `src/features/config.py`의 `FEATURE_NAMES` | 기존 단일 `cv`·`test`에서 사용할 특징 |
| `src/models/config.py`의 `MODEL_CONFIG` | 기존 단일 `cv`·`test`에서 사용할 모델 |

**일괄 실행은 `FEATURE_NAMES`와 `MODEL_CONFIG` 대신 `comparison/config.py`의 목록을 사용합니다.**
파일의 키와 CLI에서 선택하는 이름은 대소문자까지 일치해야 합니다.
키에는 영문·숫자·밑줄·하이픈만 사용합니다. 설명용 한글은 주석으로 적으세요.

## 3. 특징 그룹 N개 선택하기

`src/comparison/config.py`의 `FEATURE_GROUPS`를 편집합니다.
사용할 그룹만 남기거나 제외할 항목을 주석 처리하면 됩니다.

```python
FEATURE_GROUPS: dict[str, tuple[str, ...]] = {
    # A: 팔 속력
    "A_arm": ("post_opening_arm_speed",),
    # B: 손목 속력
    "B_wrist": ("post_opening_wrist_speed",),
    # C: 손목 + 팔 속력
    "C_wrist_arm": ("post_opening_wrist_speed", "post_opening_arm_speed"),
    # D: 개방 시간 + 손목 + 팔 속력
    "D_time_wrist_arm": (
        "opening_duration_s", "post_opening_wrist_speed", "post_opening_arm_speed",
    ),
}
```

단일 특징도 `("특징명",)`처럼 뒤에 쉼표를 붙여 튜플로 작성합니다.
그룹 안의 특징 순서가 모델 입력 순서입니다.
`opening_duration_s`는 에피소드 전체 시간이 아니라 **개방 완료 시각 − 개방 시작 시각**입니다.
손목·팔 속력은 각 부위 관절의 개방 완료 후 평균 절댓값 속력입니다.
현재 완료 후 관찰 길이는 `FEATURE_CONFIG.post_opening_window_seconds`의 2초입니다.

통계 특징 104개도 비교하려면 다음 항목을 추가합니다.

```python
"E_statistics": ("statistics",),
```

빈 그룹은 미선택 오류로 처리합니다. 통계 특징을 사용하려면 위처럼 `statistics`를 명시하세요.
통계 특징은 좌우 관절 26개 각각의 mean·std·min·max입니다.
전체 특징 목록과 계산 조건은 [features README](../src/features/README.md)를 참고하세요.
동일 부위·동일 고정 구간의 평균 속력과 누적 이동량은 중복이므로 함께 선택할 수 없습니다.

## 4. 모델 설정 M개 선택하기

같은 파일의 `MODEL_VARIANTS`를 편집합니다.

```python
MODEL_VARIANTS: dict[str, ModelConfig] = {
    "lda": ModelConfig(name="lda"),
    "linear_svm": ModelConfig(name="linear_svm"),
    "nu_svm_linear": ModelConfig(name="nu_svm", parameters={"kernel": "linear"}),
    "nu_svm_rbf": ModelConfig(name="nu_svm", parameters={"kernel": "rbf"}),
    "rbf_svm": ModelConfig(name="rbf_svm"),
    "decision_tree": ModelConfig(name="decision_tree"),
    "knn_3": ModelConfig(name="knn", parameters={"n_neighbors": 3}),
    "knn_5": ModelConfig(name="knn", parameters={"n_neighbors": 5}),
}
```

| 설정 키 | 실제 모델 |
|---|---|
| `linear_svm` | LinearSVC |
| `nu_svm_linear` | linear 커널 NuSVC |
| `nu_svm_rbf` | RBF 커널 NuSVC |
| `rbf_svm` | RBF 커널 C-SVC |

`nu_svm_linear`과 `nu_svm_rbf`는 별개 모델 종류를 등록한 것이 아니라,
기존 `nu_svm`의 커널을 달리한 두 실험 설정입니다.
왼쪽 키가 비교 표의 열 이름이며, `name`은 실제 모델 생성에 쓰입니다.
키가 다르면 같은 모델의 여러 파라미터도 비교할 수 있습니다.

```python
"knn_3": ModelConfig(name="knn", parameters={"n_neighbors": 3}),
"knn_5": ModelConfig(name="knn", parameters={"n_neighbors": 5}),
"nu_linear_03": ModelConfig(
    name="nu_svm", parameters={"kernel": "linear", "nu": 0.3},
),
```

`knn_3`과 `knn_5`는 비교 표의 별도 열로 표시되며 각각 이웃 3개·5개를 사용합니다.
단독 실행의 모델 이름은 기존대로 `knn`입니다.

`parameters`를 생략하거나 `{}`로 지정하면 해당 모델의 기본 파라미터를 사용합니다.
지원 모델과 파라미터 설명은 [models README](../src/models/README.md)를 참고하세요.

## 5. 파일을 수정하지 않고 일부만 실행하기

그룹 2개 × 모델 3개 = **6개 실험, 30개 Fold**:

```bash
.venv/bin/python src/train_baseline.py batch-cv \
  --feature-groups A_arm C_wrist_arm \
  --models lda nu_svm_linear nu_svm_rbf
```

그룹 하나와 등록된 모든 모델:

```bash
.venv/bin/python src/train_baseline.py batch-cv --feature-groups C_wrist_arm
```

등록된 모든 그룹과 3-NN·5-NN 두 개:

```bash
.venv/bin/python src/train_baseline.py batch-cv --models knn_3 knn_5
```

옵션을 생략한 쪽은 로컬 설정 파일에 등록한 전체 목록을 사용합니다. 목록 자체가 없거나 비어 있으면 해당 설정 키를 안내하고 종료합니다.
`--models`에는 `MODEL_VARIANTS`의 키를 넣습니다. 예를 들어 `nu_svm`이 아닌
`nu_svm_linear` 또는 `nu_svm_rbf`를 지정합니다.
`batch-cv`에서는 단일 실행용 `--model`을 사용할 수 없습니다.

## 6. 결과 확인하기

실행할 때마다 새 시각 폴더를 생성합니다.

```text
outputs/baseline/batch_cv/실행시각/
├── comparison.md
├── summary.csv
├── matrix_accuracy.csv
├── matrix_balanced_accuracy.csv
├── matrix_macro_f1.csv
├── matrix_failure_recall.csv
├── batch_config.json
└── C_wrist_arm/
    └── nu_svm_linear/
        ├── experiment_log.md
        ├── model_config.json
        ├── cv_metrics.csv
        ├── oof_metrics.csv
        ├── oof_predictions.csv
        └── fold_1/ … fold_5/
            ├── train_features.csv
            └── valid_features.csv
```

먼저 **`comparison.md`**를 열면 특징 그룹이 행, 모델 설정이 열인 표를 볼 수 있습니다.
표의 숫자는 각 지표의 **5개 Fold 평균 ± 표본 표준편차**이며 범위는 0~1입니다.
예를 들어 `0.7250 ± 0.1369`에서 평균 정확도는 72.5%입니다.

| 지표 | 의미 |
|---|---|
| `accuracy` | 전체 정답 비율 |
| `balanced_accuracy` | 실패·성공 각각의 재현율 평균 |
| `macro_f1` | 실패·성공 각각의 F1 평균 |
| `failure_recall` | 실제 실패 중 실패로 예측한 비율. 실패 라벨은 0 |

`summary.csv`에는 다음 항목이 들어갑니다.

- `feature_group`, `model_variant`, `model`: 조합과 실제 모델 이름
- `status`, `error`: 성공·실패 상태와 오류 원인
- `지표_mean`, `지표_std`: Fold별 지표의 평균·표준편차
- `oof_지표`: Development 전체의 검증 예측을 합쳐 계산한 지표

OOF는 각 에피소드를 학습에 사용하지 않은 Fold에서 얻은 예측입니다.
전체 OOF 지표와 Fold별 지표의 평균은 계산 방법이 달라 값이 다를 수 있습니다.
각 조합의 Fold마다 정규화기와 모델을 새로 만들고 Train에서만 학습합니다.

## 7. 실패하거나 중단된 경우

- 선택 키 누락·중복, 잘못된 공통 특징 설정 등 사전 검사 오류는 학습 전에 종료됩니다.
- 개별 조합 실행 중 오류는 로그와 `summary.csv`에 기록하고 다음 조합을 계속 실행합니다.
- 하나라도 실패하면 최종 종료 코드는 1, 모두 성공하면 0입니다.
- 비교 표는 각 조합이 끝날 때 갱신됩니다. 아직 끝나지 않은 조합은 `미실행`으로 표시됩니다.
- 자동 재개 기능은 없습니다. 실패한 조합만 CLI로 선택하여 다시 실행하면 새 결과 폴더가 생깁니다.

개방 미완료·관찰 구간 부족은 해당 에피소드 이름이 포함된 오류를 확인하고,
공통 `FEATURE_CONFIG`와 원본 데이터를 점검합니다.
ν-SVM의 `nu`가 Train의 클래스 비율에 비해 너무 크면 학습이 실패할 수 있습니다.
설정을 자동으로 보정하지 않으므로 `parameters`를 확인하세요.

## 8. 비교 후 최종 Test 평가하기

일괄 CV로 특징 묶음과 모델·파라미터를 정한 뒤, 최종 설정을 단일 실행 설정에 옮깁니다.
`batch-cv` 결과가 단일 실행 설정에 자동 반영되지는 않습니다.

예를 들어 C 그룹 + linear ν-SVM을 선택했다면:

1. `src/features/config.py`의 `FEATURE_NAMES`를 다음처럼 지정합니다.

   ```python
   FEATURE_NAMES: tuple[str, ...] = (
       "post_opening_wrist_speed",
       "post_opening_arm_speed",
   )
   ```

2. `src/models/config.py`의 `MODEL_CONFIG`에 선택한 모델과 파라미터를 옮깁니다.

   ```python
   MODEL_CONFIG = ModelConfig(
       name="nu_svm",
       parameters={"kernel": "linear"},
   )
   ```

3. 비교 당시의 공통 `FEATURE_CONFIG`를 유지하고 최종 평가를 실행합니다.

   ```bash
   .venv/bin/python src/train_baseline.py test
   ```

이때 `--model nu_svm`을 붙이면 설정 파일의 파라미터 대신 기본 RBF 커널로 실행하므로,
선택한 linear 커널 설정을 사용하려면 위처럼 옵션 없이 실행합니다.
CV는 모델 선택에 사용하고, 고정 Test 결과를 보면서 특징·파라미터를 반복 조정하지 않습니다.

## 9. 비교 보고서의 설정·설명

`comparison.md`에는 점수 표 아래에 다음 내용을 함께 기록합니다.

- 그룹별 입력 특징과 순서, 선택한 각 특징의 의미·실제 관찰 구간·단위
- 개방 시작·완료 비율, 유지 시간, 개방 전후 관찰 길이
- 사용 손, 입력 종류, 관절 목록, 시간 배율, 닫힘·열림 기준값 등 전체 공통 설정
- 각 모델의 명시 파라미터와 기본값을 포함한 실제 전체 파라미터, 구현 및 라이브러리 버전

공통 특징 설정은 `src/features/config.py`에서만 관리합니다.
`FeatureConfig`의 기본값을 사용하고, 같은 파일 아래 `FEATURE_CONFIG`에는 데이터 고유의
source·관절·보정값 등 필요한 예외만 지정합니다. `train_baseline.py`에서는 값을 재지정하지 않습니다.
현재 개방 전 1초·완료 후 2초 설정은 실제 실행에도 적용됩니다.
완료 후 2초가 원본 에피소드에 남아 있지 않으면 기존 정책대로 오류를 기록합니다.

보고서 설정은 해당 실행의 `batch_config.json`과 같은 스냅샷입니다.
이 변경은 새 실행부터 적용되며 기존 결과 파일은 자동으로 다시 작성하지 않습니다.

## 10. 점수 셀의 최소~최대 표시

`comparison.md`의 성공한 조합은 한 셀에 두 줄로 표시합니다.

```text
0.7250 ± 0.1369
범위: 0.5000~0.8750
```

첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 해당 지표의 Fold별 실제 최솟값~최댓값입니다.
미래 성능을 보장하는 범위는 아닙니다. Markdown에서는 `<br>`로 셀 내부 줄바꿈을 표시합니다.
범위는 `comparison.md`에만 추가되며 `summary.csv`와 `matrix_지표명.csv` 형식은 유지합니다.
새 실행부터 적용됩니다.

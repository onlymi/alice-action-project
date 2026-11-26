# 커밋 없이 실험 설정 바꾸기

이제 프로젝트 루트의 **`experiment.local.json`만 수정**하면 됩니다.
이 파일은 `.gitignore`에 등록되어 있으므로 특징·모델을 바꿀 때마다 코드 변경이나 커밋이 생기지 않습니다.
현재 선택된 설정을 이 파일로 옮겨 두었습니다. 단독 모델은 K-means 3개 군집입니다.

## 1. 설정 파일 준비

현재 작업 환경에는 이미 파일이 있습니다. 새로 체크아웃한 환경에서는 공유 템플릿을 복사합니다.
기존 로컬 파일이 있다면 덮어쓰지 마세요.

```bash
cp -n experiment.example.json experiment.local.json
```

템플릿의 `model.name`은 비어 있습니다. 단독 실행 전에 사용할 모델을 명시적으로 선택하세요.

JSON은 큰따옴표를 사용하며 주석이나 마지막 항목 뒤의 쉼표를 허용하지 않습니다.
`experiment.example.json`은 Git으로 공유되는 템플릿, `experiment.local.json`은 개인 실행 설정입니다.

## 2. 단독 모델·특징 설정

아래는 파일 전체를 대체할 수 있는 최소 예시입니다.
명시하지 않은 특징 계산 조건은 기존 클래스 기본값을 유지합니다. 모델·특징·batch 목록·scatter 선택에는 기본값이 없습니다.

```json
{
  "model": {
    "name": "kmeans",
    "parameters": {"n_clusters": 3}
  },
  "feature_names": [
    "post_opening_wrist_speed",
    "post_opening_arm_speed"
  ],
  "feature_config": {
    "opening_start_ratio": 0.1,
    "opening_complete_ratio": 0.9,
    "opening_hold_seconds": 0.1,
    "pre_opening_window_seconds": 2.0,
    "post_opening_window_seconds": 1.0
  }
}
```

```bash
.venv/bin/python src/train_baseline.py cv
```

2-means로 바꾸려면 `n_clusters`만 2로 수정합니다.
`feature_names` 생략 또는 `[]`는 미선택으로 오류입니다. 통계 특징 104개는 `feature_names: ["statistics"]`로 명시하세요.
`feature_config`의 손·source·보정값·관찰 길이는 cv/test/batch-cv에 공통 적용됩니다.
지원 항목은 `FeatureConfig` 필드와 동일하며 전체 템플릿에서 확인할 수 있습니다.
기존 수동 보정값은 source·손·관절 대응을 확인한 뒤 변경하세요.

## 3. 비교할 그룹·모델 설정

로컬 파일의 `batch` 항목을 편집합니다.

```json
{
  "batch": {
    "feature_groups": {
      "arm": ["post_opening_arm_speed"],
      "wrist_arm": ["post_opening_wrist_speed", "post_opening_arm_speed"]
    },
    "models": {
      "kmeans_2": {"name": "kmeans", "parameters": {"n_clusters": 2}},
      "kmeans_3": {"name": "kmeans", "parameters": {"n_clusters": 3}},
      "knn_3": {"name": "knn", "parameters": {"n_neighbors": 3}},
      "knn_5": {"name": "knn", "parameters": {"n_neighbors": 5}}
    }
  }
}
```

이 예시는 2그룹 × 4설정 = 8개 CV 실험입니다.
위 단독 설정과 함께 쓰려면 같은 최상위 객체 안에 `model`, `feature_names`,
`feature_config`, `batch`를 함께 넣습니다. 기본 템플릿에 모두 들어 있습니다.

```bash
.venv/bin/python src/train_baseline.py batch-cv
# 등록된 목록 중 일부만 실행
.venv/bin/python src/train_baseline.py batch-cv --feature-groups wrist_arm --models kmeans_2 kmeans_3
```

`batch.feature_groups`와 `batch.models`는 모두 직접 지정해야 합니다. 코드에는 기본 목록이 없습니다.
두 항목을 지정하면 해당 목록 **전체를 대체**합니다.
기존 기본 목록에 추가로 합치는 방식이 아니므로 사용할 항목을 모두 적으세요.

## 4. 적용 우선순위와 결과 기록

1. 코드 config의 기본값
2. `experiment.local.json`의 설정
3. CLI 옵션 (`--model` 또는 비교 목록 선택 옵션)

단독 모델에는 기본값이 없습니다. `model` 생략·null·빈 객체 또는 빈 `model.name`이면
`cv`·`test`는 “모델을 선택하세요” 안내 후 종료합니다. `--model`로 선택할 수도 있습니다.
특징도 기본 선택이 없습니다. `feature_names`를 생략하거나 비우면 `cv`·`test`는 안내 후 종료합니다.
`batch-cv`는 비교 그룹의 특징을 사용하며, 빈 그룹은 오류입니다.
그 외 계산 조건을 생략하면 해당 기본값을 유지합니다.
`feature_config`는 필드별로 덮어쓰지만, `closed_positions` 같은 딕셔너리 필드는
필드 전체를 교체하므로 필요한 관절 값을 모두 적어야 합니다.
단독 `model`을 지정하면 `parameters` 생략 시 그 모델의 기본 파라미터를 사용합니다.

### 클래스별 가중치 지정

SVM과 Decision Tree의 `parameters.class_weight`에는 `null`, `"balanced"`, 클래스별 가중치 객체를 사용할 수 있습니다.
실패 라벨은 `0`, 성공 라벨은 `1`입니다. 아래 설정은 실패 클래스의 오류에 성공 클래스보다 2배 가중치를 적용합니다.

```json
"model": {
  "name": "rbf_svm",
  "parameters": {
    "C": 1.0,
    "gamma": "scale",
    "class_weight": {"0": 2, "1": 1}
  }
}
```

단독 CV는 `model.parameters`, batch 비교는 각 `batch.models.<설정 키>.parameters`에 지정합니다.
JSON의 클래스 키는 모델 생성 시 정수로 변환되며, 가중치는 0보다 큰 유한한 숫자여야 합니다.
`requested_parameters`에는 입력 설정을, `resolved_parameters`에는 변환 후 실제 적용값을 기록합니다.
JSON 파일로 저장하면 정수 키도 다시 문자열로 표시되지만, 재사용 시 동일하게 변환됩니다.

단독 실행에 `--model kmeans`를 붙이면 로컬 파라미터 대신 모델 기본값을 사용합니다.
로컬의 `n_clusters=3`을 적용하려면 `cv` 명령에 `--model`을 붙이지 마세요.
설정은 프로그램 시작 시 읽으므로 편집 후 다시 실행하면 됩니다.
JSON 문법·알 수 없는 키·타입 오류는 오류로 표시하며 조용히 기본값으로 진행하지 않습니다.

실제 적용된 설정은 기존처럼 실행별 로그와 JSON에 저장됩니다.
비교 실행에서는 `batch_config.json`과 `comparison.md`로 설정을 확인할 수 있습니다.
로컬 파일이 Git에서 제외되어도 각 실험 결과에 적용값이 남습니다.

## 5. 여러 개인 설정 파일 유지하기

다른 로컬 파일을 선택하려면 환경변수로 경로를 지정합니다. 별도 .env 로더는 필요 없습니다.

```bash
cp -n experiment.local.json experiment.kmeans.local.json
ALICE_EXPERIMENT_CONFIG=experiment.kmeans.local.json .venv/bin/python src/train_baseline.py cv
```

`experiment.*.local.json`도 Git에서 제외됩니다.
환경변수로 파일을 지정했는데 파일이 없으면 오류로 종료합니다.
기본 `experiment.local.json` 자체가 없고 환경변수도 없으면 모델·특징·batch 목록·scatter 선택은 모두 비어 있습니다.
각 모드는 필요한 선택값이 비어 있으면 해당 설정 키를 안내하고 종료합니다.
단독 `cv`·`test`는 모델을 선택해야 하며, `batch-cv`는 독립된 비교 모델 목록을 사용합니다.

설정 구조·계산 로직을 변경할 때만 소스 코드를 수정하고 커밋하면 됩니다.


## 6. 산점도 결과 선택

`scatter` 항목은 학습용 단독·배치 선택과 독립적이며 기본값이 없습니다.
현재 로컬 파일과 템플릿에는 비어 있는 group·model 항목을 추가해 두었습니다.

```json
"scatter": {
  "group": "C_wrist_arm",
  "model": "knn_3"
}
```

```bash
.venv/bin/python -m visualization.scatter
# 한 항목만 CLI로 바꿀 수도 있습니다.
.venv/bin/python -m visualization.scatter --model knn_5
```

선택한 키로 이미 저장된 OOF 결과를 찾습니다. `scatter.model`은 `batch.models`에서 쓴
설정 키(결과 폴더명)이며, 모델 파라미터를 변경하거나 학습하는 기능은 아닙니다.
특징이 2개 이상인 그룹을 선택하세요. 모든 특징 쌍을 비교하며, 특징 하나뿐인 그룹은 오류가 납니다.
`--csv`로 입력을 직접 지정하면 config의 그룹·모델 선택이 필요 없습니다.
기존 `src/plot_feature_scatter.py` 명령도 같은 설정을 사용합니다.


## 7. 기본 선택 없음과 타입 검사

모델·특징·batch 그룹/모델 목록·scatter 그룹/모델은 모두 기본 선택이 없습니다.
공유 템플릿도 선택 항목은 빈 상태이며 현재 로컬 파일에서 선택한 값은 자동으로 지우지 않습니다.
예를 들어 `batch.models`가 없으면 “batch.models가 비어 있습니다” 오류 후 종료합니다.
각 모드는 자신에게 필요한 선택만 검사합니다. 단독 선택이 없어도 batch 목록이 있으면 비교할 수 있습니다.
특징의 계산 조건과 모델 라이브러리의 기본 하이퍼파라미터는 선택 목록과 별개입니다.

`pyproject.toml`의 Pyright 설정은 `src`와 `.venv`를 사용합니다.
타입 경고는 숨기지 않고 미설정 검사·타입 확정·배열 변환으로 해결했습니다.


## 8. 개방 전 손목·팔 속력 따로 선택하기

```json
"feature_names": ["pre_opening_wrist_speed", "pre_opening_arm_speed"]
```

`feature_config.pre_opening_window_seconds`가 2이면 개방 시작 직전 2초의 손목·팔 평균 속력을
각각 계산해 입력 두 개로 사용합니다. 두 특징은 `post_velocity_group`과 관계없이 이름의 부위를 사용합니다.
팔만 평가하려면 `feature_names`에 `pre_opening_arm_speed` 하나만 넣으세요.
`batch.feature_groups`에도 같은 특징 이름을 사용할 수 있습니다.
기존 `pre_opening_joint_speed`는 호환을 위해 유지하며, 이 특징만 일반 관절 부위 설정을 따릅니다.

### batch-cv 전체 실행 시간

새 batch 실행은 결과 폴더의 `batch_runtime.json`에 시작·종료 시각(시간대 포함),
전체 소요 시간(`elapsed_seconds`), 상태를 저장합니다. `comparison.md`에도 같은 내용을 표시합니다.
시간에는 설정 검증, 모든 CV 조합 실행과 비교 보고서 생성이 포함됩니다.
일부 조합 실패는 `partial_failure`, 정상 완료는 `success`, 사용자 중단은 `interrupted`로 기록합니다.
실행 도중 예외가 발생하면 `failed`로 남습니다. 결과 폴더 생성 전의 설정 오류나 프로세스 강제 종료는 기록되지 않습니다.

### batch 그룹별 증강 사용 여부

같은 batch에서 증강 없음·있음을 비교하려면 그룹을 객체로 지정합니다.

```json
"feature_groups": {
  "A_baseline_no_aug": {
    "features": ["pre_opening_arm_speed", "pre_opening_mean_finger_speed", "tracking_error_mae", "post_opening_wrist_speed", "post_opening_arm_speed"],
    "augmentation_enabled": false
  },
  "B_baseline_aug": {
    "features": ["pre_opening_arm_speed", "pre_opening_mean_finger_speed", "tracking_error_mae", "post_opening_wrist_speed", "post_opening_arm_speed"],
    "augmentation_enabled": true
  }
}
```

이 값은 `batch.feature_groups` 안에 넣습니다. 객체 형식은 `features`와 `augmentation_enabled`를 모두 지정해야 합니다.
그룹의 `augmentation_enabled`가 공통 `augmentation.enabled`보다 우선하며, 잡음 크기·개수·seed 등은 공통 설정을 사용합니다.
따라서 공통 `enabled=false`여도 그룹에 `true`를 지정하면 그 그룹에서는 증강합니다.
기존 배열 형식(`"group": ["특징명"]`)은 그대로 사용할 수 있으며 공통 증강 사용 여부를 따릅니다.
단독 CV의 증강 여부는 기존처럼 공통 설정을 따릅니다.

후보 묶음의 특징을 A/B와 동일한 방식으로 추가한 C/D 그룹을 만들면 4조건 비교가 됩니다.
`batch_config.json`의 `feature_groups`는 기존처럼 특징 목록으로 저장하고, `group_augmentation`에 그룹별 실제 증강 설정을 별도로 기록합니다.
`comparison.md`와 각 조합의 `augmentation_config.json`, `summary.csv`에도 사용 여부가 남습니다.

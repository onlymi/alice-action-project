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
명시하지 않은 공통 설정은 기존 코드 기본값을 유지합니다.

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

`batch.feature_groups` 또는 `batch.models`를 지정하면 해당 목록 **전체를 대체**합니다.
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
기본 `experiment.local.json` 자체가 없고 환경변수도 없으면 특징 계산 조건·비교 목록은 코드 기본값을 사용합니다.
단독 `cv`·`test`는 모델을 선택해야 하며, `batch-cv`는 독립된 비교 모델 목록을 사용합니다.

설정 구조·계산 로직을 변경할 때만 소스 코드를 수정하고 커밋하면 됩니다.

# 로컬 실험 설정

실험 선택은 프로젝트 루트의 `experiment.local.json`에서 변경합니다. Git 제외 파일이므로 개인 설정 변경을 커밋할 필요가 없습니다.
공유 형식은 `experiment.example.json`, 계산식과 기본값의 구현은 `src`에서 관리합니다. 문서 예시는 현재 로컬 설정을 뜻하지 않습니다.

## 준비와 설정 항목

```bash
cp -n experiment.example.json experiment.local.json
```

기존 파일은 덮어쓰지 않습니다. JSON은 큰따옴표를 사용하며 주석·마지막 쉼표를 허용하지 않습니다.

| 항목 | 역할 | 상세 안내 |
|---|---|---|
| `model` | 단독 모델 이름·파라미터 | [모델 패키지](../src/models/README.md) |
| `feature_names` | 단독 입력 특징과 순서 | [특징 가이드](feature_guide.md) |
| `feature_config` | 손·source·단위·개방 보정·시간 구간 | [특징 가이드](feature_guide.md) |
| `batch` | 비교 그룹·모델, 그룹별 증강 사용 여부 | [batch 사용법](batch_cv_usage.md) |
| `augmentation` | 공통 증강 정책·단독 증강 사용 여부 | [증강 사용법](../src/augmentation/README.md) |
| `scatter` | 저장된 결과의 그룹·모델 선택 | [산점도 사용법](feature_scatter_usage.md) |

## 단독 CV 설정과 실행

다음은 템플릿의 해당 항목을 수정하는 예시입니다. 보정값 등 다른 `feature_config` 값은 확인한 값을 유지합니다.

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

모델·특징에는 기본 선택이 없습니다. 비어 있으면 학습 전에 오류로 종료합니다.
통계 특징은 `["statistics"]`로 명시합니다. 한 입력 종류를 선택하면 104개, 두 종류를 선택하면 208개입니다.
`parameters: {}`는 선택 모델의 기본 파라미터를 사용합니다. KNN 이웃 수와 K-means 군집 수도 여기서 설정합니다.

### state와 action 함께 사용

`feature_config.source`를 `"both"`로 설정하면, 선택한 관절 특징을 같은 에피소드에서
`state__특징명`과 `action__특징명`으로 추출해 한 모델에 넣습니다. JSON의 특징 목록에는 기존 이름을 한 번만 적습니다.
두 입력의 관찰 구간은 `state`의 개방 시작·완료 시각을 공유합니다.
공통 개방 시간, 작업 단계 시간, 두 입력의 차이를 이미 계산하는 추종 오차는 각각 한 열만 사용합니다.
손가락 정규화에는 설정된 관절별 닫힘·열림 기준값을 두 입력에 공통 적용합니다.

`source: "both"`에서 특정 입력만 쓸 특징은 `state__` 또는 `action__`을 붙입니다.
예를 들어 `"feature_names": ["action__pre_opening_arm_speed", "state__post_opening_wrist_speed", "tracking_error_mae"]`
는 각 입력에서 지정한 특징 하나씩과 공통 추종 오차 한 열을 사용합니다.
접두사 없는 관절 특징을 같은 목록에 넣으면 두 입력의 값이 각각 별도 열로 추가됩니다.
공통 특징은 접두사 없이 선택합니다.
단일 입력 모드에서도 현재 입력과 같은 접두사를 쓸 수 있습니다. 예를 들어 `source: "state"`는 `state__pre_opening_arm_speed`를 읽습니다.

### 기준 OOF와 에피소드별 비교

`oof_reference_csv`에 기준 실행의 `oof_predictions.csv` 경로를 넣으면, 단독 CV와 배치 CV의 각 성공 조합에
`oof_episode_comparison.csv`와 `oof_episode_comparison_summary.json`이 저장됩니다.
배치의 `comparison.md`와 `summary.csv`에도 변경 건수가 기록됩니다.
상대 경로의 기준은 프로젝트 루트입니다. 한 번만 다른 기준을 쓰려면 `--oof-reference 경로`를 지정합니다.
설정이 비어 있으면 비교 없이 CV를 실행합니다.

비교하려면 에피소드 ID, 실제 라벨, Fold가 일치해야 합니다. 결과는 새로 탐지한 실패,
새로 놓친 실패, 새 성공 오경보, 해소된 성공 오경보를 따로 집계합니다.

## 적용 우선순위와 독립 선택

1. 모델·특징 계산 조건의 코드 기본값
2. 로컬 JSON의 지정값
3. CLI에서 명시한 선택

`--model rbf_svm`은 로컬 파라미터를 이어받지 않고 지정 모델의 기본값으로 실행합니다.
로컬 파라미터를 사용하려면 `--model`을 붙이지 마세요.
단독 선택이 비어 있어도 batch 그룹·모델이 있으면 비교 실행이 가능합니다.
`feature_config`는 필드별로 덮어쓰지만, `closed_positions` 같은 사전은 전체 교체하므로 필요한 모든 관절값을 적어야 합니다.
설정은 실행 시작 시 읽습니다. 편집 후 새 프로세스로 실행하세요.
타입·알 수 없는 키·JSON 문법 오류는 안내 후 종료합니다.

### 클래스별 가중치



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


## 여러 개인 설정 파일

```bash
cp -n experiment.local.json experiment.rbf.local.json
ALICE_EXPERIMENT_CONFIG=experiment.rbf.local.json .venv/bin/python src/train_baseline.py cv
```

`experiment.*.local.json`도 Git에서 제외됩니다. 환경변수로 지정한 파일이 없으면 오류입니다.
설정 파일이 없으면 모델·특징 등의 선택은 비어 있고 각 모드에 필요한 항목을 안내하고 종료합니다.

## 결과에 남는 설정

실행마다 모델 JSON·설정 로그가 남습니다. batch는 `batch_config.json`과 `comparison.md`에도 설정을 보존합니다.
로컬 JSON을 나중에 바꿔도 과거 결과의 설정은 바뀌지 않습니다.
결과와 시간 기록은 [batch 사용법](batch_cv_usage.md#결과의-읽는-법)에 정리했습니다.

## 최종 학습과 Test

```bash
.venv/bin/python src/train_baseline.py test
```

Development 전체로 새 모델을 학습하고 고정 Test를 평가해 `model.joblib`을 저장하는 명령입니다.
Fold 모델을 고르거나 합치는 방식은 아닙니다. 현재 고정 Test는 이미 평가했으므로 추가 개선은 Development CV에서 비교합니다.
같은 Test를 보며 수정한 모델의 점수는 독립 최종 성능으로 보고하지 않으며, 새 독립 데이터로 확인하는 것이 좋습니다.
증강이 활성화되어 있으면 현재 구현은 Test 실행을 차단합니다.

증강 방식은 `augmentation.method`에서 `"smooth"` 또는 `"jittering"`을 선택합니다. Jittering은 프레임·관절별 독립 균등 잡음이며 `amplitude_rad`는 최대 절댓값입니다. 설정과 두 방식의 차이는 [증강 사용법](../src/augmentation/README.md#프레임별-독립-잡음-jittering)을 참고하세요.

`dataset`에서 데이터셋 이름·원본·분할·출력 경로와 클래스 개수·Test 개수·Fold 수·seed를 지정할 수 있습니다. 생략하면 기존 data1 설정을 유지합니다. data2는 `experiment.data2.local.json`을 환경변수로 선택하며 [별도 사용법](data2_usage.md)을 따릅니다.

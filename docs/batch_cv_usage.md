# 특징 그룹 × 모델 batch CV

`experiment.local.json`의 `batch`에 비교할 그룹 N개와 모델 설정 M개를 등록하면 N×M개 5-fold CV를 순서대로 실행합니다.
Development만 사용하며 고정 Test는 사용하지 않습니다. 단독 `model`·`feature_names`와 독립적입니다.
[로컬 설정 안내](local_experiment_config.md) · [특징 가이드](feature_guide.md) · [증강 안내](../src/augmentation/README.md)

## 설정 예시

다음은 로컬 JSON 안의 `batch` 항목 예시입니다. 모델 키는 결과 표의 열 이름이며 `name`은 실제 분류기 종류입니다.
같은 모델도 키를 달리하면 파라미터별로 비교할 수 있습니다.

```json
"batch": {
  "feature_groups": {
    "A_no_aug": {
      "features": ["pre_opening_arm_speed", "post_opening_wrist_speed", "post_opening_arm_speed"],
      "augmentation_enabled": false
    },
    "B_aug": {
      "features": ["pre_opening_arm_speed", "post_opening_wrist_speed", "post_opening_arm_speed"],
      "augmentation_enabled": true
    }
  },
  "models": {
    "lda": {"name": "lda", "parameters": {}},
    "rbf_svm": {"name": "rbf_svm", "parameters": {"C": 1.0, "gamma": "scale"}},
    "knn_3": {"name": "knn", "parameters": {"n_neighbors": 3}},
    "knn_5": {"name": "knn", "parameters": {"n_neighbors": 5}}
  }
}
```

2그룹 × 4설정 = 8개 CV, 총 40개 Fold입니다. 빈 그룹이나 모델 목록은 오류입니다.

키에는 영문·숫자·밑줄·하이픈을 사용합니다. 특징 순서가 모델 입력 순서이며 중복은 허용하지 않습니다.
그룹·모델 목록에는 기본 선택이 없습니다. 등록한 목록이 전체 비교 대상입니다.
모델 설명과 ν-SVM linear/RBF, KNN·K-means 예시는 [모델 패키지](../src/models/README.md)에 있습니다.

## 그룹별 증강과 4조건 비교

객체 형식은 `features`와 `augmentation_enabled`를 모두 지정합니다.
그룹의 증강 여부가 공통 `augmentation.enabled`보다 우선하고, 잡음 크기·간격·개수·seed·손가락 포함·저장 여부는 공통 `augmentation`을 사용합니다.
기존 배열 형식 `"group": ["특징명"]`도 지원하며 공통 증강 여부를 따릅니다.

| 조건 | 특징 | 증강 | 비교 목적 |
|---|---|---|---|
| A | 기준 | 없음 | 기준 |
| B | 기준 | 있음 | B−A: 증강 효과 |
| C | 기준 + 후보 | 없음 | C−A: 특징 추가 효과 |
| D | 기준 + 후보 | 있음 | D−C: 후보 특징에서 증강 효과 |

A/B와 C/D의 특징 목록은 각각 같은 순서로 맞추세요. 모든 그룹은 동일한 원본 Fold를 사용하고 증강은 Train에만 추가합니다.
증강본을 포함해 정규화기와 모델을 학습하며, Valid와 전체 OOF는 원본만 평가합니다.
통계 특징 `["statistics"]` 그룹에서는 시계열 증강을 지원하지 않습니다.

## 실행과 일부 선택

프로젝트 루트에서 실행합니다.

```bash
.venv/bin/python src/train_baseline.py batch-cv
.venv/bin/python src/train_baseline.py batch-cv --feature-groups A_no_aug B_aug --models rbf_svm
```

CLI 키는 로컬 JSON의 키와 일치해야 합니다. batch에서는 `--model` 대신 `--models`를 사용합니다.
단독 모델·특징이 비어 있어도 batch 목록과 계산 조건이 유효하면 실행할 수 있습니다.

## 결과의 읽는 법

```text
outputs/baseline/batch_cv/실행시각/
  comparison.md
  batch_config.json
  batch_runtime.json
  summary.csv
  matrix_지표.csv
  그룹/모델설정/
    experiment_log.md
    model_config.json
    augmentation_config.json
    cv_metrics.csv
    oof_metrics.csv
    oof_predictions.csv
    fold_1/ … fold_5/
      train_features.csv
      valid_features.csv
      augmented_train_features.csv   # 증강 활성화 시
      augmented_timeseries/          # 저장 옵션 활성화 시
```

| 자료 | 내용 |
|---|---|
| `comparison.md` | 점수 표·특징 설명·공통 설정·모델 파라미터·그룹별 실제 증강 설정·전체 시간 |
| `summary.csv` | 조합·성공 여부·오류, Fold 평균/SD, 전체 OOF 지표, `augmentation_enabled` |
| `batch_config.json` | 실행 시점의 특징 목록·모델·계산 기준. `group_augmentation`은 그룹별 실제 적용값 |
| `matrix_지표.csv` | 특징 그룹이 행, 모델 설정이 열인 Fold 평균 ± SD 표 |
| `oof_predictions.csv` | 원본 Development의 특징값·정답·예측·Fold |
| `batch_runtime.json` | 시작·종료 시각(시간대 포함), `elapsed_seconds`, 실행 상태 |

`accuracy`는 정답 비율, `balanced_accuracy`는 클래스별 재현율 평균,
`macro_f1`은 클래스별 F1 평균, `failure_recall`은 실패(0) 중 찾은 비율입니다.

Markdown의 점수 셀은 다음처럼 표시합니다.

```text
0.7250 ± 0.1369
범위: 0.5000~0.8750
```

첫 줄은 5개 Fold 평균 ± 표본 표준편차(ddof=1), 둘째 줄은 실제 Fold 최저~최고입니다.
평균에서 SD를 더하고 뺀 범위가 아니며 미래 성능의 보장 구간도 아닙니다. 값 1은 100%입니다.
최소~최대 줄은 Markdown에만 추가되고 matrix CSV에는 기존 평균 ± SD를 유지합니다.
전체 OOF 지표는 40개 예측을 합쳐 계산하므로 Fold 지표의 평균과 다를 수 있습니다.

## 실행 시간과 실패 처리

전체 시간에는 설정 검증, 모든 조합 실행과 비교 보고서 생성이 포함됩니다.
`comparison.md`에도 초·분을 함께 표시합니다.

- 모두 완료: `success`, 종료 코드 0.
- 일부 조합 실패: `partial_failure`, 종료 코드 1. 해당 로그를 남기고 다음 조합을 계속합니다.
- 사용자 중단: `interrupted`와 그때까지 시간을 저장합니다.
- 그 밖의 예외: 결과 폴더가 생성된 경우 `failed`로 기록합니다.
- 결과 폴더 생성 전 설정 오류·프로세스 강제 종료는 시간 기록이 없을 수 있습니다.

각 조합 뒤 보고서를 갱신하며 아직 실행하지 않은 셀은 `미실행`입니다.
자동 재개는 없고 필요한 그룹·모델만 선택해 새 실행으로 다시 시도합니다.
설정은 오류를 피해 임의 보정하지 않습니다. 관찰 시간 부족·개방 검출 실패·불가능한 ν 값 등은 원본과 설정을 점검하세요.

## 비교 후 기록

선택한 그룹 특징과 모델 파라미터는 단독 `feature_names`·`model`로 직접 옮깁니다. 자동 반영하지 않습니다.
현재 프로젝트에서는 고정 Test를 이미 평가했으므로 후속 비교는 Development CV로 구분해 기록합니다.
최종 학습 명령의 동작과 Test 한계는 [로컬 설정 안내](local_experiment_config.md#최종-학습과-test)에 있습니다.
기존 결과는 문서나 로컬 설정을 바꿔도 자동 수정되지 않습니다.

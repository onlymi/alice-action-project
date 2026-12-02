# 중첩 교차검증 사용법

`nested-cv`는 Development 40개 안에서 특징과 모델 후보를 선택하는 절차를 평가합니다. 기존 cv와 batch-cv는 기존 설정을 계속 사용합니다.

```bash
.venv/bin/python src/train_baseline.py nested-cv
```

## 로컬 설정

`experiment.local.json`의 최상위 `nested_cv`에서 후보를 독립적으로 지정합니다. 현재 로컬 파일에는 기존 배치의 그룹과 모델을 복사했습니다.

```json
"nested_cv": {
  "inner_splits": 4,
  "selection_metric": "balanced_accuracy",
  "seed": 42,
  "feature_groups": {
    "A": {"features": ["pre_opening_arm_speed"], "augmentation_enabled": false},
    "B": {"features": ["pre_opening_arm_speed", "post_opening_wrist_speed"], "augmentation_enabled": false}
  },
  "models": {
    "rbf_C1": {"name": "rbf_svm", "parameters": {"C": 1.0, "gamma": "scale"}},
    "rbf_C3": {"name": "rbf_svm", "parameters": {"C": 3.0, "gamma": "scale"}},
    "knn3": {"name": "knn", "parameters": {"n_neighbors": 3}}
  }
}
```

特徴グループ N개와 모델 설정 M개를 교차해 N×M개 후보를 비교합니다. 같은 모델의 다른 하이퍼파라미터는 별칭을 달리해 등록합니다. 단독 model, feature_names와 batch 후보 목록은 이 모드의 선택에 사용하지 않습니다. 손·입력 종류·개방 기준은 공통 feature_config를 사용합니다.

## 평가 순서

1. 기존 data/splits의 바깥 5개 Fold를 읽습니다. 매번 Train 32개와 Valid 8개를 사용합니다.
2. Train 32개에서만 계층화·셔플한 안쪽 CV를 만듭니다. 모든 후보가 같은 안쪽 분할을 공유합니다.
3. 안쪽 Fold Train마다 새 StandardScaler와 분류기를 학습합니다. 증강을 켠 그룹은 해당 안쪽 Train만 증강합니다.
4. selection_metric의 안쪽 Fold 평균이 가장 높은 조합을 선택합니다. 동점이면 JSON에서 먼저 나온 그룹·모델을 선택합니다.
5. 선택된 조합을 바깥 Train 32개 전체로 다시 학습하고 바깥 Valid 8개를 한 번 평가합니다. 증강은 이때도 Train에만 적용합니다.
6. 다섯 바깥 Fold의 예측을 모아 Development OOF를 계산합니다.

selection_metric은 accuracy, balanced_accuracy, macro_f1, failure_recall을 지원합니다. 기본은 balanced_accuracy입니다. seed는 안쪽 분할에 사용하며 바깥 분할은 기존 파일을 그대로 읽습니다. 한 후보의 안쪽 학습이 실패하면 오류를 기록하고 해당 후보를 선택에서 제외합니다. 한 바깥 Fold에서 성공한 후보가 하나도 없으면 실행을 중단합니다. 바깥 재학습이나 평가 실패도 실행 실패로 기록합니다.

## 결과

출력 위치는 outputs/baseline/nested_cv/실행시각/입니다.

| 파일 | 내용 |
|---|---|
| nested_config.json | 후보·선택 지표·실제 특징 설정·증강·모델 기본값 |
| inner_candidates.csv | 바깥 Fold별 후보의 안쪽 평균 지표와 실패 원인 |
| outer_metrics.csv | 선택된 조합과 바깥 평가 지표·정답 수 |
| oof_predictions.csv, oof_metrics.csv | 바깥 평가를 합친 에피소드별 예측과 지표 |
| comparison.md | 바깥 평가 차례별 선택 조합·정답 수와 OOF 요약 |
| runtime.json | 전체 소요 시간과 종료 상태 |
| outer_번호/ | Train·Valid와 안쪽 분할 목록, 선택 설정, 재학습 모델 |

중첩 OOF는 후보를 고르는 절차의 평가값입니다. 바깥 Fold마다 다른 조합이 선택될 수 있습니다. 고정 Test와 기존 기준 OOF 비교 기능은 사용하지 않습니다. 바깥 평가가 끝나면 같은 후보를 Development 40개 전체의 기존 5-fold로 비교하고 최종 조합을 고릅니다. 선택한 조합으로 원본 40개 전체를 다시 학습해 final/model.joblib에 저장합니다. Fold 모델을 합치지 않습니다. 증강을 켠 조합은 최종 학습에서도 원본 40개에 증강본을 더합니다. final/selection_candidates.csv와 final/selected_config.json의 CV 점수는 구성 선택용이며 바깥 OOF 성능과 따로 기록합니다. 이전에 Development 전체를 보고 고른 특징 후보 자체의 선택 영향까지 이번 중첩 CV가 없애지는 않습니다.

최종 결과의 final/development_manifest.csv에는 학습한 원본 40개의 경로가 기록됩니다. final/selected_config.json에는 실제 모델 파라미터·입력 특징 순서·증강 설정도 저장합니다. 최종 선택은 바깥 Fold에서 가장 많이 뽑힌 후보를 따르는 방식이 아니라 전체 Development CV를 새로 수행합니다.

## 모든 후보의 지표 확인

각 outer_번호/candidate_comparison.md에 해당 바깥 Train에서 수행한 모든 후보의 안쪽 CV 지표를 표시합니다. final/candidate_comparison.md에는 Development 전체의 최종 선택용 CV 지표를 표시합니다. 정확도·균형 정확도·Macro F1·실패 Recall을 각각 특징 그룹 × 모델 표로 제공하며, 각 셀은 평균 ± 표본 표준편차와 최소~최대입니다. 같은 폴더에 matrix_지표.csv도 저장합니다. 루트 comparison.md에서 각 표로 이동할 수 있으며, 바깥 Fold별 네 지표도 확인할 수 있습니다. 바깥 평가는 각 Fold에서 선택된 후보에 대해서만 수행합니다.

## 저장 모델을 재학습 없이 Test에 적용

```bash
.venv/bin/python src/train_baseline.py saved-test --model-file outputs/baseline/nested_cv/실행시각/final/model.joblib
```

자신이 생성한 신뢰하는 joblib 파일을 사용합니다. 저장된 특징 순서와 FeatureConfig로 data/splits/test.csv의 원본 8개를 추출하고 저장 모델의 predict만 호출합니다. 모델에 포함된 StandardScaler도 그대로 사용합니다. 다른 Test 목록은 --test-manifest로 지정할 수 있으며 성공 4개·실패 4개를 요구합니다. final/development_manifest.csv가 있으면 학습 에피소드와의 중복도 검사합니다.

결과는 모델 파일 옆 saved_test_실행시각 폴더에 test_metrics.csv, test_predictions.csv, test_features.csv, evaluation_config.json으로 저장됩니다. 메타데이터에 원본 모델의 SHA-256과 실제 사용한 특징 설정을 기록합니다. 기존 test 명령은 전체 학습 후 평가이며 saved-test는 저장된 모델을 그대로 평가합니다.

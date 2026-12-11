# 실험 결과 시각화와 오분류 해석

먼저 어떤 데이터셋의 어떤 실행을 볼지 정한 뒤, 원래 특징값의 분포를 볼지 모델의 군집 배정을 볼지 선택합니다. 산점도는 저장된 OOF를 읽는 별도 명령이고, K-means 그림은 학습한 Fold 모델로 자동 저장됩니다. 두 그림은 색상의 의미와 좌표 변환이 다릅니다.

## 1. 저장 OOF 선택

프로젝트 루트에서 [실험 가이드](experiment_guide.md)의 환경변수로 data1 또는 data2 설정을 선택합니다. 가장 확실한 방법은 원하는 실행의 CSV를 직접 지정하는 것입니다.

```bash
.venv/bin/python src/plot_feature_scatter.py \
  --csv outputs/data1/baseline/custom/특징수_features/모델/cv_실행시각/oof_predictions.csv
```

data2는 `outputs/data2/baseline/` 아래 실제 결과 경로로 바꿉니다. `--csv`를 사용하면 그룹·모델의 기본 선택이 필요하지 않습니다. 단독 CV·batch·중첩 CV의 저장 OOF를 입력할 수 있습니다. 중첩 OOF는 바깥 Fold마다 모델이 다를 수 있어, 저장 설정으로 모든 Fold에 공통인 특징을 재계산합니다. 공통 특징이 2개 미만이면 전체 산점도를 만들 수 없습니다.

배치 결과를 반복해서 볼 때는 JSON의 `scatter`에 결과 폴더의 실제 그룹·모델 키를 지정합니다. 기본값은 없습니다.

```json
"scatter": {
  "group": "pre_arm_post_wrist_arm_3",
  "model": "rbf_C1"
}
```

```bash
.venv/bin/python src/plot_feature_scatter.py
# 특정 batch 실행을 고를 때
.venv/bin/python src/plot_feature_scatter.py \
  --run-dir outputs/data1/baseline/batch_cv/실행시각 \
  --group pre_arm_post_wrist_arm_3 --model rbf_C1
```

직접 CSV를 지정하지 않으면 선택 데이터셋 결과 루트의 최신 batch 중 해당 그룹·모델의 OOF를 찾습니다. CLI 선택은 config보다 우선하고 `--run-dir`와 `--csv`는 함께 사용할 수 없습니다. 실행 시 출력되는 사용 CSV 경로를 확인하세요. `oof_reference_csv`는 CV 예측 변화 비교용이며 이 입력을 선택하지 않습니다.

특징 목록은 해당 실행의 `batch_config.json`에서 읽고, 기록이 없는 직접 CSV는 path·label·prediction·fold 등 메타데이터를 제외한 특징 열을 사용합니다. 현재 local을 바꾸어도 과거 OOF의 값과 예측은 바뀌지 않습니다.

## 2. 축과 점 읽기

일반 특징 산점도는 재학습이나 PCA를 수행하지 않고 원래 특징값을 축으로 사용합니다. 특징 순서에서 앞선 항목이 X축, 뒤 항목이 Y축입니다. 분류 모델이 linear인지 RBF인지에 따라 좌표가 달라지는 것은 아닙니다.

| 표시 | 의미 |
|---|---|
| 빨간 X | 실제 실패 |
| 파란 원 | 실제 성공 |
| 검은 테두리 | OOF 예측이 정답과 다른 점 |
| `F-000028`, `S-000023` | 실제 실패 28번, 실제 성공 23번 |

따라서 원에 오류 테두리가 있으면 성공을 실패로 예측한 오경보입니다. 점이 적어 보이면 값이 같은 에피소드가 겹쳤는지 `scatter_points.csv`로 확인하세요. 그림에서 멀리 떨어진 점은 원본·개방 검출을 조사할 대상이지 자동 삭제 대상이 아닙니다.

모델을 바꿔도 같은 특징값과 실제 라벨이면 좌표는 같고 오류 표시만 달라집니다. 두 축에서 가까운 성공·실패는 비교할 후보이지만 전체 입력 공간에서도 가깝다는 뜻은 아닙니다. 전체 거리를 비교할 때는 단위가 다른 특징을 표준화하고, 가까운 성공 2~3개의 시계열·영상을 놓친 실패와 대조합니다. 후속 순서는 [실패 진단](analysis/failure_diagnosis.md)을 참고하세요.

## 3. 여러 특징은 모든 쌍으로 확인

특징 N개는 `N×(N−1)/2`개의 조합을 만듭니다. 세 특징이면 3쌍, 다섯 특징이면 10쌍입니다. 한 특징만으로는 두 축 산점도를 만들 수 없습니다.

조합마다 PNG를 만들지 않고 페이지당 기본 6개 패널로 묶은 PDF 두 개를 저장합니다. 10개 특징은 45쌍·PDF당 8페이지이고, 20개는 190쌍·32페이지입니다. 104개는 5,356쌍이므로 필요한 일부 특징을 명시해 보는 편이 실용적입니다.

```bash
.venv/bin/python src/plot_feature_scatter.py \
  --csv 실제경로/oof_predictions.csv \
  --features opening_duration_s post_opening_wrist_speed post_opening_arm_speed \
  --pairs-per-page 2 --annotate errors
```

`--features`는 원래 입력에 있는 중복 없는 두 특징 이상이어야 합니다. 표시할 축만 줄이며 예측은 원래 전체 입력으로 만든 OOF를 유지합니다. 페이지당 패널은 1·2·4·6·9개를 지원합니다.

번호 표시는 `--annotate all`, `errors`, `none`으로 바꿉니다. 기본 설정은 특징이 여러 개일 때 오분류 ID를, 두 특징일 때 전체 ID를 표시합니다. 번호가 겹치면 부분 특징이나 errors 표시를 사용하세요.

### 저장 파일

기본 위치는 사용한 CSV 옆 `scatter/실행시각/`입니다. `--output-dir 경로`로 바꿀 수 있지만 같은 폴더를 명시적으로 재사용하면 같은 이름의 파일을 갱신합니다. 예전의 다른 파일까지 삭제하지는 않습니다.

| 파일 | 내용 |
|---|---|
| `pairwise_labels.pdf` | 전체 특징 쌍의 실제 라벨 분포 |
| `pairwise_oof_errors.pdf` | 같은 모든 쌍에서 OOF 오류 강조 |
| `pairwise_labels_preview.png`, `pairwise_oof_errors_preview.png` | 각 PDF의 첫 페이지만 미리보기 |
| `pair_index.csv` | 모든 특징 쌍의 페이지·패널 번호 |
| `scatter_points.csv` | 전체 에피소드 ID·특징·정답·예측·오류 여부 |
| `oof_errors.csv` | 오분류 에피소드만 모은 목록 |
| `source.json` | 사용 경로·저장 설정·전체/선택 특징·쌍과 페이지 수 |
| `scatter_labels.png`, `scatter_oof_errors.png` | 두 특징인 경우 추가 저장 |

미리보기는 기본 최대 6쌍만 보이지만 PDF에는 전체 쌍이 있어 수가 다를 수 있습니다. 전체 확인은 PDF와 pair_index를 사용합니다.

## 4. K-means 군집과 실제 라벨 대조

K-means는 `cv`, `batch-cv`, `test` 학습 시 Fold별 군집 그림을 자동 저장합니다. 단독 모델이나 batch 후보에서 군집 수를 지정합니다.

```json
"model": {"name": "kmeans", "parameters": {"n_clusters": 3}}
```

```bash
.venv/bin/python src/train_baseline.py cv
# batch.models에 두 키를 등록한 경우
.venv/bin/python src/train_baseline.py batch-cv --models kmeans_2 kmeans_3
```

`n_clusters=2`는 2-means, 3은 3-means입니다. `--model kmeans`를 붙이면 local 파라미터 대신 기본 군집 수 2를 사용하므로 주의하세요. 그림은 이미 학습한 scaler·모델을 사용하며 시각화를 위해 다시 학습하지 않습니다.

### 군집 그림의 색·도형·좌표

색은 **군집 번호**, X는 실제 실패, 원은 실제 성공, 별은 군집 중심, 검은 테두리는 오분류입니다. 일반 산점도의 라벨 색상과 구별하세요. 각 군집은 Train의 다수 라벨로만 성공/실패에 대응합니다. `C0 → failure (Train F/S=[8, 2])`는 Train 실패 8개·성공 2개의 군집을 실패로 연결했다는 뜻입니다. 군집이 3개여도 예측 라벨은 두 종류이며 여러 군집이 같은 라벨에 대응할 수 있습니다.

왼쪽은 Train, 오른쪽은 Valid 또는 Test이며 같은 Fold 모델과 색을 공유합니다. 다른 Fold의 C0를 같은 군집으로 해석하지 않습니다.

| 특징 수 | 그림 좌표 |
|---|---|
| 1개 | 가로축은 특징, 세로축은 표시용이며 물리적 의미 없음 |
| 2개 | 원래 특징값. 배경은 scaler 적용 거리로 계산한 실제 군집 영역 |
| 3개 이상 | Train에만 맞춘 scaler·PCA의 2차원 투영. 전체 공간의 군집 배정을 색으로 표시하고 2차원 분할 경계는 그리지 않음 |

PCA 그림에서 겹쳐도 원래 전체 공간에서는 다를 수 있습니다.

### K-means 결과 보관

단독 CV의 `custom/특징수_features/kmeans/cv_시각/fold_번호/`, batch의 `batch_cv/시각/그룹/모델/fold_번호/`, 일반 Test의 `test_시각/`에서 확인합니다. 통계 특징이면 custom 대신 statistics 경로를 사용하고, 앞의 결과 루트는 데이터셋별 설정을 따릅니다.

| 파일 | 내용 |
|---|---|
| `kmeans_clusters.png`, `kmeans_visualization.md` | 군집 그림과 해당 실행의 해석 안내 |
| `cluster_assignments.csv` | split·실제값·군집·예측·오류·좌표·ID |
| `cluster_centers.csv`, `cluster_centers_standardized.csv` | 원래 단위와 표준화 공간의 중심 |
| `cluster_info.json` | Train 군집별 라벨 수·대응·특징·모델 설정 |
| `kmeans_pipeline.joblib` | 학습된 Fold scaler·K-means |

과거 실행에 그림이 자동으로 소급 추가되지는 않습니다. Fold 모델을 저장하지 않은 예전 결과는 같은 그림을 복원하려면 재학습이 필요합니다. 시각화 결과는 해당 실행 당시의 특징·보정값으로 해석하며, Test 그림을 반복해서 보며 특징을 고르는 것은 개발에 Test를 사용하는 일이 됩니다.

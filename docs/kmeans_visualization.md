# K-means 군집 시각화

K-means로 `cv`, `batch-cv`, `test`를 실행하면 학습한 모델로 군집 그림과 상세 배정을 자동 저장합니다.
그림 생성을 위해 모델·정규화기를 다시 학습하지 않습니다.

## 실행

`experiment.local.json`의 단독 모델을 선택합니다.

```json
"model": {"name": "kmeans", "parameters": {"n_clusters": 3}}
```

```bash
.venv/bin/python src/train_baseline.py cv
```

2-means는 `n_clusters`를 2로 바꾸면 됩니다. 특징은 `feature_names`를 사용합니다.
배치에서는 `batch.models`에 `kmeans_2`, `kmeans_3`를 등록하고 실행하세요.

```bash
.venv/bin/python src/train_baseline.py batch-cv --models kmeans_2 kmeans_3
```

위 명령의 모델 키는 로컬 설정에 실제로 등록되어 있어야 합니다.
`--model kmeans`는 단독 로컬 파라미터 대신 모델 기본값(2개 군집)을 사용합니다.

## 저장 위치와 파일

- 단독 CV: `outputs/baseline/custom/특징수_features/kmeans/cv_시각/fold_1/`부터 `fold_5/`
- 배치 CV: `outputs/baseline/batch_cv/시각/그룹/모델설정/fold_1/`부터 `fold_5/`
- 최종 Test: 해당 `test_시각/` 폴더. 오른쪽 패널이 Test입니다.
- 통계 특징은 단독 결과 경로의 `custom` 대신 `statistics`를 사용합니다.

| 파일 | 설명 |
|---|---|
| `kmeans_clusters.png` | 왼쪽 Train, 오른쪽 Valid 또는 Test의 군집·실제 라벨·오분류·중심 |
| `kmeans_visualization.md` | 그림과 해석 안내 |
| `cluster_assignments.csv` | 에피소드별 split, 실제 라벨, 군집 번호, 예측, 오분류, 그림 좌표·ID |
| `cluster_centers.csv` | 원래 특징 단위로 복원한 군집 중심과 대응 라벨 |
| `cluster_centers_standardized.csv` | 정규화된 공간의 군집 중심 |
| `cluster_info.json` | Train 군집별 실패·성공 개수, 라벨 대응, 정규화·특징·모델 설정 |
| `kmeans_pipeline.joblib` | 해당 Fold의 학습된 정규화기와 K-means 파이프라인 |

## 해석

- 점 색상은 군집 번호입니다. 기존 성공·실패 산점도의 색상 의미와 다릅니다.
- X 마커는 실제 실패, 원 마커는 실제 성공, 별은 군집 중심입니다.
- 검은 테두리는 군집에 연결된 라벨로 예측했을 때 틀린 점입니다.
- 제목의 `C0 → failure (Train F/S=[8, 2])`는 군집 0에 Train 실패 8개·성공 2개가 있어서 실패로 연결했다는 뜻입니다.
- 군집 라벨은 Train의 다수 라벨로만 정합니다. 군집이 3개여도 예측 라벨은 실패·성공 두 종류이며 여러 군집이 같은 라벨에 대응할 수 있습니다.
- Train과 Valid는 같은 Fold 모델·색상을 공유합니다. 다른 Fold의 C0는 다른 군집일 수 있습니다.

### 특징 차원에 따른 표시

- **특징 2개:** 원래 특징값을 축으로 표시하고, 배경색에 실제 군집 분할 영역을 표시합니다. 영역 계산에는 학습된 StandardScaler를 적용한 거리를 사용합니다.
- **특징 1개:** 가로축이 특징, 세로축은 표시용 축입니다. 세로 위치는 의미가 없습니다.
- **특징 3개 이상:** Train에서 정규화하고 Train에만 PCA를 맞춘 2차원 투영입니다. 전체 특징 공간의 군집 배정을 색으로 표시하며 2차원 분할 영역은 그리지 않습니다. 투영에서 겹쳐 보여도 실제 고차원 공간에서는 떨어져 있을 수 있습니다.

관절 속력 단위와 개방 조건은 `cluster_info.json`의 해당 실행 설정을 확인하세요.
기존 결과에는 그림이 자동 추가되지 않으며, 새 실행부터 저장됩니다.

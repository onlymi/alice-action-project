# 선택한 그룹의 모든 특징 쌍 산점도

저장된 OOF 결과를 읽어 선택한 그룹의 특징을 두 개씩 모두 비교합니다.
특징이 N개면 `N×(N−1)/2`개 조합입니다. 재학습·정규화·PCA로 좌표를 바꾸지 않습니다.
모든 축은 저장된 원래 특징값입니다.

## 1. 결과 선택과 실행

`experiment.local.json`에 결과 폴더의 그룹 키와 모델 설정 키를 지정합니다. 기본 선택은 없습니다.

```json
"scatter": {
  "group": "D_time_wrist_arm",
  "model": "rbf_svm"
}
```

```bash
.venv/bin/python -m visualization.scatter
```

CLI는 config보다 우선합니다. 기존 실행 파일도 같은 기능을 제공합니다.

```bash
.venv/bin/python src/plot_feature_scatter.py --group D_time_wrist_arm --model rbf_svm
```

해당 그룹·모델의 OOF 결과가 있는 최신 batch 실행을 선택합니다.
과거 결과를 지정하려면 `--run-dir outputs/baseline/batch_cv/실행시각`을 추가하세요.
`--csv 실제경로/oof_predictions.csv`로 직접 지정하면 그룹·모델 선택 없이 사용할 수 있습니다.
`--run-dir`와 `--csv`는 함께 쓸 수 없습니다. 출력된 사용 CSV 경로를 확인하세요.

특징 목록은 **해당 실행의 batch_config.json에 기록된 그룹**에서 읽습니다.
기록 파일이 없는 직접 CSV는 path·label·prediction·fold 등 메타데이터를 제외한 컬럼을 사용합니다.
현재 로컬 config를 바꾸어도 기존 CSV의 값이나 당시 특징 정의는 바뀌지 않습니다.

## 2. 특징이 세 개라면

개방 시간·손목 속력·팔 속력 그룹은 다음 세 조합을 모두 그립니다.

1. 개방 시간 ↔ 손목 속력
2. 개방 시간 ↔ 팔 속력
3. 손목 속력 ↔ 팔 속력

저장된 그룹의 특징 순서에 따라 앞쪽 특징이 X축, 뒤쪽 특징이 Y축이 됩니다.
특징이 한 개뿐이면 두 특징 간 산점도를 만들 수 없으므로 다른 그룹을 선택하라는 오류가 표시됩니다.

## 3. 특징이 많아도 파일이 늘어나지 않도록 저장

조합별 PNG를 모두 만들지 않고 **한 페이지 최대 6개 패널**로 묶은 PDF 두 개를 저장합니다.
전체 조합을 생략하거나 상위 일부만 자동 선택하지 않습니다.

| 파일 | 내용 |
|---|---|
| `pairwise_labels.pdf` | 모든 특징 쌍의 실제 성공·실패 분포 |
| `pairwise_oof_errors.pdf` | 동일한 모든 쌍에서 선택 모델의 OOF 오분류 강조 |
| `pairwise_labels_preview.png` | 첫 PDF의 첫 페이지 미리보기 |
| `pairwise_oof_errors_preview.png` | 오분류 PDF의 첫 페이지 미리보기 |
| `pair_index.csv` | 특징 쌍별 PDF 페이지·패널 번호 |
| `scatter_points.csv` | 전체 에피소드 특징값·정답·예측·점 ID·오분류 여부 |
| `source.json` | 입력 경로·당시 설정·전체/선택 특징 목록·조합 수·페이지 수 |

**두 특징일 때는 기존처럼 `scatter_labels.png`·`scatter_oof_errors.png`도 추가 저장**합니다.
PNG 미리보기는 첫 페이지뿐이므로, 전체는 PDF 또는 `pair_index.csv`를 확인하세요.

기본 출력 위치는 사용한 CSV 폴더의 `scatter/실행시각/`입니다.
`--output-dir outputs/analysis/my_scatter`로 다른 폴더에 저장할 수 있습니다.
명시적으로 같은 출력 폴더를 재사용하면 같은 이름의 파일은 갱신됩니다.
이전 실행에서 생긴 다른 파일까지 자동 삭제하지는 않습니다.

## 4. 많은 특징을 살펴보는 방법

| 특징 수 | 쌍의 수 | 기본 설정의 PDF당 페이지 수 |
|---|---|---|
| 3 | 3 | 1 |
| 5 | 10 | 2 |
| 10 | 45 | 8 |
| 20 | 190 | 32 |
| 104 | 5,356 | 893 |

파일은 두 PDF로 제한되지만, 전체 조합을 그리는 시간과 페이지 수는 여전히 증가합니다.
특정 특징만 집중해서 보려면 **직접 부분 목록을 선택**하세요. 모델 예측은 원래 그룹 전체를
사용한 OOF 결과 그대로이며, 부분 목록으로 재학습하는 것은 아닙니다.

```bash
.venv/bin/python -m visualization.scatter \
  --features opening_duration_s post_opening_wrist_speed post_opening_arm_speed
```

선택한 그룹에 없는 특징, 중복 특징, 두 개 미만 선택은 오류입니다.
페이지당 패널 개수도 바꿀 수 있습니다.

```bash
# 더 크게 보기: 페이지당 2개
.venv/bin/python -m visualization.scatter --pairs-per-page 2
# 더 압축하기: 페이지당 9개
.venv/bin/python -m visualization.scatter --pairs-per-page 9
```

지원 개수는 1·2·4·6·9입니다. 조합마다 별도 파일을 만드는 옵션은 없습니다.

## 5. 해석과 에피소드 번호

- 빨간 X: 실제 실패, 파란 원: 실제 성공
- 검은 테두리: 실제 정답과 OOF 예측이 다른 에피소드 (오분류 PDF)
- F-000019: 실패 에피소드 19번, S-000019: 성공 에피소드 19번
- 가까운 위치에 성공·실패가 섞이면 해당 두 특징만으로 구분하기 어려운 사례를 조사합니다.
- 멀리 떨어진 점은 영상·개방 탐지·기록을 확인할 대상이며 자동으로 제거하지 않습니다.

여러 패널에서 같은 에피소드 이름이 겹치는 것을 줄이기 위해, **특징 3개 이상은 기본적으로
번호를 숨깁니다.** 두 특징은 기존처럼 전체 번호를 표시합니다.

```bash
.venv/bin/python -m visualization.scatter --annotate errors
.venv/bin/python -m visualization.scatter --annotate all
.venv/bin/python -m visualization.scatter --annotate none
```

같은 그룹에서 모델을 바꾸면 점 좌표·실제 정답은 같고 오분류 표시가 달라집니다.
축의 특징쌍이 모델 입력 전체가 아닐 수 있으므로 두 축에서 점이 겹쳐도 다른 입력 특징에서
구분될 수 있습니다. Development OOF를 조사하는 용도이며 고정 Test로 특징을 선택하지 마세요.
K-means의 군집 색상·중심·분할 영역 그림은 별도 `kmeans_clusters.png`를 사용합니다.

## オ分류 에피소드 확인

특징이 여러 개이면 기본으로 OOF 오분류 점 옆에 에피소드 ID를 표시합니다. F-000028은 실제 실패 28번, S-000023은 실제 성공 23번입니다. oof_errors.csv에 오분류 에피소드만 정답·예측·Fold·특징값과 함께 저장합니다. --annotate all은 전체 점, --annotate errors는 오분류 점, --annotate none은 번호를 숨깁니다.

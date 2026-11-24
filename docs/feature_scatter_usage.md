# 손목·팔 속력 산점도 사용법

저장된 `oof_predictions.csv`를 읽어 에피소드별 손목·팔 속력 분포를 그립니다.
재학습하거나 특징을 다시 계산하지 않습니다. 실제 성공·실패와 OOF 오분류를 구분합니다.

## 1. 실행

프로젝트 루트에서 실행합니다. 현재 가상환경에는 matplotlib을 설치했습니다.
새 환경에서는 기존 프로젝트 의존성과 함께 설치하세요.

```bash
.venv/bin/python -m pip install -e .
.venv/bin/python src/plot_feature_scatter.py
```

옵션이 없으면 실행시각 폴더 이름 기준 최신 결과 중
`C_wrist_arm/rbf_svm/oof_predictions.csv`가 존재하는 실행을 선택합니다.
최신 실행에 해당 파일이 없으면 이전 실행을 사용할 수 있으므로 **출력되는 사용 CSV 경로를 확인하세요.**

특정 실행 결과 선택:

```bash
.venv/bin/python src/plot_feature_scatter.py \
  --run-dir outputs/baseline/batch_cv/20261125_013720_267961
```

모델을 바꿔 OOF 오류 비교:

```bash
.venv/bin/python src/plot_feature_scatter.py \
  --run-dir outputs/baseline/batch_cv/20261125_013720_267961 \
  --group C_wrist_arm --model knn_3
```

CSV 직접 지정과 출력 폴더 지정:

```bash
.venv/bin/python src/plot_feature_scatter.py \
  --csv outputs/baseline/batch_cv/20261125_013720_267961/C_wrist_arm/rbf_svm/oof_predictions.csv \
  --output-dir outputs/analysis/wrist_arm_scatter
```

`--csv`와 `--run-dir`는 함께 지정할 수 없습니다.
`--csv`를 쓰면 그 경로가 입력을 결정하며 `--group`·`--model`로 입력을 다시 선택하지 않습니다.

## 2. 결과 파일

기본 저장 위치는 입력 CSV 폴더 아래 `scatter/실행시각/`입니다.
`--output-dir`를 지정하면 지정 폴더에 저장하며 같은 이름의 파일이 있으면 갱신합니다.

| 파일 | 내용 |
|---|---|
| `scatter_labels.png` | 실제 실패·성공을 색상과 마커로 구분한 산점도 |
| `scatter_oof_errors.png` | 같은 분포에서 선택한 모델의 OOF 오분류에 검은 테두리 추가 |
| `scatter_points.csv` | 원본 데이터에 점 ID·오분류 여부를 추가한 에피소드 조회표 |
| `source.json` | 입력 CSV 경로, 사용한 특징 설정·모델 메타데이터, 점 개수·오분류 개수 |

그림은 폰트 호환성을 위해 영어로 표시합니다.

- 가로축: 개방 완료 후 손목 평균 절댓값 관절 속력
- 세로축: 개방 완료 후 팔 평균 절댓값 관절 속력
- 빨간 X: 실제 실패 (`label=0`)
- 파란 원: 실제 성공 (`label=1`)
- 검은 테두리: `prediction != label`인 OOF 오분류 (두 번째 그림)
- `F-000019`: 실패 에피소드 19번, `S-000019`: 성공 에피소드 19번

평균 속력은 정규화 전 원본 특징값입니다. 물체를 잡고 이동하는 구간의 속력이 아닙니다.
축 단위·source·hand·관찰 길이는 현재 코드가 아닌 실행 폴더의 `batch_config.json`에서 읽습니다.
설정 파일을 찾지 못하면 단위·계산 조건을 알 수 없다고 표시합니다.

## 3. 점 이름이 겹칠 때

오분류된 점만 이름 표시:

```bash
.venv/bin/python src/plot_feature_scatter.py --annotate errors
```

이름을 모두 숨기기:

```bash
.venv/bin/python src/plot_feature_scatter.py --annotate none
```

겹친 점은 실제 값 그대로 표시하며 흩뜨리는 보정(jitter)을 하지 않습니다.
점의 정확한 값·경로는 `scatter_points.csv`에서 확인하세요.

## 4. 해석 순서

1. 성공·실패가 같은 위치에 섞이는지 확인합니다. 가까운 값인데 결과가 다른 에피소드의 영상을 비교합니다.
2. 멀리 떨어진 점을 찾습니다. 실제 움직임인지, 개방 탐지·기록 문제인지 조사합니다. 자동으로 이상치라고 단정하거나 제거하지 않습니다.
3. 검은 테두리가 겹치는 영역에 몰리는지 확인합니다. 모델별 그림을 비교할 때는 같은 실행·그룹을 사용하세요.

같은 그룹이면 모델별 점 좌표는 동일하고 오분류 표시가 달라집니다.
D 그룹도 손목·팔 좌표를 그릴 수 있지만 예측에는 개방 시간까지 사용한 결과입니다.
A·B 그룹에는 두 특징이 모두 없으므로 스크립트가 필요한 컬럼 누락을 안내합니다.

이 그림은 Development의 OOF 결과를 조사하는 용도입니다.
고정 Test를 특징·모델 선택에 사용하지 마세요. 경계선은 여러 Fold의 서로 다른 모델을
하나의 모델로 오해하지 않도록 표시하지 않습니다.

# 데이터 저장 구조

원본 CSV와 영상은 데이터셋별로 분리합니다.

```text
data/
├── raw/
│   ├── data1/
│   │   ├── fail/       # episode_000001.csv 등
│   │   ├── success/
│   │   └── video/      # 기존 영상 파일 배치 유지
│   ├── data1_sim/      # data1 실험에 사용하는 공통 열 형식 CSV
│   ├── data2/
│       ├── fail/
│       ├── success/    # episode_000003.csv 등
│       └── video/
│           ├── fail/
│           └── success/
│   └── combine/        # 소스 이름을 붙인 통합 CSV 복사본
├── splits_data1/       # data1 분할 목록
├── splits_data1_sim/   # sim 컬럼 형식으로 변환한 data1 분할 목록
├── splits_data2/       # data2 분할 목록
└── splits_combined/    # data1 변환본과 data2의 통합 분할 목록
```

- data1: CSV 48개·영상 48개. Development 40개, Test 8개.
- data2: CSV 43개·영상 43개. Development 35개, Test 8개.
- 정리 과정에서 원본 내용, 정답 라벨, 기존 분할 구성은 변경하지 않았습니다. 분할 CSV의 경로와 데이터셋을 포함한 ID를 갱신했습니다.
- 같은 에피소드 번호가 있어도 데이터셋을 구별합니다. 예: `data1/fail/episode_000001.csv`.
- `data/raw/` 전체와 `experiment.*.local.json`은 Git에서 제외합니다. 분할 목록과 공유 example 설정은 Git으로 관리합니다.
- 기본 설정은 `data/raw/data1/`, data2 전용 설정은 `data/raw/data2/`를 읽습니다. [data2 사용법](../docs/data2_guide.md)을 참고하세요.
- 기존 결과 파일은 보존합니다. 이전 원본 경로(`data/raw/fail/` 등)는 프로젝트의 특징 로더와 OOF 비교에서 새 위치로 해석합니다. 외부 프로그램에서 직접 CSV를 읽는 경우 새 경로를 사용하세요.

## 관절값 표준편차 저장

프로젝트 루트에서 `.venv/bin/python scripts/joint_std.py`를 실행하면
data1·data2의 에피소드마다 좌우 관절 26개의 자체 기록을 사용해 표준편차를 계산합니다.
CSV에는 에피소드당 한 행과 관절별 표준편차 26열이 들어갑니다. 관절 열 이름은 두 데이터셋의 공통 매핑을 따릅니다.

기본 실행은 `state`와 `action`의 CSV 두 개를 같은 폴더에 저장합니다.
`--source state` 또는 `--source action`으로 한 종류만 저장할 수 있습니다.
기본 계산은 모집단 표준편차(`ddof=0`)이며, `--ddof 1`은 표본 표준편차를 계산합니다.
저장 위치는 `outputs/reports/실행시각/`이며 `--output-dir 경로`로 새 폴더를 지정할 수 있습니다.

## 데모용 data1 CSV

`data/raw/data1_sim/{fail,success}/`에는 data1 관절값·timestamp·ID를
data2의 컬럼 이름과 순서로 재배치한 CSV가 있습니다. 왼손·오른손은 그대로이며
좌우 state/action 모두 엄지 pitch는 `thumb`, yaw는 `thumb_aux`로 연결합니다.
이 연결은 이름과 움직임을 근거로 한 [참고 대응](../docs/data2_guide.md)입니다.
에피소드별 표준편차도 같은 매핑으로 계산하고 공통 관절명 `hand_thumb_p/y`를 사용합니다.

```bash
.venv/bin/python scripts/export_sim_format.py
./run data1 cv
```

변환은 기존 data1 분할의 구성 그대로 복사한 목록을 `data/splits_data1_sim/`에
저장합니다. `data1` 프로필은 이 변환본을 사용하며, 실험 결과는
`outputs/data1/baseline/`에 저장합니다. 로컬 설정이 없는 환경에서는
`experiment.data1.example.json`을 `experiment.data1.local.json`에 복사해 모델과 특징을 선택하세요.
변환본과 data2는 `column_mapping_file`로 같은 `config/sim_column_mapping.json`을
읽습니다. 작업 손·개방 보정·실험 후보는 각 데이터셋의 JSON에서 관리합니다.

## data1·data2 통합 학습

기존 Test를 각각 8개씩 합쳐 고정 Test 16개를 구성합니다. 모델은 두
Development의 75개 에피소드로 학습합니다. CV는 각 데이터셋의 같은 번호
Fold를 합쳐 Train 60개 / Valid 15개로 비교합니다. 기존 단독 평가와
같은 에피소드를 비교할 수 있도록 각 에피소드의 분할 소속을 보존합니다.
통합 분할 목록은 `data/splits_combined/`에 저장되며 입력은
`data/raw/combine/{fail,success}/`의 `data1_episode_000001.csv`,
`data2_episode_000011.csv` 형식 파일입니다. 통합 분할 스크립트는
`splits_data1/`과 `splits_data2/`의 분할 소속을 읽어 복사본 경로로 연결합니다.
data1 복사본의 컬럼 형식은 data1_sim 변환본과 같아야 합니다.

```bash
.venv/bin/python scripts/prepare_combined_split.py
cp -n experiment.example.json experiment.local.json
ALICE_EXPERIMENT_CONFIG=experiment.local.json .venv/bin/python src/train_baseline.py cv
ALICE_EXPERIMENT_CONFIG=experiment.local.json .venv/bin/python src/train_baseline.py test
```

기본 통합 설정은 RBF SVM과 에피소드별 작업 손의 팔·손목 state 통계 28개를 사용합니다.
작업 손은 양손에서 검지·중지·약지·소지의 state 표준편차를 각각 계산하여 평균이 큰 쪽으로 정합니다.
통계 입력 열에는 좌우 대신 `working`을 사용해 에피소드마다 손이 달라도 같은 순서로 학습합니다.
결과는 `outputs/combined_data/baseline/`에 저장됩니다. Test 결과는 전체 지표와
`test_metrics_by_dataset.csv`의 데이터셋별 지표를 함께 확인합니다.
이미 실험 선택에 사용한 Test가 있다면 통합 결과도 기존 기준 비교용으로 해석합니다.

## 결과 폴더

학습 결과는 `outputs/data1/baseline/`, `outputs/data2/baseline/`,
`outputs/combined_data/baseline/`에 저장합니다. 각각의 `analysis/`는
`baseline/`과 같은 단계에 있습니다. 여러 데이터셋을 다루는 보고서는
`outputs/reports/`에서 확인합니다.

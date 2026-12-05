# 데이터 저장 구조

원본 CSV와 영상은 데이터셋별로 분리합니다.

```text
data/
├── raw/
│   ├── data1/
│   │   ├── fail/       # episode_000001.csv 등
│   │   ├── success/
│   │   └── video/      # 기존 영상 파일 배치 유지
│   └── data2/
│       ├── fail/
│       ├── success/    # episode_000003.csv 등
│       └── video/
│           ├── fail/
│           └── success/
├── splits/             # data1 분할 목록
└── splits_data2/       # data2 분할 목록
```

- data1: CSV 48개·영상 48개. Development 40개, Test 8개.
- data2: CSV 43개·영상 43개. Development 35개, Test 8개.
- 정리 과정에서 원본 내용, 정답 라벨, 기존 분할 구성은 변경하지 않았습니다. 분할 CSV의 경로와 데이터셋을 포함한 ID를 갱신했습니다.
- 같은 에피소드 번호가 있어도 데이터셋을 구별합니다. 예: `data1/fail/episode_000001.csv`.
- `data/raw/` 전체와 `experiment.*.local.json`은 Git에서 제외합니다. 분할 목록과 공유 example 설정은 Git으로 관리합니다.
- 기본 설정은 `data/raw/data1/`, data2 전용 설정은 `data/raw/data2/`를 읽습니다. [data2 사용법](../docs/data2_guide.md)을 참고하세요.
- 기존 결과 파일은 보존합니다. 이전 원본 경로(`data/raw/fail/` 등)는 프로젝트의 특징 로더와 OOF 비교에서 새 위치로 해석합니다. 외부 프로그램에서 직접 CSV를 읽는 경우 새 경로를 사용하세요.

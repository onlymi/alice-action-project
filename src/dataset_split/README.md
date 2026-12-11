# 데이터셋 분할

에피소드 단위로 학습·검증·테스트를 분리하고, 재사용 가능한 CSV 목록과 분할 메타데이터를 저장합니다.

| 파일 | 역할 |
|---|---|
| `config.py` | 원본·출력 경로, 난수 시드, Fold 수, 성공·실패 라벨, 예상 에피소드 수, Test 클래스별 개수를 정의합니다. |
| `splitter.py` | 에피소드 수집과 해시 계산, 분할 생성·검사, CSV 목록 저장 및 메타데이터 생성을 담당합니다. `run()`이 전체 과정을 실행합니다. |
| `__main__.py` | `python -m dataset_split`으로 실행하면 `splitter.run()`을 호출합니다. |
| `__init__.py` | 데이터셋 분할 패키지를 설명하는 초기화 파일입니다. |
| `README.md` | 이 폴더의 구성 안내입니다. |

기본 data1 입력은 `data/raw/data1/`, 출력은 `data/splits_data1/`입니다.
출력에는 `test.csv`, `development.csv`, Fold별 `train.csv`·`valid.csv`, `metadata.json`이 포함됩니다.
기존 분할 결과 폴더가 비어 있지 않으면 덮어쓰지 않고 중단합니다.

프로젝트 루트에서 실행합니다.

```sh
PYTHONPATH=src .venv/bin/python -m dataset_split
```

`__pycache__/`가 있다면 Python이 자동 생성한 실행 캐시입니다.

다른 데이터셋은 선택한 실험 JSON의 `dataset` 경로·개수·seed를 사용합니다. data2 분할은 `ALICE_EXPERIMENT_CONFIG=experiment.data2.local.json PYTHONPATH=src .venv/bin/python -m dataset_split`로 생성하며 기본 출력은 `data/splits_data2/`입니다. 이미 분할이 있으면 덮어쓰지 않습니다. [data2 안내](../../docs/data2_guide.md)를 참고하세요.

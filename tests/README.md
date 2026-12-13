# 테스트

| 패키지 | 검증 범위 |
|---|---|
| `feature_tests/` | 특징 계산과 입력 순서, 개방 경계·자동 단계, 손바닥과 엄지, 작업 손 선택 |
| `augmentation_tests/` | 잡음 범위·재현성, 원본 보존, 증강 CSV와 재추출 특징, 원본에서 선택한 작업 손 유지 |
| `training_tests/` | Fold Train 전용 전처리·증강, OOF 원본 여부, 중첩 CV 분할, 저장 모델의 Test 평가와 학습 데이터 중복 검사 |
| `comparison_tests/` | 배치 후보 비교·오류 복구, OOF 변경 비교, 통계 특징 개수와 보고서의 계산 조건 |
| `experiment_tests/` | 실험 설정 검사, 데이터 경로와 에피소드 식별자 |
| `integration_tests/` | 합성 데이터의 분할부터 CV·고정 Test·저장 모델 평가까지, CLI 호환성 |
| `model_tests/` | 분류기 등록·설정, 학습·예측·저장 후 재로딩, K-means 라벨 대응 |
| `robot_tests/` | URDF 관절 사양, CSV 대응과 관절 범위 검사 |
| `visualization_tests/` | 입력 선택, 산점도 페이지 구성, K-means 표시와 결과 파일 |

프로젝트 루트에서 전체를 실행합니다.

```sh
.venv/bin/python -m unittest discover -s tests -v
```

특정 패키지만 실행하려면 Python 모듈 경로를 지정합니다.

```sh
.venv/bin/python -m unittest discover -s tests/training_tests -t . -v
.venv/bin/python -m unittest tests.feature_tests.test_working_hand -v
```

테스트 프로세스는 `fixtures/experiment.json`을 사용합니다. 명령별 설정을 검증하는 테스트는 임시 설정을 따로 지정합니다. 학습과 평가 로직을 검증할 때는 합성 데이터와 임시 결과 폴더를 사용합니다.

정적 타입 검사는 프로젝트 루트에서 실행합니다. `pyproject.toml`이 `src/`, `scripts/`, `tests/`를 검사 대상으로 지정합니다.

```sh
npx --yes pyright@1.1.414
```

# 소스 코드

관절 시계열의 분할, 특징 추출, 모델 학습·비교와 결과 시각화를 역할별 패키지로 구성합니다.

| 패키지·파일 | 역할 |
|---|---|
| `experiment/` | 로컬 JSON 로딩·검사, 프로젝트 기준 경로 |
| `training/cli.py` | cv/test/batch-cv 명령 해석 및 단독 실행 로그 |
| `training/runner.py` | 여러 실행 모드가 공유하는 특징 추출, 데이터 검사, 모델 평가 |
| `training/cv/` | 일반 CV와 Development OOF 지표 저장 |
| `training/test/runner.py` | 현재 실험 설정으로 최종 모델을 학습하고 고정 Test 평가 |
| `training/test/saved_model.py` | 저장 모델로 고정 또는 지정 Test 평가 |
| `training/evaluation.py` | 결과의 평가 데이터와 모델 출처 기록 |
| `training/nested_cv/` | 바깥 Fold 평가, 안쪽 CV 후보 선택, 최종 구성 학습과 중첩 CV 결과 저장 |
| `comparison/config.py` | 로컬 파일에서 선택한 비교 목록 로딩 |
| `comparison/runner.py` | 특징 그룹 × 모델 조합 실행과 결과 집계 |
| `comparison/report.py` | 비교 보고서의 특징 설명·모델 파라미터 표시 |
| `visualization/scatter.py` | 저장된 OOF 데이터의 모든 특징 쌍 비교 PDF·산점도 |
| `visualization/kmeans.py` | 학습된 K-means의 군집 분할·중심·라벨 대응 그림과 상세 파일 저장 |
| [dataset_split/](dataset_split/README.md) | 고정 Test·Development·5-fold 분할 |
| `working_hand/` | state 네 손가락의 변동으로 에피소드별 작업 손 판정 |
| [features/](features/README.md) | 특징 정의·계산 조건·개방 탐지·관절 운동 계산 |
| [models/](models/README.md) | 분류 모델 생성·등록과 단독 모델 선택 |
| [robot/](robot/README.md) | URDF 사양·CSV 관절 대응 |
| [augmentation/](augmentation/README.md) | Train 전용 부드러운 잡음 증강과 미리보기 |
| `train_baseline.py` | 기존 학습 명령 호환용 파일. 실제 구현은 `training` 패키지 |
| `plot_feature_scatter.py` | 기존 산점도 명령 호환용 파일 |

## 실행

의존성과 패키지를 설치한 환경에서 권장하는 명령입니다.

```bash
.venv/bin/python -m pip install --no-build-isolation -e .
.venv/bin/python -m training cv
.venv/bin/python -m training batch-cv
.venv/bin/python -m training test
.venv/bin/python -m visualization.scatter
```

설치 시 생성되는 `.venv/bin/alice-train`, `.venv/bin/alice-scatter`도 같은 진입점을 사용합니다.
기존 `.venv/bin/python src/train_baseline.py cv`와 `src/plot_feature_scatter.py` 명령도 그대로 지원합니다.
패키지 하위 파일을 `python src/training/cli.py`처럼 직접 실행하지 말고 `-m`을 사용하세요.

실험 설정은 프로젝트 루트의 `experiment.local.json`에서 변경합니다.
[로컬 설정 사용법](../docs/experiment_guide.md)을 참고하세요.
단독 모델·특징은 필수 선택이며, batch는 독립된 비교 목록을 사용합니다.
프로젝트 경로는 `experiment/paths.py`에서 결정하여 실행 위치에 따라 바뀌지 않습니다.
결과 저장 경로와 학습 방식은 기존과 같습니다.

## train_baseline.py 이름

학습 코드가 baseline 하나를 넘어 여러 모델의 CV·최종 평가·일괄 비교를 담당하므로,
실제 구현 이름은 `training`이 더 명확합니다. 기존 파일은 사용 중인 명령과 문서를 위해
짧은 호환 진입점으로 유지합니다. 새 실행에는 `python -m training`을 권장합니다.

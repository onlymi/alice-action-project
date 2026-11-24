# 소스 코드

관절 시계열 데이터의 분할, 특징 추출, 성공·실패 분류 실험을 담당합니다.

| 파일·폴더 | 역할 |
|---|---|
| `train_baseline.py` | 분할 CSV를 읽고 특징을 추출한 뒤 StandardScaler와 선택한 분류 모델로 교차검증 또는 최종 테스트를 실행합니다. 특징표·예측·평가 지표·모델·설정·로그를 저장합니다. |
| [dataset_split/](dataset_split/README.md) | 원본 에피소드를 고정 Test와 Development 및 5개 교차검증 Fold로 나눕니다. |
| [models/](models/README.md) | LDA·Linear SVM·Nu-SVM·RBF SVM·결정트리·KNN·K-means 기반 분류기 생성과 선택·등록을 담당합니다. |
| [robot/](robot/README.md) | URDF 관절 사양과 CSV 관절 대응, 범위 검사 및 명시적 끝점 개방 기준을 제공합니다. |
| [features/](features/README.md) | 에피소드의 개방 이벤트와 관절 움직임에서 숫자 특징을 계산합니다. |
| [data_augmentation/](data_augmentation/README.md) | 데이터 증강 설계 문서와 향후 구현용 파일을 보관합니다. 현재 증강 코드는 미구현입니다. |
| `README.md` | 소스 폴더의 구성 안내입니다. |

프로젝트 루트에서 실행합니다.

```sh
.venv/bin/python src/train_baseline.py cv
.venv/bin/python src/train_baseline.py test
```

`cv`는 Development 교차검증, `test`는 Development 전체 학습 후 고정 Test 평가입니다.
실험 결과는 `outputs/baseline/{특징 모드}/{특징 수}_features/{모델명}/{cv 또는 test}_실행시각/`에 저장됩니다.
예를 들어 동작 특징 2개는 `custom/2_features/`, 통계 특징은 `statistics/104_features/` 아래에 저장됩니다.

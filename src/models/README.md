# 분류 모델 패키지

단독 실행의 기본 모델은 없습니다. `experiment.local.json`의 `model.name` 또는 `--model`로 선택하세요. 모델이 없거나 빈 이름이면 학습 전에 안내 후 종료합니다. 아래 Python 설정 예시는 모델 생성 형식 설명이며 일상적인 설정 변경은 로컬 JSON을 사용하세요.

> 실험 설정은 이제 Git에서 제외되는 `experiment.local.json`에서 변경할 수 있습니다. [로컬 실험 설정 사용법](../../docs/experiment_guide.md)을 먼저 참고하세요. 아래 코드 config 설명은 로컬 파일에서 생략한 항목의 기본값에 해당합니다.

모델 선택·생성을 학습 코드에서 분리합니다. 모든 모델은 `StandardScaler → 분류기` 파이프라인을 반환합니다.
정규화와 분류기는 각 Fold의 Train에서만 학습하며 Valid·Test에는 학습된 변환만 적용합니다.

## 군집 기반 분류 모델

개인 실험 JSON의 `model`에서 `kmeans`, `gmm`, `hierarchical` 중 하나를 선택합니다.
예를 들어 GMM은 `"model": {"name": "gmm", "parameters": {"n_clusters": 2, "random_state": 42}}`입니다.
계층적 군집은 `"model": {"name": "hierarchical", "parameters": {"n_clusters": 2}}`로 선택합니다.
프로젝트 루트에서 `./run data2 cv` 또는 `./run data2 test`를 실행하면 선택한 하나만 사용합니다.

세 모델은 Train 군집의 다수 라벨을 사용합니다. 동률이나 빈 군집은 Train 전체 다수 라벨을 우선합니다.
GMM은 새 입력의 군집을 예측합니다. Ward 계층적 군집은 새 입력을 표준화된 Train 공간에서
가장 가까운 학습 샘플의 군집에 배정합니다. 계층적 군집의 원래 병합 트리를 새 입력으로 다시 만들지는 않습니다.
GMM 기본 설정은 full 공분산과 `n_init=10`이며, `n_clusters`와 `random_state`를 지정할 수 있습니다.
계층적 군집은 Ward 연결이며 `n_clusters`를 지정할 수 있습니다.
`src/cluster_features.py`는 별도 비지도 탐색 명령입니다. JSON의 모델 이름 하나를 선택하며,
군집 수와 seed는 이 명령의 `--n-clusters`, `--seed`를 사용합니다.

## 파일별 역할

| 파일 | 역할 |
|---|---|
| `config.py` | `MODEL_CONFIG`에서 모델 이름과 파라미터를 선택합니다. `ModelConfig`가 설정 구조입니다. |
| `classification/` | LDA, KNN, SVM, 결정트리, 로지스틱 회귀, 랜덤 포레스트, Extra Trees, Gaussian NB, Gradient Boosting 및 RIPPER 구현입니다. |
| `clustering/kmeans.py` | K-means 군집 중심과 Train 라벨 대응을 학습하는 분류 어댑터입니다. |
| `clustering/gmm.py` | GMM 생성과 군집 학습·예측을 담당합니다. |
| `clustering/hierarchical.py` | Ward 군집 생성과 최근접 Train 샘플을 통한 새 입력 배정을 담당합니다. |
| `clustering/common.py` | 군집별 Train 라벨 대응과 비지도 특징 군집화를 담당합니다. |
| 루트 `ripper.py` | 이전 모듈 경로로 저장된 모델을 읽기 위한 호환 경로입니다. |
| `registry.py` | 이름과 생성 함수를 등록하고, 공통 파이프라인과 모델 설정 기록을 생성합니다. |
| `__init__.py` | 외부에서 사용할 설정·생성·등록 함수를 제공합니다. |
| `README.md` | 모델 의미, 실행 및 확장 방법을 설명합니다. |

## 지원 모델

| 모델 이름 | 구현 | 의미와 기본 설정 |
|---|---|---|
| `lda` | LinearDiscriminantAnalysis | 클래스 분포를 이용한 선형 판별. `solver="lsqr"`, `shrinkage="auto"` |
| `linear_svm` | LinearSVC | 선형 경계의 SVM. `C=1`, `dual="auto"`, `max_iter=20000`, `random_state=42` |
| `nu_svm` | NuSVC | ν-SVM. 기본 `nu=0.5`, `kernel="rbf"`, `gamma="scale"`, `random_state=42` |
| `rbf_svm` | SVC | RBF 커널 C-SVM. `C=1`, `gamma="scale"`, `random_state=42` |
| `decision_tree` | DecisionTreeClassifier | 조건 분기 기반 분류. `max_depth=3`, `min_samples_leaf=2`, `criterion="gini"`, `random_state=42` |
| `logistic_regression` | LogisticRegression | 로지스틱 회귀. `max_iter=1000` |
| `random_forest` | RandomForestClassifier | 랜덤 포레스트. `random_state=42` |
| `extra_trees` | ExtraTreesClassifier | 무작위 분할을 사용하는 트리 앙상블. `random_state=42` |
| `gaussian_nb` | GaussianNB | 가우시안 나이브 베이즈 |
| `gradient_boosting` | GradientBoostingClassifier | 트리를 순차적으로 학습하는 그래디언트 부스팅. `random_state=42` |
| `kmeans`, `gmm`, `hierarchical` | 군집 기반 분류기 | Train 군집의 다수 라벨로 분류합니다. |
| `ripper` | RipperClassifier | wittgenstein RIPPER 규칙 기반 이진 분류. 기본 `pos_class=0`으로 실패를 설명하는 규칙을 학습합니다. |

위 모델 키는 단독 실행의 `--model`과 배치 설정의 `batch.models.<별칭>.name`에서 사용할 수 있습니다.
가령 배치에서 랜덤 포레스트를 비교하려면 `batch.models`에 아래 항목을 추가합니다.

```json
"random_forest": {"name": "random_forest", "parameters": {"n_estimators": 100}}
```

## RIPPER 실행

특징을 선택한 뒤 기본 파라미터로 단독 CV를 실행할 수 있습니다.

```sh
.venv/bin/python src/train_baseline.py cv --model ripper
```

파라미터를 바꾸려면 `experiment.local.json`의 `model`에 아래 값을 넣고 `--model`을 생략해 `cv`를 실행합니다.

```json
{
  "name": "ripper",
  "parameters": {"pos_class": 0, "k": 2, "n_discretize_bins": 10, "random_state": 42}
}
```

RIPPER는 다른 분류기와 같은 StandardScaler 파이프라인을 사용합니다.
수치 구간과 규칙은 각 Fold의 Train에서 학습합니다. 기본값은 `k=2`, `n_discretize_bins=10`, `random_state=42`입니다.
배치에서는 `"ripper": {"name": "ripper", "parameters": {}}`를 추가하세요.

## 로지스틱 회귀의 L1과 Elastic Net 비교

`experiment.local.json`의 `batch.models`에 다음 두 항목을 넣고 `.venv/bin/python src/train_baseline.py batch-cv`를 실행합니다.

```json
{
  "logistic_l1": {"name": "logistic_regression", "parameters": {"solver": "saga", "l1_ratio": 1.0, "C": 1.0, "max_iter": 5000, "random_state": 42}},
  "logistic_elastic_net": {"name": "logistic_regression", "parameters": {"solver": "saga", "l1_ratio": 0.5, "C": 1.0, "max_iter": 5000, "random_state": 42}}
}
```

단독 CV에서는 원하는 항목의 값 객체를 최상위 `model`에 넣고 `.venv/bin/python src/train_baseline.py cv`를 실행합니다.

## SVM 파라미터

요청한 `v-svm`은 그리스 문자 ν를 사용하는 Nu-SVM으로 해석했습니다.
Nu-SVM도 RBF 커널을 사용하지만 C-SVM과 목적함수의 매개변수화가 다릅니다.
`nu`는 학습 오차 비율의 상한과 서포트 벡터 비율의 하한에 관련된 제약 파라미터이며
Test 오류율의 보장이 아닙니다. 이진 분류에서 가능한 nu는 클래스 수에 제한됩니다.
각 Train의 클래스 수가 n0, n1일 때 `nu ≤ 2×min(n0,n1)/(n0+n1)` 조건을 고려해야 합니다.
불가능한 nu를 지정하면 학습 라이브러리의 오류를 로그에 남깁니다. 자동으로 nu를 바꾸지 않습니다.

`C`가 클수록 오분류에 대한 페널티가 커집니다. `gamma`는 RBF의 영향 범위를 조절하며
`"scale"`은 해당 Train의 정규화된 입력으로 계산됩니다. 현재는 자동 파라미터 탐색을 하지 않습니다.
예측 출력은 성공·실패 라벨이며 확률 보정은 추가하지 않았습니다.

## KNN과 K-means

| 모델 이름 | 구현 | 기본 설정 |
|---|---|---|
| `knn` | KNeighborsClassifier | `n_neighbors=5`, `weights="uniform"`, `metric="minkowski"`, `p=2`(유클리드 거리) |
| `kmeans` | KMeansClassifier + KMeans | `n_clusters=2`, `n_init=10`, `max_iter=300`, `tol=1e-4`, `random_state=42` |

KNN은 정규화된 특징 공간에서 가까운 Train 표본 k개의 라벨로 예측합니다.
`n_neighbors`는 각 Fold의 Train 표본 수보다 클 수 없습니다.
`weights="distance"`로 가까운 표본의 투표 비중을 키울 수 있습니다.

K-means는 원래 비지도 군집화입니다. 이 프로젝트의 `kmeans`는 Train 특징으로 군집을 만들고
각 군집에 속한 Train 표본의 다수 라벨을 연결하는 **분류용 어댑터**입니다.
군집 번호 0·1을 실패·성공으로 직접 해석하지 않습니다.
Valid·Test 라벨로 군집 대응을 바꾸지 않고, 예측 시 이미 학습한 중심과 대응표만 사용합니다.
따라서 전체 파이프라인은 라벨을 이용한 군집→클래스 대응 단계를 포함하며 순수 비지도 평가가 아닙니다.
빈 군집은 Train 전체 다수 라벨을 사용합니다. 군집 내 동률은 전체 다수 라벨을 우선하고,
그것이 동률 후보에 없으면 정렬된 첫 라벨을 선택합니다. 전체 동률도 정렬 순서로 처리합니다.
`n_clusters`는 클래스 수와 달라도 되지만 Train 표본 수를 초과할 수 없습니다.
두 군집 모두 같은 다수 라벨로 연결될 수 있습니다.

## 변수로 모델 선택

`src/models/config.py`만 수정합니다. 특징 선택은 기존 `src/features/config.py`에서 합니다.

```python
MODEL_CONFIG = ModelConfig(
    name="rbf_svm",
    parameters={"C": 1.0, "gamma": "scale"},
)
```

```sh
.venv/bin/python src/train_baseline.py cv
```

기본 파라미터로 모델만 빠르게 바꾸려면 CLI 옵션을 사용합니다.
`--model`을 지정하면 설정 파일의 이름과 파라미터 대신 해당 모델의 기본값을 사용합니다.

```sh
.venv/bin/python src/train_baseline.py cv --model lda
.venv/bin/python src/train_baseline.py cv --model linear_svm
.venv/bin/python src/train_baseline.py cv --model nu_svm
.venv/bin/python src/train_baseline.py cv --model rbf_svm
.venv/bin/python src/train_baseline.py cv --model decision_tree
.venv/bin/python src/train_baseline.py cv --model knn
.venv/bin/python src/train_baseline.py cv --model kmeans
```

모델·특징·파라미터 구성을 정한 뒤 최종 고정 Test를 평가할 수 있습니다.

```sh
.venv/bin/python src/train_baseline.py test --model rbf_svm
```

최종 평가는 Development 전체로 학습하고 Test를 예측합니다. 모델 선택에는 CV를 사용합니다.
Nu-SVM 파라미터 예시는 `parameters={"nu": 0.3, "gamma": "scale"}`입니다.

## 결과와 저장 모델

```text
outputs/data1/baseline/custom/2_features/
├── lda/cv_실행시각/
├── linear_svm/cv_실행시각/
├── nu_svm/cv_실행시각/
├── rbf_svm/cv_실행시각/
├── decision_tree/cv_실행시각/
├── knn/cv_실행시각/
└── kmeans/cv_실행시각/
```

특징 수별 폴더 아래 모델 이름을 추가했습니다. 기존 결과는 이동하지 않습니다.
통계 모드도 같은 구조로 `statistics/104_features/모델명/`에 저장됩니다.
각 실행의 `model_config.json`에는 이름, 요청 파라미터, 기본값을 포함한 실제 파라미터,
분류기 클래스와 scikit-learn 버전이 저장됩니다. 로그와 파일명은 LDA에 고정되지 않습니다.

`test` 실행에서 저장하는 `model.joblib`에는 기존 모델·특징 설정과 새 모델 설정이 함께 포함됩니다.
모델 객체에 StandardScaler가 포함되므로 예측 전에 따로 정규화하지 않습니다.

```python
import joblib

saved = joblib.load("실제_결과_폴더/model.joblib")
# X의 각 행은 새 에피소드, 컬럼 순서는 saved["feature_names"]와 동일해야 합니다.
prediction = saved["model"].predict(X)
```

## 모델 추가

1. 새 모델 파일에 `**parameters`를 받고 scikit-learn 분류기를 반환하는 생성 함수를 작성합니다.
2. `registry.py`에서 함수를 import하고 `register_model()`에 등록합니다.
3. 이후에는 `MODEL_CONFIG.name` 또는 `--model` 값만 바꾸면 기존 CV·Test 코드를 사용합니다.

예를 들어 로지스틱 회귀를 추가한다면:

```python
# 새 파일 logistic.py
from sklearn.linear_model import LogisticRegression


def create_logistic(**parameters):
    return LogisticRegression(**{"max_iter": 5000, "random_state": 42, **parameters})

# registry.py에 추가
from .logistic import create_logistic
register_model("logistic", create_logistic, "로지스틱 회귀")
```

생성 함수에는 정규화기를 넣지 않습니다. 공통 파이프라인이 추가합니다.
모델 이름은 경로에도 쓰이므로 영문 소문자·숫자·밑줄만 허용합니다.
설정 파라미터는 JSON으로 저장 가능한 값을 사용합니다.

검증: `.venv/bin/python -m unittest discover -s tests -v`
`__pycache__/`는 Python 자동 생성 캐시입니다.

## 결정트리 설정 예시

```python
MODEL_CONFIG = ModelConfig(
    name="decision_tree",
    parameters={"max_depth": 3, "min_samples_leaf": 2},
)
```

`max_depth`는 트리의 최대 깊이, `min_samples_leaf`는 말단 노드의 최소 학습 표본 수입니다.
기본값은 이번 작업에서 검증 정확도를 탐색해 고른 값이 아닌 초기 설정입니다.
`max_depth=None`으로 깊이 제한을 해제할 수도 있습니다.
결정트리는 정규화가 필수는 아니지만 모델 간 실행 인터페이스를 통일하기 위해 공통 StandardScaler 파이프라인을 사용합니다.

## 옵션 없이 KNN 또는 K-means 실행

`src/models/config.py`에서 아래 중 원하는 설정을 지정합니다.

```python
MODEL_CONFIG = ModelConfig(
    name="knn",
    parameters={"n_neighbors": 5, "weights": "uniform"},
)
```

```python
MODEL_CONFIG = ModelConfig(
    name="kmeans",
    parameters={"n_clusters": 2, "n_init": 10, "random_state": 42},
)
```

이후 `.venv/bin/python src/train_baseline.py cv`로 실행하면 됩니다.
다른 모델로 바꿀 때 `parameters={}`로 두면 선택한 모델의 기본값을 사용합니다.
이전 모델 전용 파라미터를 남기면 설정 오류가 발생합니다.

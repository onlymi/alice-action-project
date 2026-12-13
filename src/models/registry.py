"""등록된 모델을 같은 StandardScaler 파이프라인으로 생성합니다."""
from dataclasses import dataclass
import math
from typing import Callable

from sklearn.base import BaseEstimator, is_classifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import ModelConfig, require_model_config
from .classification.lda import create_lda
from .classification.knn import create_knn
from .clustering.kmeans import create_kmeans
from .clustering import create_gmm, create_hierarchical
from .classification.ripper import RipperClassifier
from .classification.svm import create_linear_svm, create_nu_svm, create_rbf_svm
from .classification.tree import create_decision_tree
from .classification.logistic_regression import create_logistic_regression
from .classification.random_forest import create_random_forest
from .classification.extra_trees import create_extra_trees
from .classification.gaussian_nb import create_gaussian_nb
from .classification.gradient_boosting import create_gradient_boosting


@dataclass(frozen=True)
class ModelDefinition:
    factory: Callable[..., BaseEstimator]
    description: str


_REGISTRY: dict[str, ModelDefinition] = {}


def register_model(name: str, factory: Callable[..., BaseEstimator], description: str) -> None:
    """이름과 생성 함수를 등록하면 기존 CV·Test 코드에서 사용할 수 있습니다."""
    if not name or any(c not in 'abcdefghijklmnopqrstuvwxyz0123456789_' for c in name):
        raise ValueError("모델 이름은 영문 소문자·숫자·밑줄만 사용할 수 있습니다.")
    if name in _REGISTRY:
        raise ValueError(f"이미 등록된 모델입니다: {name}")
    _REGISTRY[name] = ModelDefinition(factory, description)


def available_models() -> tuple[str, ...]:
    return tuple(_REGISTRY)


def _model_parameters(parameters: dict) -> dict:
    """JSON의 문자열 클래스 키를 정수 라벨로 변환하고 원본 설정은 보존합니다."""
    result = dict(parameters)
    weights = result.get('class_weight')
    if isinstance(weights, dict):
        converted = {}
        for label, weight in weights.items():
            if isinstance(label, str):
                try:
                    label = int(label)
                except ValueError as exc:
                    raise ValueError('class_weight의 클래스 키는 정수 라벨이어야 합니다 (실패 0, 성공 1).') from exc
            if type(label) is not int or label in converted:
                raise ValueError('class_weight의 클래스 키는 중복 없는 정수 라벨이어야 합니다.')
            if type(weight) not in (int, float) or not math.isfinite(weight) or weight <= 0:
                raise ValueError('class_weight의 가중치는 0보다 큰 유한한 숫자여야 합니다.')
            converted[label] = weight
        result['class_weight'] = converted
    return result


def create_model(config: ModelConfig | None) -> Pipeline:
    """호출할 때마다 독립적인 정규화기와 분류기를 반환합니다."""
    config = require_model_config(config)
    if config.name not in _REGISTRY:
        raise ValueError(f"알 수 없는 모델: {config.name}. 선택 가능: {', '.join(available_models())}")
    try:
        estimator = _REGISTRY[config.name].factory(**_model_parameters(config.parameters))
    except TypeError as exc:
        raise ValueError(f"{config.name}: 모델 파라미터를 확인하세요: {exc}") from exc
    if not is_classifier(estimator):
        raise ValueError(f"{config.name}: scikit-learn 분류기를 반환해야 합니다.")
    return Pipeline([("scaler", StandardScaler()), ("classifier", estimator)])


def model_metadata(config: ModelConfig | None) -> dict:
    """요청한 값뿐 아니라 기본값을 포함한 실제 모델 설정도 기록합니다."""
    import sklearn

    config = require_model_config(config)
    model = create_model(config)
    return {
        "name": config.name,
        "description": _REGISTRY[config.name].description,
        "requested_parameters": dict(config.parameters),
        "estimator_class": type(model.named_steps['classifier']).__name__,
        "resolved_parameters": model.named_steps['classifier'].get_params(deep=False),
        "preprocessing": "StandardScaler",
        "sklearn_version": sklearn.__version__,
    }


register_model("lda", create_lda, "LDA 선형 판별 분석")
register_model("linear_svm", create_linear_svm, "Linear SVM (LinearSVC)")
register_model("nu_svm", create_nu_svm, "ν-SVM (NuSVC, 기본 RBF 커널)")
register_model("rbf_svm", create_rbf_svm, "RBF 커널 C-SVM (SVC)")
register_model("decision_tree", create_decision_tree, "결정트리 (DecisionTreeClassifier)")

register_model("knn", create_knn, "KNN 최근접 이웃 분류")
register_model("kmeans", create_kmeans, "K-means 군집 + Train 다수 라벨 분류")
register_model("gmm", create_gmm, "GMM 군집 + Train 다수 라벨 분류")
register_model("hierarchical", create_hierarchical, "Ward 계층적 군집 + Train 다수 라벨 분류")
register_model("logistic_regression", create_logistic_regression, "Logistic Regression")
register_model("random_forest", create_random_forest, "Random Forest")
register_model("extra_trees", create_extra_trees, "Extra Trees")
register_model("gaussian_nb", create_gaussian_nb, "Gaussian Naive Bayes")
register_model("gradient_boosting", create_gradient_boosting, "Gradient Boosting")
register_model("ripper", RipperClassifier, "RIPPER 규칙 기반 이진 분류")

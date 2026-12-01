"""scikit-learn의 SVM 구현을 공통 실험 인터페이스에 연결합니다."""
from sklearn.svm import LinearSVC, NuSVC, SVC


def create_linear_svm(**parameters):
    """선형 결정 경계. C로 오분류 허용과 마진 사이 균형을 조절합니다."""
    return LinearSVC(**{
        "C": 1.0, "dual": "auto", "max_iter": 20000,
        "random_state": 42, **parameters,
    })


def create_nu_svm(**parameters):
    """ν-SVM. 기본 RBF 커널이며 nu로 제약을 조절합니다."""
    return NuSVC(**{
        "nu": 0.5, "kernel": "rbf", "gamma": "scale",
        "random_state": 42, **parameters,
    })


def create_rbf_svm(**parameters):
    """RBF 커널 C-SVM. C와 gamma로 비선형 결정 경계를 조절합니다."""
    if parameters.get("kernel", "rbf") != "rbf":
        raise ValueError('rbf_svm의 kernel은 "rbf"여야 합니다.')
    return SVC(**{
        "C": 1.0, "kernel": "rbf", "gamma": "scale",
        "random_state": 42, **parameters,
    })

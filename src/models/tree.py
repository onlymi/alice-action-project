"""특징값을 조건으로 분기하는 결정트리 분류기."""
from sklearn.tree import DecisionTreeClassifier


def create_decision_tree(**parameters):
    """소규모 데이터용 초기 설정입니다. 깊이와 리프 크기는 파라미터로 변경할 수 있습니다."""
    return DecisionTreeClassifier(**{
        "criterion": "gini",
        "max_depth": 3,
        "min_samples_leaf": 2,
        "ccp_alpha": 0.01,
        "random_state": 42,
        **parameters,
    })

"""GradientBoostingClassifier 모델을 생성합니다."""

from sklearn.ensemble import GradientBoostingClassifier


def create_gradient_boosting(**parameters):
    return GradientBoostingClassifier(**{"random_state": 42, **parameters})

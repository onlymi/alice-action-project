"""LogisticRegression 모델을 생성합니다."""

from sklearn.linear_model import LogisticRegression


def create_logistic_regression(**parameters):
    return LogisticRegression(**{"max_iter": 1000, **parameters})

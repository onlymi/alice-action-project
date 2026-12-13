"""RandomForestClassifier 모델을 생성합니다."""

from sklearn.ensemble import RandomForestClassifier


def create_random_forest(**parameters):
    return RandomForestClassifier(**{"random_state": 42, **parameters})

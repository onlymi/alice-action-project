"""ExtraTreesClassifier 모델을 생성합니다."""

from sklearn.ensemble import ExtraTreesClassifier


def create_extra_trees(**parameters):
    return ExtraTreesClassifier(**{"random_state": 42, **parameters})

"""wittgenstein의 이진 RIPPER를 sklearn 파이프라인에 연결합니다."""

import numpy as np
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import check_classification_targets
from sklearn.utils import validation
from sklearn.utils.validation import check_is_fitted
from wittgenstein import RIPPER

# 일부 편집기 스텁이 최신 sklearn의 공개 입력 검사 함수를 아직 선언하지 않습니다.
validate_data = getattr(validation, "validate_data")


class RipperClassifier(ClassifierMixin, BaseEstimator):
    def __init__(
        self, k=2, dl_allowance=64, prune_size=0.33, n_discretize_bins=10,
        max_rules=None, min_rule_samples=None, min_ruleset_samples=None,
        max_rule_conds=None, max_total_conds=None, alpha=1.0, random_state=42,
        verbosity=0, pos_class=0,
    ):
        self.k = k
        self.dl_allowance = dl_allowance
        self.prune_size = prune_size
        self.n_discretize_bins = n_discretize_bins
        self.max_rules = max_rules
        self.min_rule_samples = min_rule_samples
        self.min_ruleset_samples = min_ruleset_samples
        self.max_rule_conds = max_rule_conds
        self.max_total_conds = max_total_conds
        self.alpha = alpha
        self.random_state = random_state
        self.verbosity = verbosity
        self.pos_class = pos_class

    def fit(self, X, y):
        X, y = validate_data(self, X, y)
        check_classification_targets(y)
        classes = np.unique(y)
        if len(classes) != 2 or self.pos_class not in classes:
            raise ValueError("RIPPER는 두 클래스와 학습 라벨에 포함된 pos_class가 필요합니다.")

        parameters = self.get_params(deep=False)
        parameters.pop("pos_class")
        estimator = RIPPER(**parameters)
        estimator.fit(X, y, pos_class=self.pos_class)
        self.classes_ = classes
        self.positive_class_ = self.pos_class
        self.negative_class_ = classes[classes != self.pos_class][0]
        self.estimator_ = estimator
        return self

    def predict(self, X):
        check_is_fitted(self, "estimator_")
        X = validate_data(self, X, reset=False)
        # upstream 예측은 클래스 번호 대신 규칙에 일치했는지를 반환합니다.
        matches = np.asarray(self.estimator_.predict(X), dtype=bool)
        return np.where(matches, self.positive_class_, self.negative_class_)

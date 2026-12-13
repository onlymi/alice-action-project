"""비지도 탐색용 군집 번호를 같은 표준화 특징 공간에서 계산합니다."""
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.utils.validation import check_array
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.utils.multiclass import check_classification_targets
from sklearn.utils.validation import check_is_fitted, check_X_y

from .kmeans import create_kmeans_estimator
from .gmm import create_estimator as create_gmm_estimator
from .hierarchical import create_estimator as create_hierarchical_estimator
from . import gmm, hierarchical


def cluster_features(X, *, method: str, n_clusters: int, seed: int = 42) -> dict[str, np.ndarray]:
    values = check_array(X, dtype=float, ensure_min_samples=2)
    if not 2 <= n_clusters <= len(values):
        raise ValueError("군집 수는 2 이상, 입력 행 수 이하여야 합니다.")
    standardized = StandardScaler().fit_transform(values)
    if len(np.unique(standardized, axis=0)) < n_clusters:
        raise ValueError("서로 다른 특징 벡터 수가 요청된 군집 수보다 적습니다.")
    if method == "kmeans":
        estimator = create_kmeans_estimator(n_clusters=n_clusters, random_state=seed)
    elif method == "gmm":
        estimator = create_gmm_estimator(n_clusters=n_clusters, random_state=seed)
    elif method == "hierarchical":
        estimator = create_hierarchical_estimator(n_clusters=n_clusters)
    else:
        raise ValueError(f"지원하지 않는 군집 방식: {method}")
    return {method: estimator.fit_predict(standardized)}


class ClusterClassifier(ClassifierMixin, BaseEstimator):
    """Train 군집별 다수 클래스를 사용하여 새 입력을 분류합니다."""

    def __init__(self, method="gmm", n_clusters=2, random_state=42):
        self.method = method
        self.n_clusters = n_clusters
        self.random_state = random_state

    def fit(self, X, y):
        X, y = check_X_y(X, y)
        check_classification_targets(y)
        if type(self.n_clusters) is not int or not 2 <= self.n_clusters <= len(X):
            raise ValueError("n_clusters는 2 이상이고 학습 행 수 이하여야 합니다.")
        if len(np.unique(X, axis=0)) < self.n_clusters:
            raise ValueError("서로 다른 학습 벡터 수가 군집 수보다 적습니다.")
        self.n_features_in_ = X.shape[1]
        self.classes_, encoded = np.unique(y, return_inverse=True)
        if self.method == "gmm":
            clusters = gmm.fit_classifier(self, X)
        elif self.method == "hierarchical":
            clusters = hierarchical.fit_classifier(self, X)
        else:
            raise ValueError(f"지원하지 않는 군집 방식: {self.method}")
        global_majority = int(np.bincount(encoded, minlength=len(self.classes_)).argmax())
        self.cluster_class_counts_ = np.zeros((self.n_clusters, len(self.classes_)), dtype=int)
        self.cluster_classes_ = np.empty(self.n_clusters, dtype=self.classes_.dtype)
        for cluster in range(self.n_clusters):
            counts = np.bincount(encoded[clusters == cluster], minlength=len(self.classes_))
            self.cluster_class_counts_[cluster] = counts
            tied = np.flatnonzero(counts == counts.max())
            winner = global_majority if not counts.sum() or global_majority in tied else int(tied[0])
            self.cluster_classes_[cluster] = self.classes_[winner]
        return self

    def predict(self, X):
        check_is_fitted(self, ["clusterer_", "cluster_classes_"])
        X = check_array(X)
        if X.shape[1] != self.n_features_in_:
            raise ValueError("예측 특징 수가 학습 특징 수와 다릅니다.")
        if self.method == "gmm":
            clusters = gmm.predict_clusters(self, X)
        else:
            clusters = hierarchical.predict_clusters(self, X)
        return self.cluster_classes_[clusters]

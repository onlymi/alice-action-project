"""Gaussian Mixture 기반 군집과 분류기 생성."""
from sklearn.mixture import GaussianMixture


def create_estimator(n_clusters=2, random_state=42):
    return GaussianMixture(n_components=n_clusters, n_init=10, random_state=random_state)


def fit_classifier(classifier, X):
    classifier.clusterer_ = create_estimator(classifier.n_clusters, classifier.random_state)
    return classifier.clusterer_.fit_predict(X)


def predict_clusters(classifier, X):
    return classifier.clusterer_.predict(X)


def create_gmm(n_clusters=2, random_state=42):
    from .common import ClusterClassifier
    return ClusterClassifier(method="gmm", n_clusters=n_clusters, random_state=random_state)

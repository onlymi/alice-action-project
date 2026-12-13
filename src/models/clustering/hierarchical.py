"""Ward 계층적 군집과 분류기 생성."""
from sklearn.cluster import AgglomerativeClustering
from sklearn.neighbors import NearestNeighbors


def create_estimator(n_clusters=2):
    return AgglomerativeClustering(n_clusters=n_clusters, linkage="ward")


def fit_classifier(classifier, X):
    classifier.clusterer_ = create_estimator(classifier.n_clusters)
    clusters = classifier.clusterer_.fit_predict(X)
    classifier.neighbors_ = NearestNeighbors(n_neighbors=1).fit(X)
    classifier.training_clusters_ = clusters
    return clusters


def predict_clusters(classifier, X):
    indices = classifier.neighbors_.kneighbors(X, return_distance=False)[:, 0]
    return classifier.training_clusters_[indices]


def create_hierarchical(n_clusters=2):
    from .common import ClusterClassifier
    return ClusterClassifier(method="hierarchical", n_clusters=n_clusters)

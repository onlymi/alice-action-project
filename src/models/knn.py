"""가까운 학습 표본의 라벨을 이용하는 KNN 분류기."""
from sklearn.neighbors import KNeighborsClassifier


def create_knn(**parameters):
    return KNeighborsClassifier(**{
        "n_neighbors": 5,
        "weights": "uniform",
        "metric": "minkowski",
        "p": 2,
        **parameters,
    })

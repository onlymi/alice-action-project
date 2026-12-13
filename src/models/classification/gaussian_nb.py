"""GaussianNB 모델을 생성합니다."""

from sklearn.naive_bayes import GaussianNB


def create_gaussian_nb(**parameters):
    return GaussianNB(**parameters)

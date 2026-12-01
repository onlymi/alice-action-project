"""기존 LDA: 공분산 축소 추정을 사용하는 선형 판별 분석."""
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis


def create_lda(**parameters):
    return LinearDiscriminantAnalysis(**{
        "solver": "lsqr", "shrinkage": "auto", **parameters,
    })

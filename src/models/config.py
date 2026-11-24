"""실험에서 사용할 모델 이름과 하이퍼파라미터를 설정합니다."""
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ModelConfig:
    name: str = "lda"
    parameters: dict[str, Any] = field(default_factory=dict)


# lda / linear_svm / nu_svm / rbf_svm / decision_tree 중 선택합니다.
# 비어 있는 parameters에는 해당 모델의 기본값이 적용됩니다.
MODEL_CONFIG = ModelConfig(
    name="decision_tree",
    parameters={
        "max_depth": 3,          # 트리의 최대 깊이
        "min_samples_leaf": 2,   # 말단 그룹의 최소 학습 표본 수
        "ccp_alpha": 0.0,        # 비용 복잡도 가지치기 비활성
    },
)

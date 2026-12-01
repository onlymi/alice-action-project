"""실험에서 사용할 모델 이름과 하이퍼파라미터를 설정합니다."""
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ModelConfig:
    name: str
    parameters: dict[str, Any] = field(default_factory=dict)


# 기본 모델은 없습니다. 로컬 파일 또는 --model로 명시적으로 선택합니다.
from experiment.settings import read_settings

_local = read_settings()
MODEL_CONFIG: ModelConfig = ModelConfig(**_local["model"]) if _local.get("model") is not None else ModelConfig(name="")


def require_model_config(config: ModelConfig | None) -> ModelConfig:
    """미선택을 안내하고, 이후 코드에서는 선택된 모델만 사용합니다."""
    if config is None or not config.name.strip():
        raise ValueError("model.name이 비어 있습니다. 모델을 선택하세요. experiment.local.json의 model.name 또는 --model을 지정하세요.")
    return config

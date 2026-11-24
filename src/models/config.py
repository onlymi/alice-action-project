"""실험에서 사용할 모델 이름과 하이퍼파라미터를 설정합니다."""
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ModelConfig:
    name: str
    parameters: dict[str, Any] = field(default_factory=dict)


# 기본 모델은 없습니다. 로컬 파일 또는 --model로 명시적으로 선택합니다.
from experiment_settings import read_settings

_local = read_settings()
MODEL_CONFIG = ModelConfig(**_local["model"]) if _local.get("model") is not None else None

"""비교 실행 선택. 코드에는 기본 그룹·모델을 두지 않습니다."""
from experiment.settings import read_settings
from models import ModelConfig

_local_batch = read_settings().get('batch', {})
FEATURE_GROUPS: dict[str, tuple[str, ...] | dict] = _local_batch.get('feature_groups', {})
MODEL_VARIANTS: dict[str, ModelConfig] = {
    key: ModelConfig(**value) for key, value in _local_batch.get('models', {}).items()
}

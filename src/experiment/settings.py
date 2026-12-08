"""Git에서 제외된 실험 설정을 읽습니다 (JSON, 추가 의존성 없음)."""
import json
import math
import os
from pathlib import Path
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin

from experiment.paths import PROJECT_ROOT as ROOT


def settings_path():
    custom = os.environ.get('ALICE_EXPERIMENT_CONFIG')
    return Path(custom).expanduser().resolve() if custom else ROOT / 'experiment.local.json'


def validate_value(value, annotation, key):
    origin, args = get_origin(annotation), get_args(annotation)
    if annotation is Any:
        return value
    if origin in (Union, UnionType):
        for option in args:
            try:
                return validate_value(value, option, key)
            except ValueError:
                pass
    elif origin is Literal:
        if value in args and any(type(value) is type(a) for a in args):
            return value
    elif origin in (tuple, list):
        if isinstance(value, (list, tuple)):
            converted = [validate_value(v, args[0], key) for v in value]
            return tuple(converted) if origin is tuple else converted
    elif origin is dict:
        if isinstance(value, dict):
            return {validate_value(k, args[0], key): validate_value(v, args[1], key)
                    for k, v in value.items()}
    elif annotation is float:
        if type(value) in (int, float) and math.isfinite(value):
            return float(value)
    elif annotation is type(None):
        if value is None:
            return None
    elif type(value) is annotation:
        return value
    raise ValueError(f'{key}: 값의 타입을 확인하세요 ({annotation})')


def read_settings():
    path = settings_path()
    if not path.is_file():
        if os.environ.get('ALICE_EXPERIMENT_CONFIG'):
            raise ValueError(f'지정한 실험 설정 파일이 없습니다: {path}')
        return {}
    try:
        data = json.loads(path.read_text(encoding='utf-8'),
                          parse_constant=lambda value: (_ for _ in ()).throw(ValueError(f'유한하지 않은 값: {value}')))
        if not isinstance(data, dict):
            raise ValueError('최상위 설정은 JSON 객체여야 합니다.')
        unknown = data.keys() - {'model', 'feature_names', 'feature_config', 'batch', 'scatter', 'augmentation',
                                 'oof_reference_csv', 'nested_cv', 'dataset', 'column_mapping_file'}
        if unknown:
            raise ValueError(f'알 수 없는 설정: {sorted(unknown)}')
        if 'dataset' in data:
            if not isinstance(data['dataset'], dict):
                raise ValueError('dataset은 객체여야 합니다.')
            from .dataset import DatasetConfig
            DatasetConfig(**data['dataset'])
        if 'oof_reference_csv' in data:
            data['oof_reference_csv'] = validate_value(
                data['oof_reference_csv'], str | None, 'oof_reference_csv')
        if 'augmentation' in data:
            from augmentation.config import AugmentationConfig
            if not isinstance(data['augmentation'], dict):
                raise ValueError('augmentation은 객체여야 합니다.')
            AugmentationConfig(**data['augmentation'])
        if 'model' in data:
            # 단독 모델 미선택은 CLI에서 안내합니다. batch-cv는 독립 목록을 사용합니다.
            if data['model'] is None or data['model'] == {}:
                data['model'] = None
            else:
                data['model'] = validate_model(data['model'], 'model')
        if 'feature_names' in data:
            data['feature_names'] = () if data['feature_names'] is None else validate_value(
                data['feature_names'], tuple[str, ...], 'feature_names')
        if 'feature_config' in data and not isinstance(data['feature_config'], dict):
            raise ValueError('feature_config는 객체여야 합니다.')
        if 'column_mapping_file' in data:
            name = data.pop('column_mapping_file')
            if not isinstance(name, str):
                raise ValueError('column_mapping_file은 문자열 경로여야 합니다.')
            if not name.strip():
                raise ValueError('column_mapping_file 경로가 비어 있습니다.')
            feature_config = data.setdefault('feature_config', {})
            if feature_config.get('column_mapping'):
                raise ValueError('column_mapping_file과 인라인 column_mapping을 동시에 지정할 수 없습니다.')
            try:
                mapping = json.loads((ROOT / name).read_text(encoding='utf-8'))
            except OSError as exc:
                raise ValueError(f'컬럼 매핑 파일을 읽을 수 없습니다: {name}') from exc
            feature_config['column_mapping'] = validate_value(mapping, dict[str, str], 'column_mapping_file')
        if 'scatter' in data:
            scatter = data['scatter']
            if not isinstance(scatter, dict) or scatter.keys() - {'group', 'model'}:
                raise ValueError('scatter에는 group과 model만 지정하세요.')
            for key, value in scatter.items():
                if value is not None and not isinstance(value, str):
                    raise ValueError(f'scatter.{key}는 문자열이어야 합니다.')
        if 'batch' in data:
            batch = data['batch']
            if not isinstance(batch, dict) or batch.keys() - {'feature_groups', 'models'}:
                raise ValueError('batch에는 feature_groups와 models만 지정하세요.')
            if 'feature_groups' in batch:
                if not isinstance(batch['feature_groups'], dict):
                    raise ValueError('batch.feature_groups는 객체여야 합니다.')
                batch['feature_groups'] = {
                    key: validate_feature_group(value, f'batch.feature_groups.{key}')
                    for key, value in batch['feature_groups'].items()
                }
            if 'models' in batch:
                if not isinstance(batch['models'], dict):
                    raise ValueError('batch.models는 객체여야 합니다.')
                batch['models'] = {k: validate_model(v, f'batch.models.{k}') for k, v in batch['models'].items()}
        return data
    except (ValueError, TypeError) as exc:
        raise ValueError(f'{path}: {exc}') from exc


def validate_feature_group(value, key):
    if isinstance(value, dict):
        if value.keys() != {'features', 'augmentation_enabled'}:
            raise ValueError(f'{key}: features와 augmentation_enabled를 지정하세요.')
        return {
            'features': validate_value(value['features'], tuple[str, ...], f'{key}.features'),
            'augmentation_enabled': validate_value(value['augmentation_enabled'], bool, f'{key}.augmentation_enabled'),
        }
    return validate_value(value, tuple[str, ...], key)


def validate_model(value, key):
    if not isinstance(value, dict) or value.keys() - {'name', 'parameters'} or not isinstance(value.get('name'), str):
        raise ValueError(f'{key}: name(문자열)과 parameters(객체)를 지정하세요.')
    if not isinstance(value.get('parameters', {}), dict):
        raise ValueError(f'{key}.parameters는 객체여야 합니다.')
    return {'name': value['name'], 'parameters': value.get('parameters', {})}

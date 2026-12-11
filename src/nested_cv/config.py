from experiment.settings import read_settings, validate_feature_group, validate_model


def nested_settings():
    settings = read_settings().get('nested_cv', {})
    allowed = {'feature_groups', 'models', 'inner_splits', 'selection_metric', 'seed'}
    if not isinstance(settings, dict) or settings.keys() - allowed:
        raise ValueError('nested_cv 설정 키를 확인하세요.')
    for key in ('feature_groups', 'models'):
        if not isinstance(settings.get(key), dict) or not settings[key]:
            raise ValueError(f'nested_cv.{key}에 후보를 지정하세요.')
    inner = settings.get('inner_splits', 4)
    seed = settings.get('seed', 42)
    metric = settings.get('selection_metric', 'balanced_accuracy')
    if type(inner) is not int or inner < 2:
        raise ValueError('nested_cv.inner_splits는 2 이상의 정수여야 합니다.')
    if type(seed) is not int or seed < 0:
        raise ValueError('nested_cv.seed는 0 이상 정수여야 합니다.')
    if metric not in ('accuracy', 'balanced_accuracy', 'macro_f1', 'failure_recall'):
        raise ValueError('nested_cv.selection_metric이 지원되지 않습니다.')
    return {
        'feature_groups': {k: validate_feature_group(v, f'nested_cv.feature_groups.{k}')
                           for k, v in settings['feature_groups'].items()},
        'models': {k: validate_model(v, f'nested_cv.models.{k}') for k, v in settings['models'].items()},
        'inner_splits': inner, 'selection_metric': metric, 'seed': seed,
    }

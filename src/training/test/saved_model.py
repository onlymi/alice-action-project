"""저장된 모델을 재학습 없이 Test에 적용합니다."""
from dataclasses import asdict
from datetime import datetime
import hashlib
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from experiment.paths import episode_identity_path
from features.config import FeatureConfig
from features.statistics import statistical_features
from features.extractor import extract_episode_features
from features.opening.diagnostics import save_opening_diagnostics

from ..evaluation import save_evaluation_config


def evaluate_saved_model(baseline, model_path: Path, manifest_path: Path):
    model_path = model_path.expanduser().resolve()
    manifest_path = manifest_path.expanduser().resolve()
    saved = joblib.load(model_path)
    required = {'model', 'feature_names', 'feature_config'}
    if not isinstance(saved, dict) or required - saved.keys():
        raise ValueError('모델 파일에 model, feature_names, feature_config가 필요합니다.')
    names = saved['feature_names']
    if not isinstance(names, (list, tuple)) or not names or any(not isinstance(n, str) or not n.strip() for n in names):
        raise ValueError('저장된 특징 이름을 확인하세요.')
    if len(names) != len(set(names)):
        raise ValueError('저장된 특징 이름이 중복됩니다.')
    config = FeatureConfig(**saved['feature_config'])
    manifest = baseline.read_manifest(manifest_path)
    baseline.validate_class_counts(manifest, expected=baseline.DATASET_CONFIG.test_label_counts, name='Test')
    training_manifest = model_path.parent / 'development_manifest.csv'
    if training_manifest.exists():
        training = baseline.read_manifest(training_manifest, enforce_dataset_root=False)
        if set(map(episode_identity_path, training.path)) & set(map(episode_identity_path, manifest.path)):
            raise ValueError('저장된 모델의 Development와 Test 에피소드가 겹칩니다.')
    statistical = saved.get('feature_mode') == 'statistics' or all(
        n.startswith(('mean__', 'std__', 'min__', 'max__')) for n in names)
    rows = []
    for path in manifest.path:
        if statistical:
            columns = saved.get('stat_joint_columns')
            if not columns:
                raise ValueError('통계 모델에 stat_joint_columns가 필요합니다.')
            values = statistical_features(Path(path), config, tuple(columns))
        else:
            values = extract_episode_features(Path(path), config, feature_names=tuple(names))
        rows.append([values[name] for name in names])
    X = np.asarray(rows, dtype=float)
    if not np.isfinite(X).all():
        raise ValueError('추출된 특징에 비유한 값이 있습니다.')
    prediction = baseline.predict_labels(saved['model'], X)
    metrics = baseline.evaluate('저장 모델 Test', manifest.label.to_numpy(dtype=int), prediction)
    output = model_path.parent / ('saved_test_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    output.mkdir()
    table = manifest[['path', 'label']].reset_index(drop=True).join(pd.DataFrame(X, columns=names))
    table.to_csv(output / 'test_features.csv', index=False)
    table['prediction'] = prediction
    table.to_csv(output / 'test_predictions.csv', index=False)
    pd.DataFrame([metrics]).to_csv(output / 'test_metrics.csv', index=False)
    fixed_manifest = (baseline.SPLIT_DIR / "test.csv").resolve()
    save_evaluation_config(
        output, protocol="saved-test",
        evaluation_split="fixed_test" if manifest_path == fixed_manifest else "provided_test",
        model_source="saved_model", manifest_path=manifest_path,
        evaluated_episodes=len(manifest), dataset=baseline.DATASET_CONFIG.name,
        model_path=str(model_path), model_sha256=hashlib.sha256(model_path.read_bytes()).hexdigest(),
        test_manifest=str(manifest_path), feature_names=names, feature_config=asdict(config),
        retrained=False,
    )
    if not statistical:
        save_opening_diagnostics({'test': manifest}, config, output)
    print(f'저장 모델 Test 결과: {output}')
    return output

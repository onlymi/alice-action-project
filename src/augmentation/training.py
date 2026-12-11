"""Fold Train 원본을 유지하고 변형 시계열에서 특징을 다시 계산합니다."""
from pathlib import Path
import numpy as np
import pandas as pd
from features.episode import resolve_episode_hand
from features.extractor import extract_episode_features
from .transforms import augment_frame
from .storage import timeseries_directory

def augment_train(manifest, X, y, feature_config, feature_names, config, fold, output_dir):
    rng = np.random.default_rng(np.random.SeedSequence([config.seed, fold]))
    vectors, labels, audit = [], [], []
    with timeseries_directory(output_dir, config.save_timeseries) as series_dir:
        for i, row in enumerate(manifest.itertuples(index=False)):
            original = pd.read_csv(row.path)
            episode_config = resolve_episode_hand(Path(row.path), feature_config)
            for copy in range(config.copies_per_original):
                augmented = augment_frame(original, episode_config, config, rng)
                path = series_dir / f'{i+1:04d}_label{int(y[i])}_{Path(row.path).stem}_aug{copy+1:03d}.csv'
                augmented.to_csv(path, index=False, mode='x')
                values = extract_episode_features(path, episode_config, feature_names=feature_names)
                vector = np.array([values[name] for name in feature_names])
                if not np.isfinite(vector).all():
                    raise ValueError(f'{row.path}: 증강 특징에 유한하지 않은 값이 있습니다.')
                if np.allclose(vector, X[i], atol=1e-12, rtol=1e-10):
                    raise ValueError(f'{row.path}: 증강 특징이 원본과 같습니다. 설정을 확인하세요.')
                vectors.append(vector); labels.append(y[i])
                audit.append({'source_path': row.path, 'augmented_path': path.relative_to(output_dir).as_posix() if config.save_timeseries else None, 'label': int(y[i]), 'copy': copy + 1,
                              **values, **{f'delta__{n}': float(vector[j] - X[i,j]) for j,n in enumerate(feature_names)}})
    pd.DataFrame(audit).to_csv(output_dir / 'augmented_train_features.csv', index=False)
    return np.vstack([X, np.array(vectors)]), np.concatenate([y, labels])

"""Development 전체 CV로 최종 구성을 선택하고 새 모델을 학습합니다."""
from dataclasses import asdict, replace
import json
import joblib
import numpy as np
import pandas as pd
from comparison.runner import experiment_settings
from models import model_metadata
from .report import save_candidate_matrices


def select_and_fit_final(baseline, development, folds, config, groups, models, common, out):
    from .runner import fit_model, scores

    folder = out / 'final'
    folder.mkdir()
    development.to_csv(folder / 'development_manifest.csv', index=False)
    rows, best = [], None
    report_rows = []
    for group_index, (group, setting) in enumerate(groups.items(), 1):
        names = setting['features'] if isinstance(setting, dict) else setting
        augmentation = replace(common, enabled=setting['augmentation_enabled']) if isinstance(setting, dict) else common
        for model_index, (variant, model_config) in enumerate(models.items(), 1):
            candidate_dir = folder / f'candidate_{group_index:03}_{model_index:03}'
            row = {'group': group, 'model_variant': variant, 'status': 'failed', 'error': ''}
            fold_scores = []
            with experiment_settings(baseline, names, model_config):
                try:
                    if augmentation.enabled and not baseline.USE_CUSTOM_FEATURES:
                        raise ValueError('통계 특징의 시계열 증강은 지원하지 않습니다.')
                    for fold, train, valid in folds:
                        X_train, y_train = baseline.load_dataset(train)
                        X_valid, y_valid = baseline.load_dataset(valid)
                        model = fit_model(baseline, train, X_train, y_train, model_config, augmentation,
                                          1000 + fold, candidate_dir / f'fold_{fold}')
                        fold_scores.append(scores(y_valid, baseline.predict_labels(model, X_valid)))
                    row.update({key: float(np.mean([s[key] for s in fold_scores])) for key in fold_scores[0]})
                    row['status'] = 'success'
                    pd.DataFrame(fold_scores).to_csv(candidate_dir / 'selection_cv_metrics.csv', index=False)
                    value = row[config['selection_metric']]
                    if best is None or value > best[0]:
                        best = (value, group, variant, names, augmentation)
                except (ValueError, RuntimeError, TypeError) as exc:
                    row['error'] = f'{type(exc).__name__}: {exc}'
            report_rows.append({**row, 'fold_scores': fold_scores if row['status'] == 'success' else []})
            rows.append(row)
            save_candidate_matrices(report_rows, groups, models, folder, 'Development 전체의 최종 선택용 CV 비교')
            pd.DataFrame(rows).to_csv(folder / 'selection_candidates.csv', index=False)
    if best is None:
        raise ValueError('Development 전체 CV에서 성공한 최종 후보가 없습니다.')
    value, group, variant, names, augmentation = best
    with experiment_settings(baseline, names, models[variant]):
        X, y = baseline.load_dataset(development)
        model = fit_model(baseline, development, X, y, models[variant], augmentation, 1000, folder / 'fit')
        selected = {'group': group, 'model_variant': variant,
                    'dataset': asdict(baseline.DATASET_CONFIG),
                    'selection_metric': config['selection_metric'], 'selection_cv_score': value,
                    'score_purpose': 'configuration_selection_only', 'n_original_training_episodes': len(y),
                    'feature_names': list(baseline.ACTIVE_FEATURE_NAMES),
                    'feature_config': asdict(baseline.FEATURE_CONFIG),
                    'model': model_metadata(models[variant]), 'augmentation': asdict(augmentation)}
        (folder / 'selected_config.json').write_text(json.dumps(selected, ensure_ascii=False, indent=2))
        joblib.dump({'model': model, 'feature_names': selected['feature_names'],
                     'feature_config': selected['feature_config'], 'model_config': asdict(models[variant]),
                     'dataset': asdict(baseline.DATASET_CONFIG),
                     'feature_mode': baseline.FEATURE_MODE,
                     'stat_joint_columns': list(baseline.STAT_JOINT_COLUMNS) if not baseline.USE_CUSTOM_FEATURES else None},
                    folder / 'model.joblib')
    return selected

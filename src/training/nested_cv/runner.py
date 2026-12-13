"""기존 바깥 Fold의 Train 안에서 후보를 선택하고 Valid를 한 번 평가합니다."""
from dataclasses import asdict, replace
from datetime import datetime
from pathlib import Path
from time import perf_counter
import json
from typing import Any, cast

import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, f1_score, recall_score
from sklearn.model_selection import StratifiedKFold

from augmentation.config import read_augmentation
from augmentation.training import augment_train
from comparison.runner import experiment_settings
from models import ModelConfig, create_model, model_metadata
from ..evaluation import save_evaluation_config
from .config import nested_settings
from .report import save_candidate_matrices


def scores(y, prediction):
    # sklearn의 타입 선언은 str로 추론하지만 API는 숫자 0도 지원합니다.
    return {'accuracy': float(accuracy_score(y, prediction)),
            'balanced_accuracy': float(balanced_accuracy_score(y, prediction)),
            'macro_f1': float(f1_score(y, prediction, average='macro', zero_division=cast(Any, 0))),
            'failure_recall': float(recall_score(y, prediction, pos_label=0, zero_division=cast(Any, 0)))}


def outer_folds(baseline, development):
    mapping = baseline.manifest_mapping(development)
    folds, seen = [], []
    for fold in range(1, baseline.DATASET_CONFIG.n_splits + 1):
        directory = baseline.SPLIT_DIR / f'fold_{fold}'
        train = baseline.read_manifest(directory / 'train.csv')
        valid = baseline.read_manifest(directory / 'valid.csv')
        if len(valid) not in baseline.DATASET_CONFIG.valid_sizes or len(train)+len(valid) != len(development) or set(train.path) & set(valid.path):
            raise ValueError(f'바깥 Fold {fold}의 Train/Valid 분할을 확인하세요.')
        if baseline.manifest_mapping(pd.concat([train, valid])) != mapping:
            raise ValueError(f'바깥 Fold {fold}가 Development와 일치하지 않습니다.')
        if set(train.label) != {0, 1} or set(valid.label) != {0, 1}:
            raise ValueError('바깥 Train과 Valid에 두 클래스가 모두 필요합니다.')
        seen.extend(valid.path)
        folds.append((fold, train.reset_index(drop=True), valid.reset_index(drop=True)))
    if len(seen) != len(set(seen)) or set(seen) != set(development.path):
        raise ValueError('바깥 Valid는 Development에서 각 에피소드당 한 번이어야 합니다.')
    return folds


def fit_model(baseline, manifest, X, y, model_config, augmentation, fold, folder):
    folder.mkdir(parents=True, exist_ok=True)
    model = create_model(model_config)
    if augmentation.enabled:
        X, y = augment_train(manifest, X, y, baseline.FEATURE_CONFIG,
                             baseline.ACTIVE_FEATURE_NAMES, augmentation, fold, folder)
    model.fit(X, y)
    return model


def run_nested_cv(baseline):
    config = nested_settings()
    manifest_path = baseline.SPLIT_DIR / 'development.csv'
    development = baseline.read_manifest(manifest_path)
    baseline.validate_class_counts(development, expected=baseline.DATASET_CONFIG.development_counts, name='Development')
    folds = outer_folds(baseline, development)
    for _, train, _ in folds:
        if train.label.value_counts().min() < config['inner_splits']:
            raise ValueError('inner_splits가 바깥 Train의 최소 클래스 표본 수보다 큽니다.')
    models = {name: ModelConfig(**value) for name, value in config['models'].items()}
    groups = config['feature_groups']
    for features in groups.values():
        names = features['features'] if isinstance(features, dict) else features
        for model in models.values():
            with experiment_settings(baseline, names, model):
                baseline.validate_feature_settings()
                model_metadata(model)
    out = baseline.OUTPUT_ROOT / 'nested_cv' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    out.mkdir(parents=True)
    start = perf_counter()
    common = read_augmentation()
    snapshot = {**config, 'feature_config': asdict(baseline.FEATURE_CONFIG),
                'augmentation': asdict(common), 'split_dir': str(baseline.SPLIT_DIR), 'dataset': asdict(baseline.DATASET_CONFIG),
                'model_metadata': {name: model_metadata(model) for name, model in models.items()}}
    (out / 'nested_config.json').write_text(json.dumps(snapshot, ensure_ascii=False, indent=2))
    all_inner, outer, predictions = [], [], []
    status = 'failed'
    try:
        for fold, train, valid in folds:
            folder = out / f'outer_{fold}'
            folder.mkdir()
            train.to_csv(folder / 'train_manifest.csv', index=False)
            valid.to_csv(folder / 'valid_manifest.csv', index=False)
            inner_indices = list(StratifiedKFold(config['inner_splits'], shuffle=True,
                                                random_state=config['seed'] + fold).split(train, train.label))
            for inner, (fit, check) in enumerate(inner_indices, 1):
                train.iloc[fit].to_csv(folder / f'inner_{inner}_train.csv', index=False)
                train.iloc[check].to_csv(folder / f'inner_{inner}_valid.csv', index=False)
            best = None
            candidate_report_rows = []
            for group_index, (group, setting) in enumerate(groups.items(), 1):
                names = setting['features'] if isinstance(setting, dict) else setting
                augmentation = replace(common, enabled=setting['augmentation_enabled']) if isinstance(setting, dict) else common
                for model_index, (variant, model_config) in enumerate(models.items(), 1):
                    candidate_id = f'candidate_{group_index:03}_{model_index:03}'
                    row = {'outer_fold': fold, 'group': group, 'model_variant': variant,
                           'candidate_id': candidate_id, 'status': 'failed', 'error': ''}
                    inner_scores = []
                    with experiment_settings(baseline, names, model_config):
                        try:
                            if augmentation.enabled and not baseline.USE_CUSTOM_FEATURES:
                                raise ValueError('통계 특징의 시계열 증강은 지원하지 않습니다.')
                            X, y = baseline.load_dataset(train)
                            for inner, (fit, check) in enumerate(inner_indices, 1):
                                model = fit_model(baseline, train.iloc[fit], X[fit], y[fit], model_config,
                                                  augmentation, fold * 100 + inner,
                                                  folder / candidate_id / f'inner_{inner}')
                                inner_scores.append(scores(y[check], baseline.predict_labels(model, X[check])))
                            means = {key: float(np.mean([s[key] for s in inner_scores])) for key in inner_scores[0]}
                            row.update(means, status='success')
                            pd.DataFrame(inner_scores).to_csv(folder / candidate_id / 'inner_metrics.csv', index=False)
                            value = means[config['selection_metric']]
                            if best is None or value > best[0]:
                                best = (value, group, variant, names, augmentation, candidate_id)
                        except (ValueError, RuntimeError, TypeError) as exc:
                            row['error'] = f'{type(exc).__name__}: {exc}'
                    candidate_report_rows.append({**row, 'fold_scores': inner_scores if row['status'] == 'success' else []})
                    all_inner.append(row)
                    pd.DataFrame(all_inner).to_csv(out / 'inner_candidates.csv', index=False)
            save_candidate_matrices(candidate_report_rows, groups, models, folder, f'바깥 Fold {fold}의 안쪽 후보 비교')
            if best is None:
                raise ValueError(f'바깥 Fold {fold}에서 성공한 안쪽 CV 후보가 없습니다.')
            value, group, variant, names, augmentation, candidate_id = best
            with experiment_settings(baseline, names, models[variant]):
                X_train, y_train = baseline.load_dataset(train)
                X_valid, y_valid = baseline.load_dataset(valid)
                model = fit_model(baseline, train, X_train, y_train, models[variant], augmentation,
                                  fold * 100, folder / 'selected')
                pred = baseline.predict_labels(model, X_valid)
                selected = {'group': group, 'model_variant': variant, 'inner_score': value,
                            'feature_names': list(baseline.ACTIVE_FEATURE_NAMES),
                            'model': model_metadata(models[variant]), 'augmentation': asdict(augmentation)}
                (folder / 'selected_config.json').write_text(json.dumps(selected, ensure_ascii=False, indent=2))
                joblib.dump({'model': model, 'feature_names': selected['feature_names'],
                             'feature_config': asdict(baseline.FEATURE_CONFIG)}, folder / 'model.joblib')
            row = {'fold': fold, 'group': group, 'model_variant': variant, 'inner_score': value,
                   **scores(y_valid, pred), 'correct': int((pred == y_valid).sum()), 'n_valid': len(valid)}
            outer.append(row)
            points = valid[['path', 'label']].copy()
            points['prediction'], points['fold'] = pred, fold
            points['selected_group'], points['selected_model'] = group, variant
            predictions.append(points)
            pd.DataFrame(outer).to_csv(out / 'outer_metrics.csv', index=False)
            pd.concat(predictions).to_csv(out / 'oof_predictions.csv', index=False)
            print(f'바깥 Fold {fold}: {group} × {variant}, inner={value:.4f}, outer={row["correct"]}/{len(valid)}', flush=True)
        points = pd.concat(predictions)
        pd.DataFrame([scores(points.label, points.prediction)]).to_csv(out / 'oof_metrics.csv', index=False)
        lines = ['# 중첩 CV 결과', '', f'안쪽 선택 지표는 {config["selection_metric"]}입니다. 동점이면 설정 순서에서 앞선 후보를 선택합니다.', '',
                 '| 바깥 Fold | 선택 그룹 | 선택 모델 | 안쪽 평균 | 바깥 정답 |', '|---|---|---|---:|---:|']
        lines.extend(f'| {r["fold"]} | {r["group"]} | {r["model_variant"]} | {r["inner_score"]:.4f} | {r["correct"]}/{r["n_valid"]} |' for r in outer)
        lines += ['', '## 바깥 Fold별 모든 지표', '',
                  '| Fold | 정확도 | 균형 정확도 | Macro F1 | 실패 Recall |', '|---|---:|---:|---:|---:|']
        for result in outer:
            values = ' | '.join(f'{result[key]:.4f}' for key in ('accuracy', 'balanced_accuracy', 'macro_f1', 'failure_recall'))
            lines.append(f'| {result["fold"]} | {values} |')
        for fold in range(1, baseline.DATASET_CONFIG.n_splits + 1):
            lines += [f'- [바깥 Fold {fold} 안쪽 전체 후보](outer_{fold}/candidate_comparison.md)']
        lines += ['', '## 바깥 OOF 지표', '', *[f'- {key} = {val:.4f}' for key, val in scores(points.label, points.prediction).items()], '',
                  '평가 대상은 안쪽 CV로 후보를 고르는 절차 전체입니다. 고정 Test는 사용하지 않습니다.']
        (out / 'comparison.md').write_text('\n'.join(lines))
        from .final import select_and_fit_final
        selected = select_and_fit_final(baseline, development, folds, config, groups, models, common, out)
        with (out / 'comparison.md').open('a') as report:
            report.write(
                '\n\n## Development 전체로 학습한 최종 모델\n\n'
                f'선택 그룹은 {selected["group"]}, 모델은 {selected["model_variant"]}입니다.\n\n'
                f'구성 선택용 CV 점수는 {selected["selection_cv_score"]:.4f}입니다. '
                '성능 평가에는 위 바깥 OOF 지표를 사용합니다.\n\n'
                '최종 모델은 final/model.joblib에 저장했습니다.\n\n'
                '[최종 선택용 전체 후보 지표](final/candidate_comparison.md)\n'
            )
        save_evaluation_config(
            out, protocol="nested-cv", evaluation_split="development_oof",
            model_source="outer_fold_refit", manifest_path=manifest_path,
            evaluated_episodes=len(points), dataset=baseline.DATASET_CONFIG.name,
        )
        status = 'success'
    except KeyboardInterrupt:
        status = 'interrupted'
        raise
    finally:
        (out / 'runtime.json').write_text(json.dumps({'status': status, 'elapsed_seconds': perf_counter() - start}, indent=2))
    print(f'중첩 CV 결과: {out}')
    return 0

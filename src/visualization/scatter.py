"""저장된 OOF 예측으로 선택한 그룹의 모든 특징 쌍 산점도를 만듭니다. 재학습하지 않습니다."""
import argparse
from datetime import datetime
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from experiment.paths import PROJECT_ROOT as ROOT
from experiment.settings import read_settings
from .pairwise import choose_features, feature_columns, draw_pair, save_pairwise_reports


def require_result_key(value: str | None, name: str) -> str:
    if value is None or not value.strip():
        raise ValueError(f'scatter.{name}이 비어 있습니다. 산점도 {name}을 선택하세요. config 또는 --{name}을 지정하세요.')
    if not re.fullmatch(r'[A-Za-z0-9_-]+', value):
        raise ValueError(f'산점도 {name}: 결과 폴더 키(영문·숫자·밑줄·하이픈)를 지정하세요.')
    return value


def find_input(csv_path: Path | None = None, run_dir: Path | None = None,
               group: str | None = None, model: str | None = None) -> Path:
    if csv_path is not None:
        return Path(csv_path).resolve()
    group = require_result_key(group, 'group')
    model = require_result_key(model, 'model')
    if run_dir is not None:
        return (Path(run_dir) / group / model / 'oof_predictions.csv').resolve()
    # 실행 시각 폴더 이름순으로 최신의 완료된 OOF 결과를 선택합니다.
    from experiment.dataset import read_dataset_config
    configured_root = Path(read_dataset_config().output_root)
    output_root = configured_root if configured_root.is_absolute() else ROOT / configured_root
    candidates = sorted((output_root / 'batch_cv').glob(
        f'*/{group}/{model}/oof_predictions.csv'))
    if not candidates:
        raise ValueError(f'{group}/{model}의 OOF 결과가 없습니다. --csv 또는 --run-dir로 결과를 지정하세요.')
    return candidates[-1].resolve()


def load_points(path, feature_names=None, points=None):
    df = pd.read_csv(path) if points is None else points.copy()
    names = feature_columns(df.columns) if feature_names is None else list(feature_names)
    required = ['path', 'label', *names, 'prediction', 'fold']
    missing = set(required) - set(df.columns)
    if missing:
        raise ValueError(f'필요한 컬럼이 없습니다: {sorted(missing)}. 선택한 그룹의 특징 컬럼을 확인하세요.')
    if df.empty or np.asarray(df['path'].isna()).any() or np.asarray(df['path'].duplicated()).any():
        raise ValueError('에피소드 경로는 비어 있거나 중복되면 안 됩니다.')
    for column in ['label', *names, 'prediction', 'fold']:
        df[column] = pd.to_numeric(df[column], errors='raise')
        if not np.isfinite(df[column]).all():
            raise ValueError(f'{column}: NaN·무한대가 있습니다.')
    if not np.asarray(df[['label', 'prediction']].isin([0, 1])).all():
        raise ValueError('label·prediction은 실패=0, 성공=1이어야 합니다.')
    # 실패·성공 폴더에 같은 번호가 있어도 구별되도록 F/S를 붙입니다.
    df['point_id'] = [f'{"F" if label == 0 else "S"}-{Path(p).stem.removeprefix("episode_")}'
                      for p, label in zip(df['path'], df['label'])]
    df['misclassified'] = df['label'] != df['prediction']
    return df


def nested_points(csv_path):
    config_path = csv_path.parent / 'nested_config.json'
    if not config_path.is_file():
        return None, None
    from features.config import FeatureConfig
    from features.extractor import extract_episode_features
    points = pd.read_csv(csv_path)
    settings = []
    for fold in sorted(points['fold'].unique()):
        path = csv_path.parent / f'outer_{int(fold)}' / 'selected_config.json'
        settings.append(json.loads(path.read_text()))
    names = [name for name in settings[0]['feature_names']
             if all(name in setting['feature_names'] for setting in settings)]
    if len(names) < 2:
        raise ValueError('바깥 Fold 간 공통 입력 특징이 2개 미만이라 전체 OOF 산점도를 만들 수 없습니다.')
    config = json.loads(config_path.read_text())['feature_config']
    measured = FeatureConfig(**config)
    for index, row in points.iterrows():
        values = extract_episode_features(Path(str(row['path'])), measured, feature_names=tuple(names))
        for name in names:
            points.loc[index, name] = values[name]
    print('중첩 CV의 모든 바깥 Fold에 공통인 특징을 저장 설정으로 재계산합니다.', flush=True)
    return points, config


def read_snapshot(csv_path):
    for parent in csv_path.parents:
        snapshot = parent / 'batch_config.json'
        if snapshot.is_file():
            return json.loads(snapshot.read_text(encoding='utf-8'))
    return None


def make_plot(df, path, title, config, x, y, annotate='all', highlight_errors=False):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.text import Text

    fig, ax = plt.subplots(figsize=(12, 8), layout='constrained')
    draw_pair(ax, df, x, y, config, annotate, highlight_errors)
    ax.set_title(title, fontsize=13)
    # 점 좌표는 유지하고 이름만 빈 위치로 옮깁니다.
    canvas = FigureCanvasAgg(fig)
    canvas.draw()
    renderer = canvas.get_renderer()
    axes_bounds = ax.get_window_extent(renderer)
    occupied = []
    for _, row in df.iterrows():
        if annotate == 'none' or (annotate == 'errors' and not row.misclassified):
            continue
        note = ax.annotate(row.point_id, (row[x], row[y]), xytext=(5, 5),
                           textcoords='offset points', fontsize=7,
                           arrowprops={'arrowstyle': '-', 'color': '#777777', 'lw': .5},
                           zorder=5)
        for distance in (6, 16, 28, 42, 60, 80):
            found = False
            for dx, dy in [(distance, distance), (distance, -distance),
                           (-distance, distance), (-distance, -distance),
                           (0, distance), (0, -distance)]:
                note.set_position((dx, dy))
                note.set_horizontalalignment('left' if dx >= 0 else 'right')
                note.set_verticalalignment('bottom' if dy >= 0 else 'top')
                note.update_positions(renderer)
                # Text bounds only: leader lines must not reserve large empty areas.
                box = Text.get_window_extent(note, renderer).expanded(1.05, 1.15)
                if axes_bounds.contains(box.x0, box.y0) and axes_bounds.contains(box.x1, box.y1) and not any(box.overlaps(other) for other in occupied):
                    found = True
                    break
            if found:
                break
        occupied.append(box)
    fig.savefig(str(path), dpi=180)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    inputs = parser.add_mutually_exclusive_group()
    inputs.add_argument('--csv', type=Path, help='OOF CSV 직접 지정')
    inputs.add_argument('--run-dir', type=Path, help='batch-cv 실행시각 폴더')
    parser.add_argument('--group', help='로컬 scatter.group 대신 사용할 결과 그룹 키')
    parser.add_argument('--model', help='로컬 scatter.model 대신 사용할 결과 모델 설정 키')
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--annotate', choices=['all', 'errors', 'none'], default=None)
    parser.add_argument('--features', nargs='+', help='그룹의 일부 특징만 비교 (생략하면 전체)')
    parser.add_argument('--pairs-per-page', type=int, choices=[1, 2, 4, 6, 9], default=6)
    args = parser.parse_args()
    try:
        selection = read_settings().get('scatter', {}) if args.csv is None else {}
        group = args.group if args.group is not None else selection.get('group')
        model = args.model if args.model is not None else selection.get('model')
        csv_path = find_input(args.csv, args.run_dir, group, model)
        snapshot = read_snapshot(csv_path)
        points, nested_config = nested_points(csv_path)
        columns = points.columns if points is not None else pd.read_csv(csv_path, nrows=0).columns
        available = feature_columns(columns, snapshot, csv_path.parent.parent.name)
        features = choose_features(available, args.features)
        df = load_points(csv_path, available, points)
        config = nested_config or (snapshot['feature_config'] if snapshot else {})
        output = args.output_dir or csv_path.parent / 'scatter' / datetime.now().strftime('%Y%m%d_%H%M%S_%f')
        output.mkdir(parents=True, exist_ok=True)
        title = f'Feature pairs | {csv_path.parent.parent.name} / {csv_path.parent.name} | n={len(df)}'
        annotate = args.annotate if args.annotate is not None else ('all' if len(features) == 2 else 'errors')
        print(f'특징 {len(features)}개, {len(features) * (len(features) - 1) // 2}개 쌍을 모두 그립니다.', flush=True)
        report_info = save_pairwise_reports(df, features, output, title, config, annotate, args.pairs_per_page)
        if len(features) == 2:
            make_plot(df, output / 'scatter_labels.png', title, config, features[0], features[1], annotate)
            make_plot(df, output / 'scatter_oof_errors.png', title, config, features[0], features[1], annotate, True)
        df.to_csv(output / 'scatter_points.csv', index=False)
        df.loc[df['misclassified']].to_csv(output / 'oof_errors.csv', index=False)
        (output / 'source.json').write_text(json.dumps({
            'input_csv': str(csv_path), 'feature_config': config,
            'feature_groups': snapshot.get('feature_groups') if snapshot else None,
            'model_metadata': snapshot.get('models', {}).get(csv_path.parent.name) if snapshot else None,
            'available_features': available, 'selected_features': features,
            **report_info, 'pairs_per_page': args.pairs_per_page,
            'point_count': len(df), 'oof_error_count': int(df.misclassified.sum()),
        }, ensure_ascii=False, indent=2), encoding='utf-8')
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
    print(f'사용 CSV: {csv_path}')
    print(f'에피소드 {len(df)}개, OOF 오분류 {int(df.misclassified.sum())}개')
    print(f'특징 {len(features)}개 → {report_info["pair_count"]}쌍, PDF당 {report_info["page_count_per_pdf"]}페이지')
    print(f'산점도 저장: {output.resolve()}')


if __name__ == '__main__':
    main()

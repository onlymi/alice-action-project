"""학습된 Fold 모델을 변경하지 않고 K-means 군집·라벨 대응을 저장합니다."""
from dataclasses import asdict
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from models.clustering.kmeans import KMeansClassifier


def save_kmeans_visualization(model, X_train, y_train, train_manifest,
                               X_eval, y_eval, eval_manifest, feature_names,
                               output_dir, feature_config, eval_name='valid'):
    classifier = model.named_steps['classifier']
    if not isinstance(classifier, KMeansClassifier):
        return
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.colors import ListedColormap, BoundaryNorm
    from sklearn.decomposition import PCA

    output_dir = Path(output_dir)
    scaler = model.named_steps['scaler']
    z_train = scaler.transform(X_train)
    z_eval = scaler.transform(X_eval)
    centers_z = classifier.kmeans_.cluster_centers_
    centers = scaler.inverse_transform(centers_z)
    n_features = X_train.shape[1]
    projection = None
    if n_features <= 2:
        def coordinates(values):
            return np.column_stack([values[:, 0], values[:, 1] if n_features == 2 else np.zeros(len(values))])
        train_xy, eval_xy, center_xy = map(coordinates, (X_train, X_eval, centers))
        axes = [feature_names[0], feature_names[1] if n_features == 2 else 'Display axis (not a feature)']
        note = 'Regions use the fitted Train scaler and cluster distances; axes show original feature values.'
    else:
        projection = PCA(n_components=2).fit(z_train)
        train_xy = projection.transform(z_train)
        eval_xy = projection.transform(z_eval)
        center_xy = projection.transform(centers_z)
        axes = ['PC1 (Train-standardized features)', 'PC2 (Train-standardized features)']
        note = 'PCA fitted on Train only. Colors are full-space clusters; no 2D decision regions are drawn.'

    train_clusters = classifier.kmeans_.predict(z_train)
    eval_clusters = classifier.kmeans_.predict(z_eval)
    pd.DataFrame(centers, columns=list(feature_names)).rename_axis('cluster').assign(
        mapped_label=classifier.cluster_classes_).to_csv(output_dir / 'cluster_centers.csv')
    pd.DataFrame(centers_z, columns=list(feature_names)).rename_axis('cluster').to_csv(
        output_dir / 'cluster_centers_standardized.csv')
    assignments = []
    for split, manifest, labels, clusters, xy in [
        ('train', train_manifest, y_train, train_clusters, train_xy),
        (eval_name, eval_manifest, y_eval, eval_clusters, eval_xy),
    ]:
        table = manifest[['path', 'label']].reset_index(drop=True).copy()
        table['split'] = split
        table['cluster'] = clusters
        table['prediction'] = classifier.cluster_classes_[clusters]
        table['misclassified'] = table['prediction'].to_numpy() != labels
        table['plot_x'], table['plot_y'] = xy[:, 0], xy[:, 1]
        table['point_id'] = [f'{"F" if label == 0 else "S"}-{Path(path).stem.removeprefix("episode_")}'
                             for path, label in zip(table.path, labels)]
        assignments.append(table)
    pd.concat(assignments, ignore_index=True).to_csv(output_dir / 'cluster_assignments.csv', index=False)
    info = {
        'feature_names': list(feature_names), 'feature_config': asdict(feature_config),
        'model_parameters': classifier.get_params(),
        'classes': classifier.classes_.tolist(),
        'cluster_class_counts_train': classifier.cluster_class_counts_.tolist(),
        'cluster_mapped_labels': classifier.cluster_classes_.tolist(),
        'scaler_mean': scaler.mean_.tolist(), 'scaler_scale': scaler.scale_.tolist(),
        'projection': 'original' if projection is None else 'train_pca',
        'pca_explained_variance_ratio': projection.explained_variance_ratio_.tolist() if projection else None,
        'note': note,
    }
    (output_dir / 'cluster_info.json').write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding='utf-8')
    joblib.dump(model, output_dir / 'kmeans_pipeline.joblib')

    k = classifier.n_clusters
    palette = plt.get_cmap('tab10' if k <= 10 else 'tab20')
    cmap = ListedColormap([palette(i) for i in range(k)])
    norm = BoundaryNorm(np.arange(k + 1) - .5, k)
    both = np.vstack([train_xy, eval_xy, center_xy])
    lower, upper = both.min(axis=0), both.max(axis=0)
    margin = np.maximum((upper - lower) * .15, 1e-4)
    lower, upper = lower - margin, upper + margin
    if n_features == 1:
        lower[1], upper[1] = -.5, .5
    fig, axes_plot = plt.subplots(1, 2, figsize=(16, 7), layout='constrained', sharex=True, sharey=True)
    for ax, xy, labels, clusters, table, name in zip(
        axes_plot, [train_xy, eval_xy], [y_train, y_eval], [train_clusters, eval_clusters],
        assignments, ['Train', eval_name.capitalize()]
    ):
        if projection is None:
            gx, gy = np.meshgrid(np.linspace(lower[0], upper[0], 220), np.linspace(lower[1], upper[1], 180))
            grid = np.column_stack([gx.ravel(), gy.ravel()])[:, :n_features]
            regions = np.asarray(classifier.kmeans_.predict(scaler.transform(grid))).reshape(gx.shape)
            ax.pcolormesh(gx, gy, regions, cmap=cmap, norm=norm, alpha=.15, shading='auto', rasterized=True)
        for label, marker, legend in [(0, 'X', 'Actual failure'), (1, 'o', 'Actual success')]:
            mask = labels == label
            ax.scatter(xy[mask, 0], xy[mask, 1], c=clusters[mask], cmap=cmap, norm=norm,
                       marker=marker, s=85, edgecolors='#333333', linewidths=.5, label=legend, zorder=3)
        wrong = table.misclassified.to_numpy()
        if wrong.any():
            ax.scatter(xy[wrong, 0], xy[wrong, 1], s=200, facecolors='none', edgecolors='black', label='Prediction error', zorder=4)
        for idx, row in table.iterrows():
            if name != 'Train':
                ax.annotate(row.point_id, (row.plot_x, row.plot_y), xytext=(5, 6 if idx % 2 else -12),
                            textcoords='offset points', fontsize=7)
        for cluster, center in enumerate(center_xy):
            ax.scatter(*center, marker='*', c=[cluster], cmap=cmap, norm=norm, s=280, edgecolors='black', zorder=5)
            ax.annotate(f'C{cluster}', center, xytext=(6, 7), textcoords='offset points', fontweight='bold')
        ax.set_title(f'{name}: n={len(labels)}, errors={int(wrong.sum())}')
        ax.set_xlabel(axes[0]); ax.set_ylabel(axes[1])
        ax.set_xlim(lower[0], upper[0]); ax.set_ylim(lower[1], upper[1])
        ax.grid(alpha=.2); ax.legend(fontsize=8, loc='best')
    mapping = '; '.join(f'C{i} → {"failure" if label == 0 else "success"} '
                        f'(Train F/S={classifier.cluster_class_counts_[i].tolist()})'
                        for i, label in enumerate(classifier.cluster_classes_))
    fig.suptitle(f'K-means k={k} | {output_dir.name}\n{mapping}', fontsize=12)
    fig.supxlabel(note, fontsize=9)
    fig.savefig(output_dir / 'kmeans_clusters.png', dpi=170)
    plt.close(fig)
    (output_dir / 'kmeans_visualization.md').write_text(
        '# K-means 군집 시각화\n\n![군집 분할](kmeans_clusters.png)\n\n'
        '- 색상: 군집 번호. X: 실제 실패, 원: 실제 성공, 별: Train에서 학습한 군집 중심.\n'
        '- 왼쪽: Train, 오른쪽: 검증 또는 Test. 검은 테두리: 군집 라벨 예측 오류.\n'
        '- C번호는 성공·실패 라벨이 아닙니다. 대응과 F/S 개수는 Train에서만 결정됩니다.\n'
        '- Fold마다 중심·정규화·군집 번호가 다릅니다. 번호를 Fold 간 직접 비교하지 마세요.\n'
        '- 1~2개 특징은 원래 단위 축과 정규화 거리 기준 분할 영역을 표시합니다.\n'
        '- 3개 이상 특징은 Train 기준 PCA 투영입니다. 색은 전체 특징 공간에서 배정하며 영역은 그리지 않습니다.\n'
        '- cluster_assignments.csv: 전체 에피소드의 군집·예측·오류, cluster_centers.csv: 원 단위 중심.\n'
        '- cluster_info.json: Train 군집별 실제 라벨 개수·라벨 대응·특징 설정·정규화 값.\n'
        '- kmeans_pipeline.joblib: 해당 Fold의 학습된 파이프라인. 그림을 위해 재학습하지 않습니다.\n',
        encoding='utf-8')
    print(f'K-means 시각화 저장: {output_dir / "kmeans_clusters.png"}')

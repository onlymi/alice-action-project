import sys
from pathlib import Path
import json
import tempfile
import unittest

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from models import create_model, ModelConfig
from features.config import FeatureConfig
from kmeans_visualization import save_kmeans_visualization


class KmeansVisualizationTest(unittest.TestCase):
    def test_two_and_three_clusters_export_fitted_state_without_refitting(self):
        X = np.array([[0, 0], [.1, .05], [1, .5], [1.1, .6], [2, 1], [2.1, 1.1]])
        y = np.array([0, 0, 1, 1, 1, 1])
        test = np.array([[.05, .01], [3, 2]])
        train_manifest = pd.DataFrame({'path': [f'episode_{i}.csv' for i in range(6)], 'label': y})
        test_manifest = pd.DataFrame({'path': ['eval0.csv', 'eval1.csv'], 'label': [1, 0]})
        for k in (2, 3):
            with self.subTest(k=k), tempfile.TemporaryDirectory() as directory:
                model = create_model(ModelConfig('kmeans', {'n_clusters': k})).fit(X, y)
                centers = model.named_steps['classifier'].kmeans_.cluster_centers_.copy()
                means = model.named_steps['scaler'].mean_.copy()
                save_kmeans_visualization(model, X, y, train_manifest, test, np.array([1, 0]),
                                          test_manifest, ('wrist', 'arm'), Path(directory), FeatureConfig())
                p = Path(directory)
                self.assertGreater((p / 'kmeans_clusters.png').stat().st_size, 1000)
                np.testing.assert_allclose(model.named_steps['classifier'].kmeans_.cluster_centers_, centers)
                np.testing.assert_allclose(model.named_steps['scaler'].mean_, means)
                points = pd.read_csv(p / 'cluster_assignments.csv')
                np.testing.assert_array_equal(points[points.split == 'valid'].prediction, model.predict(test))
                raw_centers = pd.read_csv(p / 'cluster_centers.csv')
                np.testing.assert_allclose(model.named_steps['scaler'].transform(raw_centers[['wrist', 'arm']].to_numpy()), centers, atol=1e-12)
                info = json.loads((p / 'cluster_info.json').read_text())
                np.testing.assert_array_equal(np.array(info['cluster_class_counts_train']).sum(axis=0), [2, 4])
                np.testing.assert_array_equal(joblib.load(p / 'kmeans_pipeline.joblib').predict(test), model.predict(test))

    def test_projection_is_explicit_for_more_than_two_features(self):
        rng = np.random.default_rng(1)
        X = rng.normal(size=(12, 3)); y = np.tile([0, 1], 6)
        manifest = pd.DataFrame({'path': [f'{i}.csv' for i in range(12)], 'label': y})
        model = create_model(ModelConfig('kmeans')).fit(X, y)
        with tempfile.TemporaryDirectory() as folder:
            save_kmeans_visualization(model, X, y, manifest, X[:2], y[:2], manifest.iloc[:2],
                                      ('a', 'b', 'c'), Path(folder), FeatureConfig())
            info = json.loads((Path(folder) / 'cluster_info.json').read_text())
            self.assertEqual(info['projection'], 'train_pca')
            self.assertIn('no 2D decision regions', info['note'])


if __name__ == '__main__':
    unittest.main()

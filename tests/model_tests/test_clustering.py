"""군집 기반 분류는 Train 라벨과 Train 샘플만 사용합니다."""
import unittest
from unittest.mock import patch

import numpy as np
from sklearn.base import clone

from models import ModelConfig, create_model
from models.clustering import cluster_features


class ClusteringTest(unittest.TestCase):
    def setUp(self):
        self.X = np.array([[0., 0.], [.1, 0.], [0., .1],
                           [5., 5.], [5.1, 5.], [5., 5.1]])
        self.y = np.array([0, 0, 0, 1, 1, 1])

    def test_models_predict_unseen_inputs(self):
        for name in ("kmeans", "gmm", "hierarchical"):
            with self.subTest(name=name):
                model = clone(create_model(ModelConfig(name, {"n_clusters": 2})))
                model.fit(self.X, self.y)
                np.testing.assert_array_equal(
                    model.predict([[.02, .02], [5.02, 5.02]]), [0, 1],
                )
                self.assertEqual(model.named_steps["scaler"].n_samples_seen_, 6)

    def test_only_selected_algorithm_runs(self):
        with patch("models.clustering.gmm.GaussianMixture", side_effect=AssertionError), \
             patch("models.clustering.hierarchical.AgglomerativeClustering", side_effect=AssertionError):
            result = cluster_features(self.X, method="kmeans", n_clusters=2)
        self.assertEqual(set(result), {"kmeans"})

    def test_hierarchical_uses_nearest_train_cluster(self):
        model = create_model(ModelConfig("hierarchical", {"n_clusters": 2}))
        model.fit(self.X, self.y)
        np.testing.assert_array_equal(model.predict([[.08, .01], [5.08, 5.01]]), [0, 1])
        with self.assertRaises(ValueError):
            model.predict([[1., 2., 3.]])


if __name__ == "__main__":
    unittest.main()

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import joblib
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import ExtraTreesClassifier, GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.svm import LinearSVC, NuSVC, SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.base import clone
from sklearn.exceptions import NotFittedError
from sklearn.preprocessing import StandardScaler

from models import ModelConfig, available_models, create_model, model_metadata, register_model
import models.registry as registry
from models.clustering.kmeans import KMeansClassifier
from models.classification.ripper import RipperClassifier


class ModelsTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.X = np.vstack([rng.normal(-1, .3, (16, 2)), rng.normal(1, .3, (16, 2))])
        self.y = np.repeat([0, 1], 16)

    def test_each_model_fit_predict_and_save_reload(self):
        classes = {'lda': LinearDiscriminantAnalysis, 'linear_svm': LinearSVC,
                   'nu_svm': NuSVC, 'rbf_svm': SVC, 'decision_tree': DecisionTreeClassifier,
                   'knn': KNeighborsClassifier, 'kmeans': KMeansClassifier,
                   'logistic_regression': LogisticRegression, 'random_forest': RandomForestClassifier,
                   'extra_trees': ExtraTreesClassifier, 'gaussian_nb': GaussianNB,
                   'gradient_boosting': GradientBoostingClassifier, 'ripper': RipperClassifier}
        for name, cls in classes.items():
            with self.subTest(model=name), tempfile.TemporaryDirectory() as directory:
                config = ModelConfig(name=name)
                model = create_model(config)
                self.assertIsInstance(model.named_steps['classifier'], cls)
                self.assertIsInstance(model.named_steps['scaler'], StandardScaler)
                model.fit(self.X, self.y)
                prediction = model.predict(self.X)
                np.testing.assert_array_equal(prediction, self.y)
                path = Path(directory) / 'model.joblib'
                joblib.dump({'model': model, 'model_config': model_metadata(config)}, path)
                restored = joblib.load(path)
                np.testing.assert_array_equal(restored['model'].predict(self.X), prediction)
                self.assertEqual(restored['model_config']['name'], name)
                json.dumps(restored['model_config'], allow_nan=False)

    def test_new_pipelines_do_not_share_fitted_state(self):
        a = create_model(ModelConfig(name="lda"))
        b = create_model(ModelConfig(name="lda"))
        a.fit(self.X, self.y)
        self.assertFalse(hasattr(b.named_steps['scaler'], 'mean_'))
        np.testing.assert_allclose(a.named_steps['scaler'].mean_, self.X.mean(axis=0))
        a.predict(np.full((2, 2), 1000))
        np.testing.assert_allclose(a.named_steps['scaler'].mean_, self.X.mean(axis=0))

    def test_parameter_override_and_defaults(self):
        config = ModelConfig(name='rbf_svm', parameters={'C': 2, 'gamma': .2})
        metadata = model_metadata(config)
        self.assertEqual(metadata['resolved_parameters']['C'], 2)
        self.assertEqual(metadata['resolved_parameters']['gamma'], .2)
        self.assertEqual(metadata['resolved_parameters']['kernel'], 'rbf')
        self.assertEqual(model_metadata(ModelConfig(name="lda"))['resolved_parameters']['shrinkage'], 'auto')

    def test_decision_tree_defaults_and_parameter_override(self):
        defaults = model_metadata(ModelConfig(name='decision_tree'))['resolved_parameters']
        self.assertEqual(defaults['max_depth'], 3)
        self.assertEqual(defaults['min_samples_leaf'], 2)
        config = ModelConfig(name='decision_tree', parameters={
            'max_depth': 1, 'min_samples_leaf': 4, 'criterion': 'entropy',
        })
        model = create_model(config)
        model.fit(self.X, self.y)
        tree = model.named_steps['classifier']
        self.assertLessEqual(tree.get_depth(), 1)
        self.assertEqual(tree.min_samples_leaf, 4)
        self.assertEqual(tree.criterion, 'entropy')

    def test_json_class_weights_fit_like_integer_weights_and_roundtrip(self):
        for name in ('rbf_svm', 'linear_svm', 'nu_svm', 'decision_tree'):
            with self.subTest(model=name):
                parameters = json.loads('{"class_weight": {"0": 2, "1": 1}}')
                config = ModelConfig(name=name, parameters=parameters)
                actual = create_model(config).fit(self.X, self.y)
                expected = create_model(ModelConfig(name=name, parameters={
                    'class_weight': {0: 2, 1: 1},
                })).fit(self.X, self.y)
                np.testing.assert_array_equal(actual.predict(self.X), expected.predict(self.X))
                np.testing.assert_array_equal(actual.named_steps['classifier'].classes_, [0, 1])
                metadata = model_metadata(config)
                self.assertEqual(metadata['requested_parameters']['class_weight'], {'0': 2, '1': 1})
                self.assertEqual(metadata['resolved_parameters']['class_weight'], {0: 2, 1: 1})
                restored = json.loads(json.dumps(metadata))
                create_model(ModelConfig(name=name, parameters=restored['resolved_parameters'])).fit(self.X, self.y)

    def test_invalid_class_weights_fail_before_training(self):
        for weights in ({'failure': 2}, {'0': 0}, {'0': -1}, {'0': float('nan')},
                        {'0': float('inf')}, {'0': '2'}, {'0': True}, {0: 1, '0': 2}):
            with self.subTest(weights=weights), self.assertRaisesRegex(ValueError, 'class_weight'):
                create_model(ModelConfig(name='rbf_svm', parameters={'class_weight': weights}))

    def test_knn_parameter_override(self):
        model = create_model(ModelConfig(name='knn', parameters={'n_neighbors': 3, 'weights': 'distance'}))
        model.fit(self.X, self.y)
        self.assertEqual(model.named_steps['classifier'].n_neighbors, 3)
        self.assertEqual(model.named_steps['classifier'].weights, 'distance')
        np.testing.assert_array_equal(model.predict(self.X), self.y)

    def test_kmeans_maps_training_labels_and_predict_does_not_refit(self):
        model = KMeansClassifier(n_clusters=2)
        # 군집 번호와 라벨의 숫자가 달라도 Train에서 라벨 대응을 배워야 합니다.
        labels = np.where(self.y == 0, 7, 3)
        model.fit(self.X, labels)
        np.testing.assert_array_equal(model.predict(self.X), labels)
        centers = model.kmeans_.cluster_centers_.copy()
        mapping = model.cluster_classes_.copy()
        model.predict(np.array([[1000., 1000.], [-1000., -1000.]]))
        np.testing.assert_array_equal(model.kmeans_.cluster_centers_, centers)
        np.testing.assert_array_equal(model.cluster_classes_, mapping)
        np.testing.assert_array_equal(model.cluster_class_counts_.sum(axis=0), [16, 16])

    def test_kmeans_ties_and_empty_clusters(self):
        X = np.arange(8).reshape(4, 2)
        with patch('models.clustering.kmeans.KMeans') as estimator:
            estimator.return_value.fit_predict.return_value = np.array([0, 0, 0, 0])
            model = KMeansClassifier(n_clusters=2).fit(X, [0, 1, 1, 1])
            np.testing.assert_array_equal(model.cluster_classes_, [1, 1])
            model = KMeansClassifier(n_clusters=2).fit(X, [0, 0, 1, 1])
            np.testing.assert_array_equal(model.cluster_classes_, [0, 0])

    def test_kmeans_clone_unfitted_and_feature_validation(self):
        model = KMeansClassifier(n_clusters=3, n_init=4)
        copied = clone(model)
        assert isinstance(copied, KMeansClassifier)
        self.assertEqual(copied.get_params(), model.get_params())
        with self.assertRaises(NotFittedError):
            model.predict(self.X)
        model.fit(self.X, self.y)
        with self.assertRaises(ValueError):
            model.predict(np.ones((2, 3)))
        with self.assertRaises(ValueError):
            KMeansClassifier(n_clusters=100).fit(self.X, self.y)

    def test_unknown_models_and_parameters(self):
        for config in (None, ModelConfig(name=''), ModelConfig(name='   ')):
            with self.assertRaisesRegex(ValueError, '모델을 선택하세요'):
                create_model(config)
        with self.assertRaisesRegex(ValueError, '알 수 없는 모델'):
            create_model(ModelConfig(name='unknown'))
        with self.assertRaisesRegex(ValueError, '파라미터'):
            create_model(ModelConfig(name='linear_svm', parameters={'gamma': .2}))
        with self.assertRaisesRegex(ValueError, 'kernel'):
            create_model(ModelConfig(name='rbf_svm', parameters={'kernel': 'linear'}))

    def test_register_new_model_without_training_code_change(self):
        with patch.dict(registry._REGISTRY):
            register_model('dummy_test', lambda **params: DummyClassifier(**params), '테스트 모델')
            self.assertIn('dummy_test', available_models())
            model = create_model(ModelConfig(name='dummy_test', parameters={'strategy': 'most_frequent'}))
            model.fit(self.X, self.y)
            self.assertEqual(np.asarray(model.predict(self.X)).shape, self.y.shape)
            with self.assertRaisesRegex(ValueError, '이미 등록'):
                register_model('dummy_test', DummyClassifier, '중복')
            with self.assertRaisesRegex(ValueError, '모델 이름'):
                register_model('../bad', DummyClassifier, '잘못된 이름')


if __name__ == '__main__':
    unittest.main()

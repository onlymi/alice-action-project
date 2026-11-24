import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import joblib
import numpy as np
from sklearn.dummy import DummyClassifier
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.svm import LinearSVC, NuSVC, SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from models import ModelConfig, available_models, create_model, model_metadata, register_model
import models.registry as registry


class ModelsTest(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.X = np.vstack([rng.normal(-1, .3, (16, 2)), rng.normal(1, .3, (16, 2))])
        self.y = np.repeat([0, 1], 16)

    def test_each_model_fit_predict_and_save_reload(self):
        classes = {'lda': LinearDiscriminantAnalysis, 'linear_svm': LinearSVC,
                   'nu_svm': NuSVC, 'rbf_svm': SVC, 'decision_tree': DecisionTreeClassifier}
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
        a = create_model(ModelConfig())
        b = create_model(ModelConfig())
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
        self.assertEqual(model_metadata(ModelConfig())['resolved_parameters']['shrinkage'], 'auto')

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

    def test_unknown_models_and_parameters(self):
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
            self.assertEqual(model.predict(self.X).shape, self.y.shape)
            with self.assertRaisesRegex(ValueError, '이미 등록'):
                register_model('dummy_test', DummyClassifier, '중복')
            with self.assertRaisesRegex(ValueError, '모델 이름'):
                register_model('../bad', DummyClassifier, '잘못된 이름')


if __name__ == '__main__':
    unittest.main()

"""산점도의 명시적 config 선택과 CLI 우선순위 검사."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from visualization import scatter


class ScatterSelectionTest(unittest.TestCase):
    def test_group_and_model_are_required_without_csv(self):
        for group, model in [(None, None), ('', 'lda'), ('arm', None), ('arm', '  ')]:
            with self.assertRaisesRegex(ValueError, '선택하세요'):
                scatter.find_input(group=group, model=model)
        with self.assertRaises(ValueError):
            scatter.find_input(group='../bad', model='lda')

    def test_latest_result_uses_selected_keys(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(scatter, 'ROOT', Path(folder)):
            root = Path(folder) / 'outputs/data1/baseline/batch_cv'
            for run, group, model in [('20260101', 'custom_group', 'knn_3'),
                                       ('20260102', 'custom_group', 'knn_3'),
                                       ('20260103', 'C_wrist_arm', 'rbf_svm')]:
                p = root / run / group / model / 'oof_predictions.csv'
                p.parent.mkdir(parents=True);p.write_text('')
            expected = (root / '20260102/custom_group/knn_3/oof_predictions.csv').resolve()
            self.assertEqual(scatter.find_input(group='custom_group', model='knn_3'), expected)
            self.assertEqual(scatter.find_input(csv_path=expected), expected)

    def test_config_and_cli_selection_without_drawing(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = Path(folder) / 'local.json'
            settings.write_text(json.dumps({'scatter': {'group': 'my_group', 'model': 'knn_5'}}))
            with patch.dict(os.environ, {'ALICE_EXPERIMENT_CONFIG': str(settings)}):
                for flags, expected in [([], ('my_group', 'knn_5')),
                                        (['--model', 'lda'], ('my_group', 'lda')),
                                        (['--group', 'other', '--model', 'knn_3'], ('other', 'knn_3'))]:
                    with patch.object(sys, 'argv', ['scatter', *flags]), patch.object(scatter, 'find_input', side_effect=RuntimeError('selected')) as finder:
                        with self.assertRaisesRegex(RuntimeError, 'selected'):
                            scatter.main()
                        self.assertEqual(finder.call_args.args[2:], expected)

    def test_missing_selection_exits_before_output_creation(self):
        with tempfile.TemporaryDirectory() as folder:
            settings = Path(folder) / 'local.json';settings.write_text('{}')
            output = Path(folder) / 'output'
            with patch.dict(os.environ, {'ALICE_EXPERIMENT_CONFIG': str(settings)}), patch.object(sys, 'argv', ['scatter', '--output-dir', str(output)]):
                with self.assertRaises(SystemExit) as exit:
                    scatter.main()
                self.assertEqual(exit.exception.code, 2)
                self.assertFalse(output.exists())


if __name__ == '__main__':
    unittest.main()

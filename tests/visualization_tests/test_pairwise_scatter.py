import json
from pathlib import Path
import re
import tempfile
import unittest

import pandas as pd

from visualization.pairwise import feature_columns, choose_features, save_pairwise_reports
from visualization.scatter import load_points


class PairwiseScatterTest(unittest.TestCase):
    def test_group_feature_order_and_explicit_subset(self):
        columns = ['path', 'label', 'b', 'a', 'c', 'prediction', 'fold']
        snapshot = {'feature_groups': {'group': ['a', 'b', 'c']}}
        self.assertEqual(feature_columns(columns, snapshot, 'group'), ['a', 'b', 'c'])
        self.assertEqual(feature_columns(columns), ['b', 'a', 'c'])
        self.assertEqual(choose_features(['a', 'b', 'c'], ['c', 'a']), ['c', 'a'])
        for selected in ([], ['a'], ['a', 'a'], ['a', 'missing']):
            with self.assertRaises(ValueError):
                choose_features(['a', 'b', 'c'], selected)

    def test_feature_columns_rejects_non_string_inputs_before_plotting(self):
        for columns in (pd.Index(["path", 1]), pd.Index(["path", " "])):
            with self.subTest(columns=columns), self.assertRaisesRegex(ValueError, "컬럼 이름"):
                feature_columns(columns)
        snapshot = {"feature_groups": {"group": ["a", 1]}}
        with self.assertRaisesRegex(ValueError, "특징 목록"):
            feature_columns(["path", "a", "b"], snapshot, "group")

    def test_all_pairs_paginated_without_per_pair_images(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            csv = path / 'oof.csv'
            pd.DataFrame({'path': ['episode_1.csv', 'episode_2.csv', 'episode_3.csv'],
                          'label': [0, 1, 1], 'prediction': [1, 1, 0], 'fold': [1, 2, 3],
                          'a': [-1, 0, 1], 'b': [0, 1, 1], 'c': [3, 4, 5], 'd': [.1, .2, .3]}).to_csv(csv, index=False)
            df = load_points(csv)
            info = save_pairwise_reports(df, ['a', 'b', 'c', 'd'], path, 'Pair test', {}, pairs_per_page=4)
            self.assertEqual(info, {'pair_count': 6, 'page_count_per_pdf': 2})
            index = pd.read_csv(path / 'pair_index.csv')
            self.assertEqual(len(index), 6)
            self.assertEqual(len(index[['x_feature', 'y_feature']].drop_duplicates()), 6)
            self.assertEqual(index.pdf_page.to_list(), [1, 1, 1, 1, 2, 2])
            self.assertEqual(len(list(path.glob('*.pdf'))), 2)
            self.assertEqual(len(list(path.glob('*.png'))), 2)
            for pdf in path.glob('*.pdf'):
                self.assertEqual(len(re.findall(rb'/Type\s*/Page\b', pdf.read_bytes())), 2)


if __name__ == '__main__':
    unittest.main()

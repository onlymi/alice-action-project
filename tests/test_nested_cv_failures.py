"""Fold 평가 전 실패도 후보 결과에 안전하게 기록하는지 검증합니다."""
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import sys
import tempfile
import unittest

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from augmentation.config import AugmentationConfig
from training.nested_cv.final import select_and_fit_final


class NestedCVFailuresTest(unittest.TestCase):
    def test_failure_before_first_fold_records_empty_scores(self):
        groups = {'statistics': {'features': ['statistics'], 'augmentation_enabled': True}}
        with tempfile.TemporaryDirectory() as directory, \
                patch('training.nested_cv.final.experiment_settings', return_value=nullcontext()), \
                patch('training.nested_cv.final.save_candidate_matrices') as report:
            with self.assertRaisesRegex(ValueError, '성공한 최종 후보가 없습니다'):
                select_and_fit_final(
                    SimpleNamespace(USE_CUSTOM_FEATURES=False), pd.DataFrame(), [], {},
                    groups, {'lda': object()}, AugmentationConfig(), Path(directory),
                )
            row = report.call_args.args[0][0]
            self.assertEqual(row['status'], 'failed')
            self.assertEqual(row['fold_scores'], [])
            self.assertIn('통계 특징', row['error'])

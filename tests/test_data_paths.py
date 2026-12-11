"""데이터 이동 이후 기존 결과 경로와 데이터셋 구분을 검증합니다."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from experiment.paths import PROJECT_ROOT, resolve_episode_path, episode_comparison_id


class DataPathsTest(unittest.TestCase):
    def test_old_paths_resolve_to_dataset_directories(self):
        for old, new in (
            ('data/raw/fail/episode_000001.csv', 'data/raw/data1/fail/episode_000001.csv'),
            ('data/raw/success/episode_000003.csv', 'data/raw/data1/success/episode_000003.csv'),
            ('data/raw/26_2_machinelearning_2nd_data/data/success/episode_000003.csv',
             'data/raw/data2/success/episode_000003.csv'),
            ('data/raw/video/episode_000001.mp4', 'data/raw/data1/video/episode_000001.mp4'),
        ):
            with self.subTest(old=old):
                self.assertEqual(resolve_episode_path(old), PROJECT_ROOT / new)
                self.assertEqual(resolve_episode_path(PROJECT_ROOT / old), PROJECT_ROOT / new)

    def test_comparison_matches_historical_path_and_separates_datasets(self):
        historical = episode_comparison_id('data/raw/fail/episode_000001.csv')
        self.assertEqual(historical, episode_comparison_id('data/raw/data1/fail/episode_000001.csv'))
        self.assertNotEqual(historical, episode_comparison_id('data/raw/data2/fail/episode_000001.csv'))

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

from experiment.dataset import read_dataset_config

DATASET_CONFIG = read_dataset_config()
RAW_DIR = DATASET_CONFIG.raw_path
SPLIT_DIR = DATASET_CONFIG.split_path

SEED = DATASET_CONFIG.seed
N_SPLITS = DATASET_CONFIG.n_splits

# 정답 라벨
LABELS = {
    "success": 1,
    "fail": 0,
}

# 원본 에피소드 개수
EXPECTED_COUNTS = DATASET_CONFIG.expected_counts

# 각 클래스에서 최종 Test로 보관할 개수
TEST_COUNTS = DATASET_CONFIG.test_counts
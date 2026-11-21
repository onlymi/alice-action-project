from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_DIR = PROJECT_ROOT / "data" / "raw"
SPLIT_DIR = PROJECT_ROOT / "data" / "splits"

SEED = 42
N_SPLITS = 5

# 정답 라벨
LABELS = {
    "success": 1,
    "fail": 0,
}

# 원본 에피소드 개수
EXPECTED_COUNTS = {
    "success": 27,
    "fail": 21,
}

# 각 클래스에서 최종 Test로 보관할 개수
TEST_COUNTS = {
    "success": 4,
    "fail": 4,
}
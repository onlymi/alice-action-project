"""개인 설정에서 독립적인 테스트 환경."""

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
os.environ["ALICE_EXPERIMENT_CONFIG"] = str(ROOT / "tests" / "fixtures" / "experiment.json")

"""실행 결과의 내용과 현재 실험 입력이 일치하는지 확인합니다."""

import json
import platform
import sys
from importlib.metadata import distributions
from pathlib import Path

import pandas as pd

from .cache import digest_file, digest_value


def fingerprint_code(project_root):
    project_root = Path(project_root)
    sources = sorted((project_root / "src").rglob("*.py"))
    sources += [project_root / "requirements.txt", project_root / "pyproject.toml",
                project_root / "alice_m1_urdf/alice_m1.urdf"]
    return digest_value({
        "source_code": [(str(p.relative_to(project_root)), digest_file(p)) for p in sources],
        "python": sys.version,
        "platform": platform.platform(),
        "packages": sorted((dist.metadata.get("Name", ""), dist.version) for dist in distributions()),
    })


def fingerprint_inputs(project_root, split_dir, raw_dir, feature_config, dataset_config, *, code_fingerprint=None):
    project_root = Path(project_root)
    manifests = sorted(Path(split_dir).rglob("*.csv"))
    raw_files = sorted(Path(raw_dir).glob("*/*.csv"))
    return digest_value({
        "code": code_fingerprint or fingerprint_code(project_root),
        "manifests": [(str(p.relative_to(split_dir)), digest_file(p)) for p in manifests],
        "raw": [(str(p.relative_to(raw_dir)), digest_file(p)) for p in raw_files],
        "feature_config": feature_config,
        "dataset_config": dataset_config,
    })


def result_files(directory):
    files = sorted(path for path in Path(directory).rglob("*") if path.is_file())
    for audit in Path(directory).rglob("augmented_train_features.csv"):
        for series in pd.read_csv(audit)["augmented_path"]:
            copy_dir = Path(series).parent
            files.extend(path for path in copy_dir.iterdir() if path.is_file())
    return {str(path.resolve()): digest_file(path) for path in files}


def validate_completion(marker, fingerprint, required_files):
    marker = Path(marker)
    if not marker.is_file():
        return False
    record = json.loads(marker.read_text(encoding="utf-8"))
    if record["fingerprint"] != fingerprint:
        raise ValueError(f"완료 결과의 입력이 현재 설정과 다릅니다: {marker}")
    files = record["files"]
    if not all(any(Path(path).as_posix().endswith('/' + name) for path in files) for name in required_files):
        raise ValueError(f"완료 결과에 필수 파일이 없습니다: {marker}")
    for path, expected in files.items():
        if not Path(path).is_file() or digest_file(path) != expected:
            raise ValueError(f"완료 결과 파일이 누락되었거나 변경되었습니다: {path}")
    return True

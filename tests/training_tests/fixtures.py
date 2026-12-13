"""작은 합성 특징 배열로 분할과 모델 학습 흐름을 검증하는 입력."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold


def development_folds(folder: Path, *, n_fail: int, n_success: int, n_splits: int) -> pd.DataFrame:
    folder.mkdir()
    labels = [0] * n_fail + [1] * n_success
    development = pd.DataFrame({
        "path": [str((folder / f"episode_{i:06}.csv").resolve()) for i in range(len(labels))],
        "label": labels,
    })
    for path in development.path:
        Path(path).touch()
    development.to_csv(folder / "development.csv", index=False)
    splitter = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
    for fold, (train, valid) in enumerate(splitter.split(development, labels), 1):
        target = folder / f"fold_{fold}"
        target.mkdir()
        development.iloc[train].to_csv(target / "train.csv", index=False)
        development.iloc[valid].to_csv(target / "valid.csv", index=False)
    return development


def synthetic_features(manifest: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    numbers = np.array([int(Path(path).stem.split("_")[-1]) for path in manifest.path])
    return numbers.astype(float).reshape(-1, 1), manifest.label.to_numpy(dtype=int)

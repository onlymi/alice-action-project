"""동일한 Development 분할의 OOF 예측을 에피소드별로 비교합니다."""

import json
from pathlib import Path

import pandas as pd

from experiment.paths import PROJECT_ROOT, episode_comparison_id

CHANGE_TYPES = (
    "newly_detected_failure", "newly_missed_failure",
    "new_success_false_alarm", "resolved_success_false_alarm",
)


def resolve_oof_reference(path: str | Path) -> Path:
    path = Path(path).expanduser()
    return (PROJECT_ROOT / path).resolve()


def read_oof_predictions(path: Path) -> pd.DataFrame:
    columns = ["path", "label", "prediction", "fold"]
    try:
        rows = pd.read_csv(path, usecols=columns)
    except (ValueError, OSError) as exc:
        raise ValueError(f"OOF 결과를 읽을 수 없습니다: {path}: {exc}") from exc
    if rows.empty or rows.isna().any().any() or rows["path"].astype(str).str.strip().eq("").any():
        raise ValueError(f"OOF 결과가 비어 있거나 누락값이 있습니다: {path}")
    if not pd.Series(rows["label"]).isin([0, 1]).all() or not pd.Series(rows["prediction"]).isin([0, 1]).all():
        raise ValueError(f"OOF의 실제값과 예측값은 0 또는 1이어야 합니다: {path}")
    if not pd.Series(rows["fold"]).isin(range(1, 6)).all():
        raise ValueError(f"OOF의 Fold는 1~5여야 합니다: {path}")
    rows["episode_id"] = rows["path"].map(episode_comparison_id)
    if rows["episode_id"].duplicated().any():
        raise ValueError(f"OOF에 중복된 에피소드 ID가 있습니다: {path}")
    return rows.set_index("episode_id").sort_index()


def save_oof_comparison(reference_path: Path, candidate_path: Path, output_dir: Path) -> dict[str, int]:
    reference = read_oof_predictions(reference_path)
    candidate = read_oof_predictions(candidate_path)
    if not reference.index.equals(candidate.index):
        raise ValueError("기준과 새 OOF의 에피소드 ID 목록이 다릅니다.")
    for column in ("label", "fold"):
        if not pd.Series(reference[column]).eq(pd.Series(candidate[column])).all():
            raise ValueError(f"기준과 새 OOF의 {column} 값이 일치하지 않습니다.")

    comparison = candidate[["label", "fold"]].copy()
    comparison["reference_prediction"] = reference["prediction"]
    comparison["candidate_prediction"] = candidate["prediction"]
    comparison["change"] = "unchanged"
    changed = reference["prediction"].ne(candidate["prediction"])
    failure = candidate["label"].eq(0)
    now_correct = candidate["label"].eq(candidate["prediction"])
    masks = (failure & now_correct, failure & ~now_correct,
             ~failure & ~now_correct, ~failure & now_correct)
    for change, mask in zip(CHANGE_TYPES, masks):
        comparison.loc[changed & mask, "change"] = change
    counts = {key: int(pd.Series(comparison["change"]).eq(key).sum()) for key in (*CHANGE_TYPES, "unchanged")}
    output_dir.mkdir(parents=True, exist_ok=True)
    comparison.to_csv(output_dir / "oof_episode_comparison.csv")
    (output_dir / "oof_episode_comparison_summary.json").write_text(
        json.dumps({
            "reference_oof": str(reference_path.resolve()),
            "candidate_oof": str(candidate_path.resolve()),
            "episodes": len(comparison),
            **counts,
        }, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return counts

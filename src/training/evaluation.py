"""실행 모드와 평가 데이터의 출처를 결과 폴더에 기록합니다."""

import json
from pathlib import Path


def save_evaluation_config(
    output_dir: Path,
    *,
    protocol: str,
    evaluation_split: str,
    model_source: str,
    manifest_path: Path,
    evaluated_episodes: int,
    dataset: str,
    **details: object,
) -> None:
    metadata = {
        "protocol": protocol,
        "evaluation_split": evaluation_split,
        "model_source": model_source,
        "manifest_path": str(manifest_path.resolve()),
        "evaluated_episodes": evaluated_episodes,
        "dataset": dataset,
        **details,
    }
    (output_dir / "evaluation_config.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )

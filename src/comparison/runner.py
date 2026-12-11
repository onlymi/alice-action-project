"""기존 run_cv를 재사용하는 특징 그룹 × 모델 비교 실행기."""
from contextlib import contextmanager, redirect_stdout, redirect_stderr
from dataclasses import asdict, replace
from datetime import datetime
import json
from pathlib import Path
import re
import sys
import traceback
from time import perf_counter

import pandas as pd

from comparison.config import FEATURE_GROUPS, MODEL_VARIANTS
from comparison.oof import CHANGE_TYPES, save_oof_comparison
from comparison.report import configuration_sections
from features.inputs import active_motion_feature_names
from models import model_metadata


def select_entries(entries, selected, kind):
    names = list(entries) if selected is None else selected
    if not names:
        field = 'batch.feature_groups' if kind == '특징 그룹' else 'batch.models'
        raise ValueError(f'{field}가 비어 있습니다. {kind}을 선택하세요.')
    if len(names) != len(set(names)):
        raise ValueError(f"{kind}: 하나 이상 중복 없이 선택하세요.")
    unknown = set(names) - entries.keys()
    if unknown:
        raise ValueError(f"{kind}: 알 수 없는 선택 {sorted(unknown)}")
    if any(not re.fullmatch(r"[A-Za-z0-9_-]+", name) for name in names):
        raise ValueError(f"{kind}: 키는 영문·숫자·밑줄·하이픈만 허용합니다.")
    return {name: entries[name] for name in names}


@contextmanager
def experiment_settings(baseline, features, model):
    """기존 단일 실행 함수를 그대로 사용하고 설정을 예외 발생 시에도 복구합니다."""
    keys = ("MODEL_CONFIG", "USE_CUSTOM_FEATURES", "FEATURE_MODE",
            "FEATURE_VERSION", "ACTIVE_FEATURE_NAMES")
    previous = {key: getattr(baseline, key) for key in keys}
    try:
        baseline.MODEL_CONFIG = model
        if not features or any(not name.strip() for name in features):
            raise ValueError("특징을 선택하세요. batch.feature_groups의 각 그룹에 사용할 특징을 지정하세요.")
        baseline.USE_CUSTOM_FEATURES = tuple(features) != ("statistics",)
        baseline.FEATURE_MODE = "custom" if baseline.USE_CUSTOM_FEATURES else "statistics"
        baseline.FEATURE_VERSION = ("motion_v3" if baseline.USE_CUSTOM_FEATURES else
                                    "statistics_working_hand_v1" if baseline.FEATURE_CONFIG.hand == "auto" else "statistics_v1")
        baseline.ACTIVE_FEATURE_NAMES = active_motion_feature_names(
            features, baseline.FEATURE_CONFIG.source
        ) if baseline.USE_CUSTOM_FEATURES else tuple(
            f"{stat}__{column}" for stat in ("mean", "std", "min", "max")
            for column in baseline.STAT_JOINT_COLUMNS
        )
        yield
    finally:
        for key, value in previous.items():
            setattr(baseline, key, value)


def save_summary(rows, groups, models, output_dir, metrics, snapshot):
    summary = pd.DataFrame(rows)
    summary.to_csv(output_dir / "summary.csv", index=False)
    fold_scores = {
        (row['feature_group'], row['model_variant']): pd.read_csv(
            output_dir / row['feature_group'] / row['model_variant'] / 'cv_metrics.csv'
        )
        for row in rows if row['status'] == 'success'
    }
    lines = ["# 특징 그룹 × 모델 5-fold CV", "",
             "각 셀의 첫 줄은 Fold 점수의 평균 ± 표본 표준편차, 둘째 줄은 관측된 Fold 점수의 최소~최대입니다. "
             "이 범위는 미래 성능의 보장 구간이 아닙니다. 실패 원인은 summary.csv와 개별 로그에 기록합니다.", ""]
    for metric in metrics:
        matrix = pd.DataFrame("미실행", index=list(groups), columns=list(models))
        matrix.index.name = "feature_group"
        for row in rows:
            matrix.loc[row['feature_group'], row['model_variant']] = (
                f"{row[metric + '_mean']:.4f} ± {row[metric + '_std']:.4f}"
                if row['status'] == 'success' else "실패"
            )
        matrix.to_csv(output_dir / f"matrix_{metric}.csv")
        # 줄바꿈과 범위는 Markdown 보고서에만 추가합니다. CSV 형식은 유지합니다.
        report_matrix = matrix.copy()
        for (group, model), scores in fold_scores.items():
            report_matrix.loc[group, model] += (
                f"<br>범위: {scores[metric].min():.4f}~{scores[metric].max():.4f}"
            )
        lines += [f"## {metric}", "",
                  "| 특징 묶음 | " + " | ".join(models) + " |",
                  "|---|" + "---|" * len(models)]
        lines += ["| " + str(name) + " | " + " | ".join(report_matrix.loc[name]) + " |" for name in groups]
        lines.append("")
    cluster_reports = []
    for row in rows:
        if row['model'] != 'kmeans':
            continue
        folder = output_dir / row['feature_group'] / row['model_variant']
        links = [f"[{report.parent.name}]({report.relative_to(output_dir).as_posix()})"
                 for report in sorted(folder.glob('fold_*/kmeans_visualization.md'))]
        if links:
            cluster_reports.append(f"- {row['feature_group']} / {row['model_variant']}: " + ', '.join(links))
    if cluster_reports:
        lines += ['## K-means Fold별 군집 그림', '', *cluster_reports, '']
    lines += configuration_sections(snapshot)
    if snapshot.get("oof_reference_csv"):
        lines += [
            "## 기준 대비 에피소드별 OOF 변화", "",
            f"기준 CSV는 `{snapshot['oof_reference_csv']}`입니다.", "",
            "| 특징 그룹 | 모델 | 새로 탐지한 실패 | 새로 놓친 실패 | 새 성공 오경보 | 해소된 성공 오경보 |",
            "|---|---|---:|---:|---:|---:|",
        ]
        for row in rows:
            if row["status"] == "success":
                counts = " | ".join(str(row[key]) for key in CHANGE_TYPES)
                lines.append(f"| {row['feature_group']} | {row['model_variant']} | {counts} |")
        lines.append("")
    (output_dir / "comparison.md").write_text("\n".join(lines), encoding="utf-8")


def run_batch_cv(baseline, group_names=None, model_names=None, *, oof_reference=None):
    started_at = datetime.now().astimezone()
    started_clock = perf_counter()
    entries = select_entries(FEATURE_GROUPS, group_names, "특징 그룹")
    from augmentation.config import read_augmentation, augmentation_settings
    from experiment.settings import validate_feature_group
    common_augmentation = read_augmentation()
    groups = {}
    group_augmentation = {}
    for name, value in entries.items():
        value = validate_feature_group(value, f'batch.feature_groups.{name}')
        groups[name] = value['features'] if isinstance(value, dict) else value
        group_augmentation[name] = replace(
            common_augmentation, enabled=value['augmentation_enabled']
        ) if isinstance(value, dict) else common_augmentation
    models = select_entries(MODEL_VARIANTS, model_names, "모델")
    # 설정 오류는 학습 전에 검출합니다.
    for group_name, features in groups.items():
        if group_augmentation[group_name].enabled and tuple(features) == ('statistics',):
            raise ValueError(f'{group_name}: 시계열 증강은 custom 동작 특징에서만 지원합니다.')
        for model in models.values():
            with experiment_settings(baseline, features, model):
                baseline.validate_feature_settings()
                model_metadata(model)
    output_dir = baseline.OUTPUT_ROOT / "batch_cv" / datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output_dir.mkdir(parents=True, exist_ok=False)
    status = "failed"
    try:
        config = {
            "feature_groups": {
                name: active_motion_feature_names(features, baseline.FEATURE_CONFIG.source)
                if tuple(features) != ("statistics",) else features
                for name, features in groups.items()
            },
            "models": {name: model_metadata(model) for name, model in models.items()},
            "feature_config": asdict(baseline.FEATURE_CONFIG),
            "robot_metadata": baseline.robot_metadata(),
            "split_dir": str(baseline.SPLIT_DIR),
        }
        config['augmentation'] = asdict(common_augmentation)
        config['dataset'] = asdict(baseline.DATASET_CONFIG)
        if oof_reference is not None:
            config['oof_reference_csv'] = str(oof_reference)
        config['group_augmentation'] = {name: asdict(value) for name, value in group_augmentation.items()}
        (output_dir / "batch_config.json").write_text(
            json.dumps(config, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        rows = []
        total = len(groups) * len(models)
        print(f"특징 {len(groups)}그룹 × 모델 {len(models)}개 = {total}개 CV 실험")
        for group_name, features in groups.items():
            for model_name, model in models.items():
                folder = output_dir / group_name / model_name
                folder.mkdir(parents=True)
                row = {"feature_group": group_name, "model_variant": model_name,
                       "model": model.name, "status": "failed", "error": "",
                       "augmentation_enabled": group_augmentation[group_name].enabled}
                print(f"\n[{len(rows) + 1}/{total}] {group_name} × {model_name}")
                with augmentation_settings(group_augmentation[group_name]), experiment_settings(baseline, features, model), (folder / "experiment_log.md").open("w", encoding="utf-8") as log:
                    with redirect_stdout(baseline.Tee(sys.stdout, log)), redirect_stderr(baseline.Tee(sys.stderr, log)):
                        try:
                            (folder / 'augmentation_config.json').write_text(
                                json.dumps(asdict(group_augmentation[group_name]), ensure_ascii=False, indent=2), encoding='utf-8')
                            (folder / "model_config.json").write_text(
                                json.dumps(model_metadata(model), ensure_ascii=False, indent=2), encoding="utf-8")
                            baseline.print_experiment_settings()
                            baseline.run_cv(folder)
                            if oof_reference is not None:
                                row.update(save_oof_comparison(
                                    oof_reference, folder / "oof_predictions.csv", folder,
                                ))
                            scores = pd.read_csv(folder / "cv_metrics.csv")
                            oof = pd.read_csv(folder / "oof_metrics.csv").iloc[0]
                            for metric in baseline.METRIC_NAMES:
                                row[metric + "_mean"] = scores[metric].mean()
                                row[metric + "_std"] = scores[metric].std(ddof=1)
                                row["oof_" + metric] = float(oof[metric])
                            row["status"] = "success"
                        except Exception as exc:
                            row["error"] = f"{type(exc).__name__}: {exc}"
                            traceback.print_exc()
                rows.append(row)
                save_summary(rows, groups, models, output_dir, baseline.METRIC_NAMES, config)
        failures = sum(row['status'] != 'success' for row in rows)
        print(f"\n비교 결과: {output_dir / 'comparison.md'} (성공 {total - failures}, 실패 {failures})")
        status = "partial_failure" if failures else "success"
        return 1 if failures else 0
    except KeyboardInterrupt:
        status = "interrupted"
        raise
    finally:
        finished_at = datetime.now().astimezone()
        elapsed = perf_counter() - started_clock
        timing = {
            "status": status,
            "started_at": started_at.isoformat(timespec="seconds"),
            "finished_at": finished_at.isoformat(timespec="seconds"),
            "elapsed_seconds": elapsed,
        }
        (output_dir / "batch_runtime.json").write_text(
            json.dumps(timing, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
        with (output_dir / "comparison.md").open("a", encoding="utf-8") as report:
            report.write(
                "\n\n## batch-cv 전체 실행 시간\n\n"
                f"- 상태: {status}\n"
                f"- 시작 시각: {timing['started_at']}\n"
                f"- 종료 시각: {timing['finished_at']}\n"
                f"- 전체 소요 시간: {elapsed:.2f}초 ({elapsed / 60:.2f}분)\n"
                "- 설정 검증, 모든 CV 조합 및 비교 보고서 생성에 걸린 시간입니다.\n")
        print(f"batch-cv 전체 소요 시간: {elapsed:.2f}초 ({elapsed / 60:.2f}분)")

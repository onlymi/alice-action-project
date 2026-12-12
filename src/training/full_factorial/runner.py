"""Data1 전체 조합의 개별 실행과 재개 가능한 배치 실행."""

from contextlib import redirect_stderr, redirect_stdout
from dataclasses import asdict
from datetime import datetime
import fcntl
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import time
import traceback
import uuid

from augmentation.config import augmentation_settings
from augmentation.randomness import episode_key
from comparison.runner import experiment_settings
from experiment.paths import PROJECT_ROOT
from models import model_metadata
from training.cv.runner import run_cv
from training.test.runner import run_final_test

from .cache import cached_augment_train, digest_value
from .conditions import SEEDS, all_conditions
from .provenance import fingerprint_code, fingerprint_inputs, result_files, validate_completion
from .splits import prepare_partition, read_partition

OUTPUT_ROOT = PROJECT_ROOT / "outputs/data1/full_factorial"
RAW_DIR = PROJECT_ROOT / "data/raw/data1_sim"
SEED_42_DIR = PROJECT_ROOT / "data/splits_data1_sim"


def _write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def _write_completion(path, value):
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            json.dump(value, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
            os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def _required(phase):
    if phase == "cv":
        return ("cv_metrics.csv", "oof_metrics.csv", "oof_predictions.csv", "evaluation_config.json",
                *(f"fold_{fold}/fit_parameters.json" for fold in range(1, 6)))
    return ("test_metrics.csv", "test_predictions.csv", "model.joblib", "evaluation_config.json",
            "fit_parameters.json")


def _condition_fingerprint(condition, seed_fingerprint):
    return digest_value({
        "inputs": seed_fingerprint,
        "condition": asdict(condition),
        "features": condition.features,
        "model": model_metadata(condition.model_config),
        "augmentation": asdict(condition.augmentation),
    })


def _marker(condition, phase):
    return OUTPUT_ROOT / f"seed_{condition.seed}" / condition.key / phase / "complete.json"


def _complete(condition, phase, seed_fingerprint):
    return validate_completion(
        _marker(condition, phase), _condition_fingerprint(condition, seed_fingerprint), _required(phase)
    )


def _append_fit_event(condition, phase, attempt, fold):
    path = OUTPUT_ROOT / "fit_events.jsonl"
    event = {
        "time": datetime.now().astimezone().isoformat(),
        "seed": condition.seed,
        "condition": condition.key,
        "phase": phase,
        "attempt": attempt,
        "fold": fold,
    }
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(event, ensure_ascii=False) + "\n")
        stream.flush()
        os.fsync(stream.fileno())


def _run_one(baseline, condition, phase, split_dir, seed_fingerprint, code_fingerprint, execution_kind):
    fingerprint = _condition_fingerprint(condition, seed_fingerprint)
    marker = _marker(condition, phase)
    if _complete(condition, phase, seed_fingerprint):
        print(f"기존 완료 결과 재사용: {marker}")
        return

    development, test, folds = read_partition(split_dir, RAW_DIR)
    test_ids = {episode_key(path) for path in test.path}
    development_ids = {episode_key(path) for path in development.path}

    def augment(manifest, X, y, feature_config, feature_names, config, fold, output_dir):
        if fold is None:
            allowed, held_out = development_ids, test_ids
        else:
            train, valid = folds[fold - 1]
            allowed = {episode_key(path) for path in train.path}
            held_out = test_ids | {episode_key(path) for path in valid.path}
        return cached_augment_train(
            manifest, X, y, feature_config, feature_names, config, output_dir,
            cache_root=OUTPUT_ROOT / "cache", code_fingerprint=code_fingerprint,
            allowed_ids=allowed, held_out_ids=held_out,
        )

    attempt = uuid.uuid4().hex
    attempt_dir = marker.parent / f"attempt_{attempt}"
    attempt_dir.mkdir(parents=True, exist_ok=False)
    started = datetime.now().astimezone()
    clock = time.perf_counter()
    status = "failed"
    previous_split = baseline.SPLIT_DIR
    try:
        baseline.SPLIT_DIR = split_dir
        with experiment_settings(baseline, condition.features, condition.model_config):
            baseline.validate_feature_settings()
            snapshot = {
                "condition": asdict(condition),
                "feature_names": baseline.ACTIVE_FEATURE_NAMES,
                "feature_config": asdict(baseline.FEATURE_CONFIG),
                "dataset": asdict(baseline.DATASET_CONFIG),
                "split_dir": str(split_dir),
                "augmentation": asdict(condition.augmentation),
                "model": model_metadata(condition.model_config),
                "fingerprint": fingerprint,
                "execution_code_fingerprint": code_fingerprint,
                "unchanged_augmented_features_included": True,
                "execution_kind": execution_kind,
            }
            _write_json(attempt_dir / "experiment_config.json", snapshot)
            with (attempt_dir / "experiment_log.md").open("x", encoding="utf-8") as log:
                with redirect_stdout(baseline.Tee(sys.stdout, log)), redirect_stderr(baseline.Tee(sys.stderr, log)):
                    try:
                        with augmentation_settings(condition.augmentation):
                            callback = lambda fold: _append_fit_event(condition, phase, attempt, fold)
                            def save_fitted_parameters(fold, model):
                                classifier = model.named_steps["classifier"]
                                scaler = model.named_steps["scaler"]
                                destination = attempt_dir if fold is None else attempt_dir / f"fold_{fold}"
                                _write_json(destination / "fit_parameters.json", {
                                    "effective_gamma": float(classifier._gamma) if condition.model == "rbf_svm" else None,
                                    "scaler_mean": scaler.mean_.tolist(),
                                    "scaler_variance": scaler.var_.tolist(),
                                    "scaler_samples_seen": scaler.n_samples_seen_.tolist(),
                                })
                            if phase == "cv":
                                run_cv(baseline, attempt_dir, augmentation_fn=augment,
                                       before_fit=callback, after_fit=save_fitted_parameters)
                            else:
                                run_final_test(
                                    baseline, attempt_dir, train_augmentation=True,
                                    augmentation_fn=augment, before_fit=callback, after_fit=save_fitted_parameters,
                                )
                    except BaseException:
                        traceback.print_exc()
                        raise
        files = result_files(attempt_dir)
        if not all(any(Path(path).as_posix().endswith('/' + name) for path in files) for name in _required(phase)):
            raise ValueError("필수 결과 파일이 없어 완료 상태를 기록하지 않았습니다.")
        status = "success"
    finally:
        baseline.SPLIT_DIR = previous_split
        _write_json(attempt_dir / "runtime.json", {
            "status": status,
            "started_at": started.isoformat(),
            "finished_at": datetime.now().astimezone().isoformat(),
            "elapsed_seconds": time.perf_counter() - clock,
        })
    files = result_files(attempt_dir)
    _write_completion(marker, {
        "fingerprint": fingerprint,
        "attempt": attempt,
        "execution_kind": execution_kind,
        "files": files,
    })


def _all_cv_complete(fingerprints):
    return all(_complete(condition, "cv", fingerprints[condition.seed]) for condition in all_conditions())


def _individual_coverage(fingerprints):
    methods, models = set(), set()
    for condition in all_conditions():
        marker = _marker(condition, "cv")
        if _complete(condition, "cv", fingerprints[condition.seed]):
            record = json.loads(marker.read_text(encoding="utf-8"))
            if record["execution_kind"] == "individual":
                methods.add(condition.method)
                models.add(condition.model)
    return methods == {"none", "jittering", "smooth", "local_time_warp"} and len(models) == 2


def run(baseline, phase, selected=None):
    """실행별 결과를 즉시 저장하고 완료된 동일 조건을 재사용합니다."""
    if baseline.DATASET_CONFIG.name != "data1" or baseline.DATASET_CONFIG.raw_path != RAW_DIR.resolve():
        raise ValueError("Data1 변환본 로컬 설정으로 실행해야 합니다.")
    if (baseline.DATASET_CONFIG.n_splits != 5
            or baseline.DATASET_CONFIG.expected_counts != {"success": 27, "fail": 21}
            or baseline.DATASET_CONFIG.test_counts != {"success": 4, "fail": 4}
            or baseline.FEATURE_CONFIG.source != "state"):
        raise ValueError("Data1의 클래스 개수, Fold 수 또는 특징 source가 확정된 설계와 다릅니다.")
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    with (OUTPUT_ROOT / ".execution.lock").open("a") as lock:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        partitions = {
            seed: prepare_partition(seed, OUTPUT_ROOT / "splits" / f"seed_{seed}", RAW_DIR, SEED_42_DIR)
            for seed in SEEDS
        }
        plan_path = OUTPUT_ROOT / "plan.json"
        previous_plan = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.exists() else None
        current_code_fingerprint = fingerprint_code(PROJECT_ROOT)
        code_fingerprint = previous_plan["code_fingerprint"] if previous_plan else current_code_fingerprint
        fingerprints = {
            seed: fingerprint_inputs(
                PROJECT_ROOT, partitions[seed], RAW_DIR,
                asdict(baseline.FEATURE_CONFIG), asdict(baseline.DATASET_CONFIG),
                code_fingerprint=code_fingerprint,
            )
            for seed in SEEDS
        }
        plan = {
            "split_fingerprints": fingerprints,
            "code_fingerprint": code_fingerprint,
            "conditions": [
                {
                    "condition": asdict(condition),
                    "features": condition.features,
                    "model": model_metadata(condition.model_config),
                    "augmentation": asdict(condition.augmentation),
                }
                for condition in all_conditions()
            ],
            "cv_settings": 180,
            "test_settings": 180,
            "expected_cv_fits": 900,
            "expected_test_fits": 180,
        }
        if previous_plan:
            existing_plan = {key: value for key, value in previous_plan.items()
                             if key != "continuation_code_fingerprint"}
            if digest_value(existing_plan) != digest_value(plan):
                raise ValueError("저장된 전체 실험 계획과 현재 입력이 다릅니다.")
            prior_continuation = previous_plan.get("continuation_code_fingerprint")
            if prior_continuation and prior_continuation != current_code_fingerprint:
                raise ValueError("실험 계속 진행 후 실행 코드가 다시 변경됐습니다.")
            if not prior_continuation:
                _write_completion(OUTPUT_ROOT / "plan_before_unchanged_copy_policy.json", previous_plan)
                updated_plan = {**plan, "continuation_code_fingerprint": current_code_fingerprint}
                temporary = plan_path.with_suffix(".json.tmp")
                temporary.write_text(json.dumps(updated_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                os.replace(temporary, plan_path)
        else:
            _write_completion(plan_path, plan)
            updated_plan = {**plan, "continuation_code_fingerprint": current_code_fingerprint}
            temporary = plan_path.with_suffix(".json.tmp")
            temporary.write_text(json.dumps(updated_plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            os.replace(temporary, plan_path)
        print("고유 조건 180개, CV fit 900회, Test fit 180회입니다.")
        raw_sizes = [path.stat().st_size for path in RAW_DIR.glob("*/*.csv")]
        if len(raw_sizes) != 48:
            raise ValueError("Data1 원본 CSV 48개가 필요합니다.")
        estimated = sum(raw_sizes) / len(raw_sizes) * 16200
        print(f"시계열 비공유 시 원본 크기 기준 약 {estimated / 1e9:.2f} GB, "
              f"가용 공간 {shutil.disk_usage(OUTPUT_ROOT).free / 1e9:.2f} GB입니다.")
        if phase == "test" and not _all_cv_complete(fingerprints):
            raise ValueError("모든 Seed의 180개 CV 완료 검증 후 Test를 실행하세요.")
        if selected is None and phase == "cv" and not _individual_coverage(fingerprints):
            raise ValueError("개별 CV에서 baseline, 세 증강 방식과 두 모델을 먼저 검증하세요.")
        if selected is None and phase == "test":
            individual_test = any(
                _complete(c, "test", fingerprints[c.seed])
                and json.loads(_marker(c, "test").read_text(encoding="utf-8"))["execution_kind"] == "individual"
                for c in all_conditions()
            )
            if not individual_test:
                raise ValueError("전체 CV 완료 후 개별 Test 경로를 먼저 검증하세요.")
        conditions = (selected,) if selected is not None else all_conditions()
        for condition in conditions:
            _run_one(
                baseline, condition, phase, partitions[condition.seed], fingerprints[condition.seed], code_fingerprint,
                "individual" if selected is not None else "batch",
            )

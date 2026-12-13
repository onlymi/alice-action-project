"""학습·평가·일괄 비교 명령과 실행 로그 관리."""
import argparse
import json
import sys
import traceback
from contextlib import redirect_stderr, redirect_stdout
from datetime import datetime
from pathlib import Path

from comparison.oof import read_oof_predictions, resolve_oof_reference, save_oof_comparison
from experiment.settings import read_settings
from models import ModelConfig, available_models, model_metadata
from robot.joints import robot_metadata
from . import runner


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "통계 특징 또는 동작 특징을 이용한 "
            "로봇 성공·실패 분류 (LDA / SVM / 결정트리 / KNN / K-means)"
        )
    )

    parser.add_argument(
        "mode",
        choices=["cv", "test", "batch-cv", "nested-cv", "saved-test"],
        help=(
            "cv: Development 교차검증 / test: 새 모델 학습 및 고정 Test / "
            "batch-cv: 특징 그룹 × 모델 비교 / nested-cv: 중첩 CV / "
            "saved-test: 저장 모델로 Test 평가 (재학습 없이)"
        ),
    )

    parser.add_argument(
        "--model", choices=available_models(), default=None,
        help="모델 설정 파일 대신 지정한 모델의 기본 파라미터로 실행",
    )
    parser.add_argument("--feature-groups", nargs="+", help="batch-cv에서 사용할 그룹 키")
    parser.add_argument("--models", nargs="+", help="batch-cv에서 사용할 모델 설정 키")
    parser.add_argument("--oof-reference", help="cv 및 batch-cv의 기준 oof_predictions.csv 경로")
    parser.add_argument('--model-file', type=Path, help='saved-test로 평가할 신뢰하는 model.joblib')
    parser.add_argument('--test-manifest', type=Path, help='saved-test의 Test 목록, 생략 시 선택 데이터셋의 split_dir/test.csv')
    args = parser.parse_args()
    if args.mode == 'saved-test':
        if args.model_file is None:
            parser.error('saved-test에는 --model-file이 필요합니다.')
        if any(v is not None for v in (args.model, args.models, args.feature_groups, args.oof_reference)):
            parser.error('saved-test는 저장된 모델 설정을 사용합니다.')
        from .test.saved_model import evaluate_saved_model
        try:
            evaluate_saved_model(runner, args.model_file, args.test_manifest or runner.SPLIT_DIR / 'test.csv')
        except (ValueError, OSError, KeyError) as exc:
            parser.error(str(exc))
        return
    if args.model_file is not None or args.test_manifest is not None:
        parser.error('--model-file과 --test-manifest는 saved-test 전용입니다.')
    if args.mode == "nested-cv":
        if any(value is not None for value in
               (args.model, args.models, args.feature_groups, args.oof_reference)):
            parser.error("nested-cv 후보는 nested_cv 설정에서 지정하세요.")
        from .nested_cv.runner import run_nested_cv
        try:
            raise SystemExit(run_nested_cv(runner))
        except (ValueError, OSError) as exc:
            parser.error(str(exc))
    if args.mode == "test" and args.oof_reference is not None:
        parser.error("--oof-reference는 cv와 batch-cv에서만 사용할 수 있습니다.")
    reference: Path | None = None
    if args.mode != "test":
        try:
            reference_setting = args.oof_reference or read_settings().get("oof_reference_csv")
            if reference_setting and reference_setting.strip():
                reference = resolve_oof_reference(reference_setting)
                read_oof_predictions(reference)
        except ValueError as exc:
            parser.error(str(exc))
    if args.mode == "batch-cv":
        if args.model is not None:
            parser.error("batch-cv에서는 --model 대신 --models를 사용하세요.")
        from comparison.runner import run_batch_cv
        try:
            status = run_batch_cv(runner, args.feature_groups, args.models, oof_reference=reference)
        except ValueError as exc:
            parser.error(str(exc))
        raise SystemExit(status)
    if args.feature_groups is not None or args.models is not None:
        parser.error("--feature-groups와 --models는 batch-cv 전용입니다.")
    if args.model is not None:
        runner.MODEL_CONFIG = ModelConfig(name=args.model)
    if not runner.MODEL_CONFIG.name.strip():
        parser.error("model.name이 비어 있습니다. 모델을 선택하세요. 선택한 실험 JSON의 model.name 또는 --model을 지정하세요.")
    try:
        runner.validate_feature_settings()
        metadata = model_metadata(runner.MODEL_CONFIG)
    except ValueError as exc:
        parser.error(str(exc))

    started_at = datetime.now().astimezone()

    timestamp = started_at.strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    # 특징 모드·특징 수·모델·실행별로 결과를 분리합니다.
    output_dir = (
        runner.OUTPUT_ROOT
        / runner.FEATURE_MODE
        / f"{len(runner.ACTIVE_FEATURE_NAMES)}_features"
        / runner.MODEL_CONFIG.name
        / f"{args.mode}_{timestamp}"
    )

    output_dir.mkdir(
        parents=True,
        exist_ok=False,
    )

    from dataclasses import asdict
    (output_dir / "dataset_config.json").write_text(
        json.dumps(asdict(runner.DATASET_CONFIG), ensure_ascii=False, indent=2), encoding='utf-8')
    (output_dir / "robot_joint_info.json").write_text(
        json.dumps(robot_metadata(), ensure_ascii=False, indent=2, allow_nan=False),
        encoding="utf-8",
    )
    (output_dir / "model_config.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8",
    )
    log_path = output_dir / "experiment_log.md"
    status = "실패"

    with log_path.open(
        "x",
        encoding="utf-8",
    ) as log_file:
        log_file.write(f"# {runner.MODEL_CONFIG.name} 분류 실험 로그\n\n")

        log_file.write(
            "- 시작 시각: "
            f"{started_at.isoformat(timespec='seconds')}\n"
        )

        log_file.write(
            f"- 실행 모드: `{args.mode}`\n"
        )

        log_file.write(
            f"- 특징 모드: `{runner.FEATURE_MODE}`\n"
        )

        log_file.write(
            f"- 특징 버전: `{runner.FEATURE_VERSION}`\n"
        )

        log_file.write(f"- 모델: {runner.MODEL_CONFIG.name}\n")
        log_file.write("- 모델 설정: `model_config.json`\n")
        log_file.write("- 정규화: `StandardScaler`\n")

        log_file.write(
            "- 특징 수: "
            f"{len(runner.ACTIVE_FEATURE_NAMES)}\n"
        )

        log_file.write(
            "- 특징: "
            + ", ".join(runner.ACTIVE_FEATURE_NAMES)
            + "\n"
        )

        from dataclasses import asdict
        from augmentation.config import read_augmentation
        log_file.write('- 증강 설정: ' + json.dumps(asdict(read_augmentation()), ensure_ascii=False) + '\n\n')
        log_file.write("## 실행 출력\n\n```text\n")
        log_file.flush()

        stdout_tee = runner.Tee(sys.stdout, log_file)
        stderr_tee = runner.Tee(sys.stderr, log_file)

        try:
            with (
                redirect_stdout(stdout_tee),
                redirect_stderr(stderr_tee),
            ):
                try:
                    runner.print_experiment_settings()
                    runner.validate_feature_settings()

                    if args.mode == "cv":
                        runner.run_cv(output_dir)
                        if reference is not None:
                            save_oof_comparison(reference, output_dir / "oof_predictions.csv", output_dir)
                    else:
                        runner.run_final_test(output_dir)

                    status = "성공"

                except Exception:
                    traceback.print_exc()
                    raise SystemExit(1)

                except KeyboardInterrupt:
                    status = "사용자 중단"

                    print(
                        "\n사용자가 실행을 중단했습니다."
                    )

                    raise SystemExit(130)

        finally:
            finished_at = datetime.now().astimezone()

            elapsed = (
                finished_at - started_at
            ).total_seconds()

            log_file.write("\n```\n\n")
            log_file.write("## 실행 상태\n\n")
            log_file.write(f"- 상태: {status}\n")

            log_file.write(
                "- 종료 시각: "
                f"{finished_at.isoformat(timespec='seconds')}\n"
            )

            log_file.write(
                f"- 실행 시간: {elapsed:.2f}초\n"
            )

            log_file.flush()

            print(
                "\nMarkdown 로그 저장 위치: "
                f"{log_path}"
            )


if __name__ == "__main__":
    main()

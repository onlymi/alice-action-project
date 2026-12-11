import argparse
import json
import re
import shlex
import shutil
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = PROJECT_ROOT / ".codex" / "routing.json"

DEFAULT_PROMPT_PATH = PROJECT_ROOT / "prompts" / "current.md"

TEMPLATE_DIR = PROJECT_ROOT / "prompts" / "templates"


def load_config():
    if not CONFIG_PATH.is_file():
        raise SystemExit(
            f"라우팅 설정 파일이 없습니다: {CONFIG_PATH}"
        )

    try:
        config = json.loads(
            CONFIG_PATH.read_text(encoding="utf-8")
        )
    except json.JSONDecodeError as error:
        raise SystemExit(f"JSON 설정 오류: {error}")

    required_keys = {"default", "profiles", "rules"}

    if not required_keys.issubset(config):
        raise SystemExit("라우팅 설정에 필수 항목이 없습니다.")

    if config["default"] not in config["profiles"]:
        raise SystemExit("기본 프로필이 정의되지 않았습니다.")

    for rule in config["rules"]:
        if rule["profile"] not in config["profiles"]:
            raise SystemExit(
                f"정의되지 않은 프로필: {rule['profile']}"
            )

    return config


def load_prompt(path):
    path = Path(path)

    if not path.is_absolute():
        path = PROJECT_ROOT / path

    if not path.is_file():
        raise SystemExit(
            f"프롬프트 파일이 없습니다: {path}"
        )

    return path.read_text(encoding="utf-8").strip()


def extract_routing_text(prompt):
    """
    모델 분류에서 제한사항과 참고사항을 제외합니다.
    실제 Codex에는 원본 프롬프트 전체를 전달합니다.
    """

    excluded_sections = {
        "제한사항",
        "제한 사항",
        "주의사항",
        "주의 사항",
        "참고사항",
        "참고 사항",
    }

    lines = []
    excluded_level = None

    for line in prompt.splitlines():
        heading = re.match(
            r"^(#{1,6})\s+(.+?)\s*$",
            line
        )

        if heading:
            level = len(heading.group(1))
            title = heading.group(2).strip()

            if (
                excluded_level is not None
                and level <= excluded_level
            ):
                excluded_level = None

            if title in excluded_sections:
                excluded_level = level
                continue

        if excluded_level is None:
            lines.append(line)

    return "\n".join(lines)


def matches_keyword(prompt, keyword):
    keyword = keyword.casefold().strip()

    if not keyword:
        return False

    if keyword.isascii():
        pattern = r"\b" + re.escape(keyword) + r"\b"
        return re.search(pattern, prompt) is not None

    return keyword in prompt


def classify_task(prompt, config):
    routing_text = extract_routing_text(prompt)
    normalized_prompt = routing_text.casefold()

    for rule in config["rules"]:
        for keyword in rule["keywords"]:
            if matches_keyword(normalized_prompt, keyword):
                return rule["profile"], keyword

    return config["default"], "기본값 적용"


def main():
    config = load_config()

    parser = argparse.ArgumentParser(
        description="Codex Automatic Model Router"
    )

    parser.add_argument(
        "prompt",
        nargs="*",
        help="직접 입력할 작업 요청"
    )

    parser.add_argument(
        "-f",
        "--file",
        type=Path,
        help="프롬프트 파일 경로"
    )

    parser.add_argument(
        "-t",
        "--template",
        help="고정 프롬프트 템플릿 이름"
    )

    parser.add_argument(
        "--profile",
        choices=list(config["profiles"]),
        help="모델 프로필 직접 지정"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="실행 없이 모델 분류 결과만 확인"
    )

    parser.add_argument(
        "--yes",
        action="store_true",
        help="확인 없이 바로 실행"
    )

    args = parser.parse_args()

    # 입력 방식 중복 확인
    input_count = sum([
        bool(args.prompt),
        bool(args.file),
        bool(args.template),
    ])

    if input_count > 1:
        parser.error(
            "직접 입력, --file, --template 중 "
            "하나만 사용할 수 있습니다."
        )

    # 프롬프트 읽기
    if args.template:
        if not re.fullmatch(
            r"[a-zA-Z0-9_-]+",
            args.template
        ):
            parser.error("올바르지 않은 템플릿 이름입니다.")

        prompt_path = TEMPLATE_DIR / f"{args.template}.md"
        prompt = load_prompt(prompt_path)
        source = str(prompt_path)

    elif args.file:
        prompt = load_prompt(args.file)
        source = str(args.file)

    elif args.prompt:
        prompt = " ".join(args.prompt).strip()
        source = "직접 입력"

    else:
        prompt = load_prompt(DEFAULT_PROMPT_PATH)
        source = str(DEFAULT_PROMPT_PATH)

    if not prompt:
        raise SystemExit("작업 요청이 비어 있습니다.")

    # 모델 분류
    if args.profile:
        profile_name = args.profile
        reason = "사용자 직접 지정"
    else:
        profile_name, reason = classify_task(
            prompt,
            config
        )

    profile = config["profiles"][profile_name]

    model = profile["model"]
    effort = profile["effort"]

    # Codex 실행 명령어
    command = [
        "codex",
        "-m",
        model,
        "-c",
        f'model_reasoning_effort="{effort}"',
        "-c",
        'service_tier="default"',
        "--",
        prompt
    ]

    print("\n" + "=" * 50)
    print("Codex Model Router")
    print("=" * 50)
    print(f"Profile : {profile_name}")
    print(f"Model   : {model}")
    print(f"Effort  : {effort}")
    print(f"Reason  : {reason}")
    print(f"Source  : {source}")
    print(f"Project : {PROJECT_ROOT}")
    print("=" * 50)

    print("\n[Prompt]")
    print(prompt)
    print("=" * 50)

    if args.dry_run:
        print("\n[DRY RUN] Codex를 실행하지 않습니다.")
        return

    if shutil.which("codex") is None:
        raise SystemExit(
            "Codex CLI가 설치되어 있지 않거나 "
            "PATH에 등록되어 있지 않습니다."
        )

    if not args.yes:
        answer = input(
            "\n실행하시겠습니까? [Y/n]: "
        )

        if answer.strip().lower() not in ("", "y", "yes"):
            print("실행을 취소했습니다.")
            return

    result = subprocess.run(
        command,
        cwd=PROJECT_ROOT
    )

    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
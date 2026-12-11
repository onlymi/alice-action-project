"""Project-local Codex router. Run via ./cx from the project root."""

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
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        profiles = config["profiles"]
        if config["default"] is not None and config["default"] not in profiles:
            raise ValueError("기본 프로필이 정의되지 않았습니다.")
        for name, profile in profiles.items():
            if (
                not isinstance(profile["model"], str)
                or not profile["model"].strip()
                or profile["effort"]
                not in {"none", "minimal", "low", "medium", "high", "xhigh"}
            ):
                raise ValueError(f"{name}: 모델과 유효한 추론 강도가 필요합니다.")
        for rule in config["rules"]:
            if rule["profile"] not in profiles or not isinstance(
                rule["keywords"], list
            ):
                raise ValueError(f"잘못된 규칙: {rule}")
        for name in config.get("template_profiles", {}).values():
            if name not in profiles:
                raise ValueError(f"정의되지 않은 템플릿 프로필: {name}")
        return config
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"라우팅 설정 오류: {error}") from error


def load_prompt(path):
    path = PROJECT_ROOT / path
    try:
        return path.read_text(encoding="utf-8").strip(), path.resolve()
    except OSError as error:
        raise SystemExit(f"프롬프트 파일 읽기 실패: {path}: {error}") from error


def extract_routing_text(prompt):
    excluded = {
        "제한사항",
        "주의사항",
        "참고사항",
        "제한",
        "constraints",
        "restrictions",
        "notes",
    }
    lines = []
    excluded_level = None
    fence = None
    for line in prompt.splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r"^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading:
            level = len(heading.group(1))
            title = re.sub(r"\s+", "", heading.group(2)).casefold()
            if excluded_level is not None and level <= excluded_level:
                excluded_level = None
            if excluded_level is None and title in excluded:
                excluded_level = level
        if excluded_level is None:
            lines.append(line)
    return "\n".join(lines)


def matches_keyword(prompt, keyword):
    keyword = " ".join(keyword.casefold().split())
    if not keyword:
        return False
    if keyword.isascii():
        return (
            re.search(r"(?<![a-z0-9_])" + re.escape(keyword) + r"(?![a-z0-9_])", prompt)
            is not None
        )
    return keyword in prompt


def classify_task(prompt, config, template=None):
    text = " ".join(extract_routing_text(prompt).casefold().split())
    floor = config.get("template_profiles", {}).get(template)
    # Rules are ordered from higher to lower capability. Templates set a minimum.
    for rule in config["rules"]:
        name = rule["profile"]
        if name == floor:
            return name, f"템플릿 기본 프로필: {template}"
        for keyword in rule["keywords"]:
            if matches_keyword(text, keyword):
                return name, keyword
    return (
        (floor, f"템플릿 기본 프로필: {template}")
        if floor
        else (config["default"], "기본값 적용")
    )


def main():
    config = load_config()
    parser = argparse.ArgumentParser(description="Codex Automatic Model Router")
    parser.add_argument("prompt", nargs="*", help="직접 입력할 요청")
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument("-f", "--file", type=Path, help="프롬프트 파일")
    source_group.add_argument("-t", "--template", help="템플릿 이름")
    session_group = parser.add_mutually_exclusive_group()
    session_group.add_argument(
        "--resume", action="store_true", help="현재 프로젝트의 최근 세션 재개 (기본값)"
    )
    session_group.add_argument("--session", help="지정한 세션 ID 재개")
    session_group.add_argument("--new", action="store_true", help="새 세션 시작")
    parser.add_argument("--profile", choices=list(config["profiles"]))
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--yes", action="store_true")
    args = parser.parse_args()
    if args.prompt and (args.file or args.template):
        parser.error("직접 입력, --file, --template 중 하나만 사용하세요.")
    template = None
    if args.template:
        if not re.fullmatch(r"[a-zA-Z0-9_-]+", args.template):
            parser.error("올바르지 않은 템플릿 이름입니다.")
        template = args.template
        prompt, source = load_prompt(TEMPLATE_DIR / f"{template}.md")
    elif args.file:
        prompt, source = load_prompt(args.file)
        if source.parent == TEMPLATE_DIR.resolve() and source.suffix == ".md":
            template = source.stem
    elif args.prompt:
        prompt, source = " ".join(args.prompt).strip(), "직접 입력"
    else:
        prompt, source = load_prompt(DEFAULT_PROMPT_PATH)
    if not prompt:
        parser.error("작업 요청이 비어 있습니다.")
    if args.profile:
        name, reason = args.profile, "사용자 직접 지정"
    else:
        name, reason = classify_task(prompt, config, template)
    overrides = []
    if name is None:
        model = effort = "Codex 기본 설정"
        reason = "일치하는 규칙 없음: 기본 설정 사용"
    else:
        profile = config["profiles"][name]
        model = profile["model"]
        effort = profile["effort"]
        overrides = ["-m", model, "-c", f"model_reasoning_effort={json.dumps(effort)}"]
    command = ["codex"]
    if args.session:
        command += ["resume", *overrides, "--", args.session, prompt]
        mode = "지정 세션 재개"
    elif args.new:
        command += [*overrides, "--", prompt]
        mode = "새 세션"
    else:
        command += ["resume", *overrides, "--last", "--", prompt]
        mode = "최근 세션 재개"
    display_name = name if name is not None else "기본 설정"
    print(
        f"Profile : {display_name}\nModel   : {model}\nEffort  : {effort}\nTier    : Codex 기본 설정\nReason  : {reason}\nSource  : {source}"
    )
    print(f"Mode    : {mode}")
    # Do not echo prompt text or full argv, which may contain personal information.
    print("Command : " + shlex.join(command[:-1]) + " <prompt>")
    if args.dry_run:
        print("[DRY RUN] Codex를 실행하지 않습니다.")
        return
    if shutil.which("codex") is None:
        raise SystemExit("Codex CLI가 설치되어 있지 않거나 PATH에 없습니다.")
    # if not args.yes and input('실행하시겠습니까? [Y/n]: ').strip().lower() not in ('', 'y', 'yes'):
    #     print('실행을 취소했습니다.')
    #     return
    raise SystemExit(subprocess.run(command, cwd=PROJECT_ROOT).returncode)


if __name__ == "__main__":
    main()

"""Project-local Codex router. Run via ./cx from the project root."""
import argparse
import csv
import time
import uuid
from datetime import datetime, timezone
import json
import re
import shlex
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path
import explicit_routing
import task_planner
from codex_usage import attributed_usage, correlate_prompt
from task_status import diagnostic_status, error_message

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / '.codex' / 'routing.json'
DEFAULT_PROMPT_PATH = PROJECT_ROOT / 'prompts' / 'current.md'
TEMPLATE_DIR = PROJECT_ROOT / 'prompts' / 'templates'
ADVANCED_TEMPLATE = 'advanced_report'
USAGE_PATH = PROJECT_ROOT / 'outputs' / 'codex' / 'usage_history.csv'
USAGE_FIELDS = ['timestamp_utc', 'run_id', 'task_index', 'task_count', 'mode', 'profile', 'requested_model', 'requested_effort', 'session_id', 'input_tokens', 'cached_input_tokens', 'uncached_input_tokens', 'output_tokens', 'cache_hit_pct', 'duration_seconds', 'status', 'exit_code', 'usage_source']

def record_usage(task, config, run_id, index, count, mode, session, usage, elapsed, status, code):
    profile = config['profiles'].get(task.profile, {})
    inp = usage.get('input_tokens')
    cached = usage.get('cached_input_tokens')
    out = usage.get('output_tokens')
    valid = lambda v: type(v) is int and v >= 0
    inp, cached, out = (v if valid(v) else None for v in (inp, cached, out))
    uncached = cache_hit = None
    if inp is not None and cached is not None and cached <= inp:
        uncached = inp - cached
        cache_hit = round(100 * cached / inp, 2) if inp else None
    row = dict(zip(USAGE_FIELDS, [datetime.now(timezone.utc).isoformat(), run_id, index, count, mode, task.profile, profile.get('model'), profile.get('effort'), session, inp, cached, uncached, out, cache_hit, round(elapsed, 3), status, code, usage.get('source', 'turn.completed' if usage else 'unavailable')]))
    try:
        import fcntl
        USAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with USAGE_PATH.open('a+', encoding='utf-8', newline='') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0, 2)
            writer = csv.DictWriter(f, fieldnames=USAGE_FIELDS)
            if f.tell() == 0:
                writer.writeheader()
            writer.writerow(row)
            f.flush()
        print(f'[Usage] {USAGE_PATH.relative_to(PROJECT_ROOT)}', flush=True)
    except (OSError, ImportError) as error:
        print(f'[Usage] 기록 실패: {type(error).__name__}', flush=True)



def load_config():
    try:
        config = json.loads(CONFIG_PATH.read_text(encoding='utf-8'))
        profiles = config['profiles']
        if config['default'] is not None and config['default'] not in profiles:
            raise ValueError('기본 프로필이 정의되지 않았습니다.')
        if config['default'] == 'advanced':
            raise ValueError('advanced는 자동 기본 프로필로 사용할 수 없습니다.')
        for name, profile in profiles.items():
            effort = profile.get('reasoning_effort', profile.get('effort'))
            if not isinstance(profile['model'], str) or not profile['model'].strip() or effort not in {'none', 'minimal', 'low', 'medium', 'high', 'xhigh'}:
                raise ValueError(f'{name}: 모델과 유효한 추론 강도가 필요합니다.')
            if 'effort' in profile and profile['effort'] != effort:
                raise ValueError(f'{name}: effort와 reasoning_effort 값이 다릅니다.')
            profile['effort'] = effort
        if 'advanced' in profiles:
            config.setdefault('template_profiles', {}).setdefault(ADVANCED_TEMPLATE, 'advanced')
        for rule in config['rules']:
            if rule['profile'] not in profiles or not isinstance(rule['keywords'], list):
                raise ValueError(f'잘못된 규칙: {rule}')
        for name in config.get('template_profiles', {}).values():
            if name not in profiles:
                raise ValueError(f'정의되지 않은 템플릿 프로필: {name}')
        settings = config.get('task_routing', {})
        if not isinstance(settings, dict):
            raise ValueError('task_routing은 객체여야 합니다.')
        if type(settings.get('max_calls', 5)) is not int or not 1 <= settings.get('max_calls', 5) <= 20:
            raise ValueError('max_calls는 1~20 정수여야 합니다.')
        for key in ('enabled', 'merge_same_profile'):
            if key in settings and type(settings[key]) is not bool:
                raise ValueError(f'{key}는 boolean이어야 합니다.')
        queue = config.get('queue', {})
        if not isinstance(queue, dict) or type(queue.get('enabled', True)) is not bool:
            raise ValueError('queue.enabled must be boolean')
        limit = queue.get('max_pending_tasks', 20)
        if type(limit) is not int or not 1 <= limit <= 100:
            raise ValueError('queue.max_pending_tasks must be 1..100')
        task_planner.validate_settings(config.get('planner', {}))
        return config
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f'라우팅 설정 오류: {error}') from error


def load_prompt(path):
    path = PROJECT_ROOT / path
    try:
        return path.read_text(encoding='utf-8').strip(), path.resolve()
    except OSError as error:
        raise SystemExit(f'프롬프트 파일 읽기 실패: {path}: {error}') from error


def extract_routing_text(prompt):
    excluded = {'제한사항', '주의사항', '참고사항', '제한', 'constraints', 'restrictions', 'notes'}
    lines = []
    excluded_level = None
    fence = None
    for line in prompt.splitlines():
        marker = re.match(r'^\s*(`{3,}|~{3,})', line)
        if marker:
            token = marker.group(1)
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is not None:
            continue
        heading = re.match(r'^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$', line)
        if heading:
            level = len(heading.group(1))
            title = re.sub(r'\s+', '', heading.group(2)).casefold()
            if excluded_level is not None and level <= excluded_level:
                excluded_level = None
            if excluded_level is None and title in excluded:
                excluded_level = level
        if excluded_level is None:
            lines.append(line)
    return '\n'.join(lines)


def matches_keyword(prompt, keyword):
    keyword = ' '.join(keyword.casefold().split())
    if not keyword:
        return False
    if keyword.isascii():
        return re.search(r'(?<![a-z0-9_])' + re.escape(keyword) + r'(?![a-z0-9_])', prompt) is not None
    return keyword in prompt


def classify_task(prompt, config, template=None):
    text = ' '.join(extract_routing_text(prompt).casefold().split())
    floor = config.get('template_profiles', {}).get(template)
    if floor == 'advanced':
        return floor, f'템플릿 기본 프로필: {template}'
    # Rules are ordered from higher to lower capability. Templates set a minimum.
    for rule in config['rules']:
        name = rule['profile']
        if name == 'advanced':
            continue
        if name == floor:
            return name, f'템플릿 기본 프로필: {template}'
        for keyword in rule['keywords']:
            if matches_keyword(text, keyword):
                return name, keyword
    return (floor, f'템플릿 기본 프로필: {template}') if floor else (config['default'], '기본값 적용')



@dataclass
class Task:
    prompt: str
    profile: str | None
    reason: str


# Only split clearly sequential affirmative action clauses. Do not split nouns,
# conditions, negations, Markdown sections, or quoted/code examples.
BOUNDARY = re.compile(
    r'(?P<verb>해주고|해주시고|남겨주고|남겨주시고|해줘|해주세요|'
    r'작성하고|생성하고|설계하고|구현하고|검증하고|분석하고|수정하고|'
    r'변경하고|추가하고|정리하고|커밋하고|검사하고|확인하고|작성해주고|'
    r'실행하고|완료하고)(?=\s|[.,!?]|$)'
    r'\s*[.,!?]?\s*(?:(?:그리고|그다음|그 다음|이후에?|그 후에?)\s+)?'
)
AMBIGUOUS = re.compile(
    r'하지\s*말|하지\s*않|하지\s*마|않도록|금지|제외|아니라|말고|'
    r'하지\s*못|않고|않으면|않아|하지\s*않|하지\s*않는|하지\s*않도록|'
    r'하면|한다면|경우|조건|때만|필요하면|완료되면|실패하면|성공하면|예를 들|예시|가정|하지 말고|하지마|여부|'
    r'\b(?:if|unless|except|only if|do not|don\x27t|without|never|not)\b|'
    r'하지마|하지말|하지\s*않게|\bnot\b', re.I
)
FINAL_REQUEST = re.compile(r'(?:해|남겨|만들어|바꿔|알려)\s*(?:줘|줘요|주세요|주십시오)[.!?\s]*$')
ADVANCED_REQUEST = re.compile(
    r'^\s*(?P<context>(?:(?:이번에는|이제|먼저)\s+)?'
    r'(?:[^.!?\n"`“”‘’「」<>]+?(?:바탕으로|기반으로|토대로|참고해서)\s+)?)'
    r'고급\s*(?:연구\s*)?보고서(?:를|만)?\s*(?:PDF(?:\s*형식)?로\s*)?'
    r'(?:작성|생성)(?:\s*해\s*(?:줘요?|주세요|주십시오)|\s*부탁(?:합니다|드립니다)|'
    r'하고|해주고|해주시고)(?=\s|[.,!?]|$)',
    re.I,
)
COMMIT_REQUEST = re.compile(r'^(?:git\s+)?커밋(?:을)?\s*(?:남겨|해)', re.I)


def advanced_request(prompt):
    for line in extract_routing_text(prompt).splitlines():
        if re.match(r'^\s*(?:[#>]|[-*+]\s|\d+[.)]\s)', line):
            continue
        match = ADVANCED_REQUEST.match(line)
        if not match or AMBIGUOUS.search(match['context']):
            continue
        # Restrictions in later sentences remain in the execution prompt.
        tail = re.split(r'[.!?]|\b(?:그리고|그다음|그 다음|이후에?|그 후에?)\b',
                        line[match.end():], maxsplit=1)[0]
        if not AMBIGUOUS.search(tail):
            return True
    return False


def explicit_profile(text, config, *, advanced=False):
    if advanced and advanced_request(text):
        return 'advanced', '명시적 고급 보고서 요청'
    if advanced and COMMIT_REQUEST.match(text) and 'balanced' in config['profiles']:
        return 'balanced', 'Git 커밋'
    normalized = ' '.join(extract_routing_text(text).casefold().split())
    for rule in config['rules']:
        if rule['profile'] == 'advanced':
            continue
        for keyword in rule['keywords']:
            if matches_keyword(normalized, keyword):
                return rule['profile'], keyword
    return None, None


def complete_clause(text, verb):
    # Turn an explicit conjunctive request into an independent request.
    replacements = {'해주고': '해줘', '해주시고': '해주세요',
                    '남겨주고': '남겨줘', '남겨주시고': '남겨주세요'}
    if verb in replacements:
        return text[:-len(verb)] + replacements[verb]
    if verb.endswith('하고'):
        return text[:-2] + '해줘'
    if verb.endswith('해주고'):
        return text[:-3] + '해줘'
    return text


def plan_tasks(prompt, config, template=None, forced=None, single=False):
    advanced = not forced and not template and 'advanced' in config['profiles'] and advanced_request(prompt)
    if advanced:
        name, reason = 'advanced', '명시적 고급 보고서 요청'
    else:
        name, reason = (forced, '사용자 직접 지정') if forced else classify_task(prompt, config, template)
    original = [Task(prompt, name, reason)]
    settings = config.get('task_routing', {})
    if single or forced or template or not settings.get('enabled', False):
        return original
    # A conservative fallback preserves every restriction and literal example.
    if AMBIGUOUS.search(prompt) or re.search(r'(?m)^\s*(?:#{1,6}\s|```|~~~|[-*+]\s|\d+[.)]\s)', prompt) or re.search(r'["“”‘’`]', prompt):
        return original
    if not FINAL_REQUEST.search(prompt):
        return original
    parts = []
    offset = 0
    for match in BOUNDARY.finditer(prompt):
        if not prompt[match.end():].strip():
            break
        clause = prompt[offset:match.end('verb')].strip()
        # Both the left clause and (later) every right clause must have a rule.
        if not explicit_profile(clause, config, advanced=advanced)[0]:
            continue
        parts.append(complete_clause(clause, match.group('verb')))
        offset = match.end()
    if not parts:
        return original
    parts.append(prompt[offset:].strip())
    tasks = []
    for part in parts:
        profile, keyword = explicit_profile(part, config, advanced=advanced)
        if profile is None or keyword is None:
            return original
        tasks.append(Task(part, profile, keyword))
    if settings.get('merge_same_profile', True):
        merged = []
        for task in tasks:
            if merged and merged[-1].profile == task.profile:
                merged[-1].prompt += '\n그리고 ' + task.prompt
                merged[-1].reason += ' + ' + task.reason
            else:
                merged.append(task)
        tasks = merged
    if len(tasks) > settings.get('max_calls', 5):
        return original
    return tasks if len(tasks) > 1 else original


def record_routing(run_id, source, raw_count, merged_count, tasks, reason, template=None, elapsed=None, *, request_type=None):
    """Append sanitized routing metadata without changing existing CSV schemas."""
    import fcntl
    path = PROJECT_ROOT / 'outputs' / 'codex' / 'routing_history.csv'
    fields = ['timestamp_utc', 'run_id', 'routing_source', 'raw_task_count',
              'merged_task_count', 'final_call_count', 'selected_profiles',
              'decision_reason', 'template', 'planner_seconds', 'request_type']
    safe_template = template if template in ('commit', 'report', ADVANCED_TEMPLATE) else ('other' if template else '')
    row = [datetime.now(timezone.utc).isoformat(), run_id, source, raw_count, merged_count,
           len(tasks), '|'.join(t.profile or 'default' for t in tasks), reason, safe_template, elapsed, request_type or ('template' if template else 'inline')]
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('a+', encoding='utf-8', newline='') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            stream.seek(0)
            header = next(csv.reader(stream), [])
            if header not in ([], fields, fields[:-1]):
                return
            if header == fields[:-1]:
                row.pop()
            stream.seek(0, 2)
            writer = csv.writer(stream)
            if stream.tell() == 0:
                writer.writerow(fields)
            writer.writerow(row)
    except OSError:
        print('[Planner] 라우팅 기록 실패', flush=True)


def select_tasks(prompt, config, template, args, run_id):
    settings = config.get('planner', {})
    explicit_advanced = template is None and advanced_request(prompt)

    def finish(tasks, source, raw=None, merged=None, reason='', elapsed=None):
        if reason != 'task_routing' and template != ADVANCED_TEMPLATE and advanced_request(prompt):
            for task in tasks:
                if advanced_request(task.prompt):
                    guidance, _ = load_prompt(TEMPLATE_DIR / f'{ADVANCED_TEMPLATE}.md')
                    task.prompt += '\n\n[고급 보고서 작성 지침]\n' + guidance
        if not args.dry_run:
            record_routing(run_id, source, raw, merged, tasks, reason, template, elapsed,
                           request_type=getattr(args, 'request_type', None) or ('file' if getattr(args, 'file', None) and not template else None))
        return tasks
    explicit = None
    if not args.profile and not template:
        routing = config.get('task_routing', {})
        try:
            explicit = explicit_routing.parse(
                extract_routing_text(prompt), config['profiles'],
                merge=routing.get('merge_same_profile', True))
            if explicit is not None:
                if explicit[0] > 1 and (args.single or not routing.get('enabled', False)):
                    raise ValueError('여러 Task를 실행하려면 다중 호출을 활성화하세요.')
                if len(explicit[1]) > routing.get('max_calls', 5):
                    raise ValueError('명시적 호출 수가 task_routing.max_calls를 초과합니다.')
        except ValueError as error:
            finish([], 'explicit', reason='invalid_task_routing')
            raise SystemExit(f'명시적 Task Routing 오류: {error}') from error
        if explicit is not None and (args.no_planner or not settings.get('enabled', False)):
            finish([], 'planner', reason='planner_required')
            raise SystemExit('명시적 Task Routing에는 Qwen Planner가 필요합니다.')
    if (not args.profile and (template == ADVANCED_TEMPLATE or explicit_advanced)
            and 'advanced' not in config['profiles']):
        raise SystemExit('고급 보고서에 필요한 advanced 프로필이 설정되어 있지 않습니다.')
    if not args.profile and explicit is None and explicit_advanced:
        return finish(plan_tasks(prompt, config, single=args.single), 'explicit', reason='advanced_report')
    if (args.no_planner or args.profile or template or (args.single and explicit is None)
            or not settings.get('enabled', False)):
        tasks = plan_tasks(prompt, config, template, args.profile, args.single)
        source = 'manual' if args.profile else 'template' if template else 'keyword'
        return finish(tasks, source, reason='direct')
    # A local model sees only the current request and routing policy, not session history.
    started = time.monotonic()
    try:
        planner_options = {'explicit_count': explicit[0]} if explicit else {}
        planned = task_planner.plan(prompt, config, PROJECT_ROOT, run_id, args.dry_run, **planner_options)
    except task_planner.PlannerError as error:
        print(f'[Planner] 실패 ({error}); 로컬 모델 결과 사용 안 함', flush=True)
        message = str(error)
        if '시간 초과' in message:
            failure = 'planner_timeout'
        elif '연결 실패' in message:
            failure = 'planner_connection'
        elif 'HTTP ' in message:
            failure = 'planner_http'
        elif 'JSON' in message:
            failure = 'planner_json'
        elif message in ('Invalid plan object', 'Invalid task count', 'Invalid task fields',
                          'Unknown profile', 'Invalid task prompt', 'Incomplete Ollama response'):
            failure = 'planner_invalid_response'
        else:
            failure = 'planner_error'
        if explicit is not None or not settings.get('fallback_to_keyword', True):
            finish([], 'planner', reason=failure, elapsed=round(time.monotonic()-started, 4))
            raise SystemExit('Planner 실패: 실행 중단') from error
        # Conservative fallback: do not split an uncertain request or downgrade it to Luna.
        name, reason = classify_task(prompt, config)
        if name in (None, 'economy') and 'standard' in config['profiles']:
            name = 'standard'
            reason = '분류 불확실성으로 standard 사용'
        print(f'[Planner] fallback: {name or "CLI 기본값"} · {reason}', flush=True)
        return finish([Task(prompt, name, 'Planner 실패: 보수적 단일 작업 / ' + reason)],
                      'fallback', reason=failure, elapsed=round(time.monotonic()-started, 4))
    if explicit is not None:
        raw_count, groups = explicit
        elapsed = round(time.monotonic()-started, 4)
        expected = [stage.profile for group in groups for stage in group]
        if [task['profile'] for task in planned] != expected:
            finish([], 'planner', len(planned), reason='explicit_plan_mismatch', elapsed=elapsed)
            raise SystemExit('명시적 Task Routing 오류: Qwen 작업 수 또는 Profile 순서가 원 요청과 다릅니다.')
        tasks = []
        for group in groups:
            work = '\n'.join(f'- Task {stage.number}: {stage.work}' for stage in group)
            scope = ('아래 Task만 번호 순서대로 수행하세요. 원 요청의 공통 설정, 제한사항과 '
                     '선행 Task의 결과를 적용하세요. 선행 Task가 실패하면 후속 Task를 중단하세요.\n'
                     + work)
            if len(groups) == 1:
                scope = f'[원 요청 — 문맥 및 제한 확인용]\n{prompt}\n\n[현재 작업]\n{scope}'
            tasks.append(Task(scope, group[0].profile, 'Qwen Planner / 명시적 Task Routing'))
        return finish(tasks, 'planner', raw_count, len(tasks), 'task_routing', elapsed)
    tasks = [Task(t['prompt'], ('standard' if 'standard' in config['profiles'] else config['default'])
                  if t['profile'] == 'advanced' else t['profile'],
                  'Local planner') for t in planned]
    raw_count = len(tasks)
    elapsed = round(time.monotonic()-started, 4)
    routing = config.get('task_routing', {})
    if routing.get('merge_same_profile', True):
        merged = []
        for task in tasks:
            if merged and merged[-1].profile == task.profile:
                merged[-1].prompt += '\n그리고 ' + task.prompt
            else:
                merged.append(task)
        tasks = merged
    if (not routing.get('enabled', False) or len(tasks) > routing.get('max_calls', 5)):
        # Preserve the original request and pick the highest proposed profile.
        ranks = {rule['profile']: i for i, rule in enumerate(config['rules'])}
        name = min((t.profile for t in tasks), key=lambda n: ranks.get(n, 999))
        return finish([Task(prompt, name, 'Planner: 단일 호출 제한')], 'planner',
                      raw_count, len(tasks), 'call_limit', elapsed)
    if len(tasks) == 1:
        # Never replace a single task with a model-generated paraphrase.
        return finish([Task(prompt, tasks[0].profile, 'Local planner')], 'planner',
                      raw_count, len(tasks), 'merged' if raw_count > len(tasks) else 'single', elapsed)
    # Do not automatically execute split requests containing explicit negatives/conditions.
    # False positives deliberately keep the request intact.
    if AMBIGUOUS.search(prompt):
        ranks = {rule['profile']: i for i, rule in enumerate(config['rules'])}
        name = min((t.profile for t in tasks), key=lambda n: ranks.get(n, 999))
        return finish([Task(prompt, name, 'Planner: 제한/조건 보존')], 'planner',
                      raw_count, len(tasks), 'constraints', elapsed)
    return finish(tasks, 'planner', raw_count, len(tasks),
                  'merged' if raw_count > len(tasks) else 'independent', elapsed)


def model_overrides(task, config):
    if task.profile is None:
        return []
    profile = config['profiles'][task.profile]
    return ['-m', profile['model'], '-c',
            f'model_reasoning_effort={json.dumps(profile["effort"])}']


def interactive_command(task, config, args):
    overrides = model_overrides(task, config)
    if args.session:
        return ['codex', 'resume', *overrides, '--', args.session, task.prompt]
    if args.new:
        return ['codex', *overrides, '--', task.prompt]
    return ['codex', 'resume', *overrides, '--last', '--', task.prompt]


def exec_command(task, config, session, new=False):
    # stdin carries the task prompt. Headless turns cannot request manual approval.
    # Deny escalation and leave the configured sandbox and exec rules intact.
    command = ['codex', 'exec', '--json', '-c', 'approval_policy="never"',
               *model_overrides(task, config)]
    if not new:
        command += ['resume', '--', session, '-'] if session else ['resume', '--last', '--', '-']
    else:
        command += ['--', '-']
    return command


SUCCESS_MARKER = 'CX_TASK_STATUS: SUCCESS'
SUCCESS_WITH_WARNINGS_MARKER = 'CX_TASK_STATUS: SUCCESS_WITH_WARNINGS'
FAILURE_MARKER = 'CX_TASK_STATUS: BLOCKED'


def completed_turn_usage(payload: object, *, new_session: bool) -> dict[str, int]:
    # Exec reports thread totals. A resumed thread may include work outside CX.
    if not new_session or not isinstance(payload, dict):
        return {}
    usage: dict[str, int] = {}
    for key in ('input_tokens', 'cached_input_tokens', 'output_tokens'):
        value = payload.get(key)
        if type(value) is int and value >= 0:
            usage[key] = value
    # Codex emits default zero counts when it has no usage snapshot.
    return usage if any(usage.values()) else {}


def run_exec(command, prompt, expected_session=None, require_marker=True, *, new_session=False):
    usage = {}
    raw_usage = None
    prompt, marker = correlate_prompt(command, prompt)
    thread_id = None
    completed = False
    failed = False
    final = ''
    diagnostic = None
    # Pass via stdin to keep user prompt out of printed argv.
    with tempfile.TemporaryFile(mode='w+t', encoding='utf-8', errors='replace') as stderr, \
            subprocess.Popen(command, cwd=PROJECT_ROOT, stdin=subprocess.PIPE, stderr=stderr,
                             stdout=subprocess.PIPE, text=True, encoding='utf-8') as process:
        assert process.stdin is not None and process.stdout is not None
        try:
            process.stdin.write(prompt)
            process.stdin.close()
        except BrokenPipeError:
            pass
        for line in process.stdout:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            typ = event.get('type')
            if typ == 'thread.started':
                thread_id = event.get('thread_id')
                if expected_session and thread_id != expected_session:
                    failed = True
                    process.terminate()
                    break
            elif typ in ('turn.failed', 'error'):
                failed = True
                message = error_message(event)
                diagnostic = diagnostic or diagnostic_status(message)
                if message:
                    print('[Codex] ' + message, flush=True)
            elif typ == 'turn.completed':
                completed = True
                raw_usage = event.get('usage')
                usage = completed_turn_usage(raw_usage, new_session=new_session)
            elif typ == 'item.completed':
                item = event.get('item', {})
                if item.get('type') == 'agent_message':
                    final = item.get('text', '')
        code = process.wait()
        stderr.seek(0)
        for line in stderr:
            diagnostic = diagnostic or diagnostic_status(line)
            print(line, end='', flush=True)
    if (code != 0 or failed) and diagnostic:
        print(f'[{diagnostic.value}] Codex 실행 실패 (exit={code})', flush=True)
    # A completed turn alone does not mean the requested task succeeded.
    status = final.strip().splitlines()[-1] if final.strip() else ''
    ok = code == 0 and completed and not failed and bool(thread_id) and (status in (SUCCESS_MARKER, SUCCESS_WITH_WARNINGS_MARKER) if require_marker else True)
    if final:
        print(final, flush=True)
    if marker and completed and thread_id and code == 0 and not failed:
        usage = attributed_usage(thread_id, marker, raw_usage)
    return ok, thread_id, usage if thread_id and code == 0 and not failed else {}, code


def run_sequence(tasks, config, args, original_prompt, run_id):
    session = args.session
    for i, task in enumerate(tasks, 1):
        print(f'\n[Task {i}/{len(tasks)}] {task.profile}', flush=True)
        instruction = (
            f'전체 사용자 요청은 아래 참고 문맥입니다. 현재 단계는 {i}/{len(tasks)}입니다. '
            '현재 단계의 작업만 수행하고 다른 단계는 실행하지 마세요. '
            '원 요청의 공통 제한과 AGENTS.md를 모두 준수하세요. '
            '학습/CV/Test/증강/전체 특징 재계산은 원 요청에서 명시적으로 허용된 경우에만 수행하세요. '
            '실제 작업이 완료되고 확인된 경우만 최종 응답의 마지막 줄에 '
            f'{SUCCESS_MARKER} 를 작성하세요. 구현과 필수 검증을 마쳤고 선택적 검증만 남았다면 '
            f'{SUCCESS_WITH_WARNINGS_MARKER} 를 작성하고 미검증 항목을 명시하세요. '
            '필수 검증이 실패하거나 미완료된 작업이 있으면 성공으로 표시하지 마세요. '
            '완료하지 못했거나 필수 확인이 필요하면 '
            f'{FAILURE_MARKER} 를 작성하세요.\n\n'
            f'[원 요청 — 문맥 및 제한 확인용]\n{original_prompt}\n\n'
            f'[이번 단계에서 실행할 작업]\n{task.prompt}'
        )
        new_session = args.new and i == 1
        command = exec_command(task, config, session, new=new_session)
        started = time.monotonic()
        ok, thread_id, usage, code = run_exec(command, instruction, session, new_session=new_session)
        record_usage(task, config, run_id, i, len(tasks), "multi", thread_id or session, usage, time.monotonic()-started, "reported_success" if ok else "blocked", code)
        if not ok:
            print('작업 완료를 확인하지 못했습니다. 후속 작업을 중단합니다. 자동 재시도하지 않습니다.', flush=True)
            if thread_id:
                print(f'Session: {thread_id}', flush=True)
            return 1
        session = thread_id
    print(f'전체 단계 완료 보고 수신. Session: {session}', flush=True)
    return 0


def main():
    config = load_config()
    parser = argparse.ArgumentParser(description='Codex Automatic Model Router')
    parser.add_argument('prompt', nargs='*', help='직접 입력할 요청')
    source_group = parser.add_mutually_exclusive_group()
    source_group.add_argument('-f', '--file', type=Path, help='프롬프트 파일')
    source_group.add_argument('-t', '--template', help='템플릿 이름')
    session_group = parser.add_mutually_exclusive_group()
    session_group.add_argument('--resume', action='store_true', help='현재 프로젝트의 최근 세션 재개 (기본값)')
    session_group.add_argument('--session', help='지정한 세션 ID 재개')
    session_group.add_argument('--new', action='store_true', help='새 세션 시작')
    parser.add_argument('--profile', choices=list(config['profiles']))
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--yes', action='store_true', help='호환용: 실행 확인은 기본적으로 생략')
    parser.add_argument('--single', action='store_true', help='자동 작업 분리 비활성화')
    parser.add_argument('--track', action='store_true', help='단일 작업도 비대화형 JSON 실행으로 토큰 기록')
    parser.add_argument('--no-planner', action='store_true', help='로컬 Planner 생략, 기존 키워드 방식')
    parser.add_argument('--interactive', action='store_true', help='Tab 작업 대기열 모드')
    parser.add_argument('--confirm', action='store_true', help='실행 전 확인')
    args = parser.parse_args()
    if args.prompt and (args.file or args.template):
        parser.error('직접 입력, --file, --template 중 하나만 사용하세요.')
    if args.interactive:
        if args.dry_run or args.confirm:
            parser.error('--interactive에서는 --dry-run/--confirm을 사용할 수 없습니다.')
        if not config.get('queue', {}).get('enabled', True):
            parser.error('queue 기능이 비활성화되어 있습니다.')
        if not shutil.which('codex'):
            parser.error('Codex CLI가 PATH에 없습니다.')
        import interactive_cli
        raise SystemExit(interactive_cli.run(config, args))
    template = None
    if args.template:
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.template):
            parser.error('올바르지 않은 템플릿 이름입니다.')
        template = args.template
        prompt, source = load_prompt(TEMPLATE_DIR / f'{template}.md')
    elif args.file:
        prompt, source = load_prompt(args.file)
        if source.parent == TEMPLATE_DIR.resolve() and source.suffix == '.md':
            template = source.stem
    elif args.prompt:
        prompt, source = ' '.join(args.prompt).strip(), '직접 입력'
    else:
        prompt, source = load_prompt(DEFAULT_PROMPT_PATH)
    if not prompt:
        parser.error('작업 요청이 비어 있습니다.')
    run_id = uuid.uuid4().hex
    tasks = select_tasks(prompt, config, template, args, run_id)
    print(f'Source  : {source}')
    print(f'Mode    : {"새 세션" if args.new else "지정 세션 재개" if args.session else "최근 세션 재개"}')
    print(f'Calls   : {len(tasks)}')
    for i, task in enumerate(tasks, 1):
        profile = config['profiles'].get(task.profile, {})
        print(f'[{i}] Profile : {task.profile or "Codex 기본 설정"}')
        print(f'    Model   : {profile.get("model", "Codex 기본 설정")}')
        print(f'    Effort  : {profile.get("effort", "Codex 기본 설정")}')
        print(f'    Reason  : {task.reason}')
        if args.dry_run:
            print(f'    Task    : {task.prompt}')
    command = []
    if len(tasks) == 1:
        command = exec_command(tasks[0], config, args.session, new=args.new) if args.track else interactive_command(tasks[0], config, args)
        print('Command : ' + shlex.join(command[:-1]) + ' <prompt>')
    else:
        print('Execution: codex exec --json, 순차 실행 / 동일 thread ID')
    if args.dry_run:
        print('[DRY RUN] Codex를 실행하지 않습니다.')
        return
    if shutil.which('codex') is None:
        raise SystemExit('Codex CLI가 설치되어 있지 않거나 PATH에 없습니다.')
    if args.confirm and not args.yes and input('실행하시겠습니까? [Y/n]: ').strip().lower() not in ('', 'y', 'yes'):
        print('실행을 취소했습니다.')
        return
    if len(tasks) == 1:
        started = time.monotonic()
        if args.track:
            ok, session, usage, code = run_exec(
                command, tasks[0].prompt, args.session, require_marker=False, new_session=args.new)
            record_usage(tasks[0], config, run_id, 1, 1, 'tracked_single', session or args.session, usage, time.monotonic()-started, 'turn_completed' if ok else 'failed', code)
            raise SystemExit(0 if ok else 1)
        code = subprocess.run(command, cwd=PROJECT_ROOT).returncode
        record_usage(tasks[0], config, run_id, 1, 1, 'interactive', args.session, {}, time.monotonic()-started, 'process_exit' if code == 0 else 'failed', code)
        raise SystemExit(code)
    raise SystemExit(run_sequence(tasks, config, args, prompt, run_id))


if __name__ == '__main__':
    main()

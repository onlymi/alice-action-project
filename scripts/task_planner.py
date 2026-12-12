"""Local, plan-only Ollama client; no external packages or tool execution."""
import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, ProxyHandler, HTTPRedirectHandler

URL = 'http://127.0.0.1:11434/api/chat'
FIELDS = ['timestamp_utc', 'run_id', 'model', 'status', 'duration_seconds',
          'load_seconds', 'prompt_seconds', 'generation_seconds', 'input_tokens',
          'output_tokens', 'tasks', 'error_type']

class PlannerError(Exception):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def validate_settings(settings):
    if not isinstance(settings, dict):
        raise ValueError('planner must be an object')
    for key in ('enabled', 'think', 'fallback_to_keyword', 'track_usage'):
        if key in settings and type(settings[key]) is not bool:
            raise ValueError(f'planner.{key} must be boolean')
    if settings.get('provider', 'ollama') != 'ollama':
        raise ValueError('Only local Ollama is supported')
    model = settings.get('model', 'qwen3:4b')
    if not isinstance(model, str) or not model.strip() or 'cloud' in model.lower() or '/' in model:
        raise ValueError('Use a local Ollama model tag, not a cloud model')
    for key, default, lo, hi in [('num_ctx', 4096, 2048, 32768), ('timeout_seconds', 60, 1, 600)]:
        value = settings.get(key, default)
        if type(value) is not int or not lo <= value <= hi:
            raise ValueError(f'planner.{key} must be an integer in {lo}..{hi}')
    temperature = settings.get('temperature', 0)
    if type(temperature) not in (int, float) or not 0 <= temperature <= 1:
        raise ValueError('planner.temperature must be in 0..1')
    if not isinstance(settings.get('policy_path', 'docs/codex/model-routing.md'), str):
        raise ValueError('planner.policy_path must be a string')
    if type(settings.get('keep_alive', '30m')) not in (str, int):
        raise ValueError('planner.keep_alive must be a duration or integer')


def schema(profiles, max_tasks=20):
    return {'type': 'object', 'additionalProperties': False, 'required': ['tasks'],
            'properties': {'tasks': {'type': 'array', 'minItems': 1, 'maxItems': max_tasks,
                'items': {'type': 'object', 'additionalProperties': False,
                          'required': ['profile', 'prompt'], 'properties': {
                              'profile': {'type': 'string', 'enum': list(profiles)},
                              'prompt': {'type': 'string', 'minLength': 1}}}}}}


def validate_plan(result, profiles, max_tasks=20):
    if not isinstance(result, dict) or set(result) != {'tasks'}:
        raise PlannerError('Invalid plan object')
    tasks = result['tasks']
    if not isinstance(tasks, list) or not 1 <= len(tasks) <= max_tasks:
        raise PlannerError('Invalid task count')
    for task in tasks:
        if not isinstance(task, dict) or set(task) != {'profile', 'prompt'}:
            raise PlannerError('Invalid task fields')
        if not isinstance(task['profile'], str) or task['profile'] not in profiles:
            raise PlannerError('Unknown profile')
        if not isinstance(task['prompt'], str) or not task['prompt'].strip() or len(task['prompt']) > 20000:
            raise PlannerError('Invalid task prompt')
    return tasks


def record(root, settings, run_id, response, elapsed, status, count, error):
    if not settings.get('track_usage', True):
        return
    def seconds(key):
        v = response.get(key)
        return round(v / 1e9, 4) if type(v) in (int, float) and v >= 0 else None
    row = [datetime.now(timezone.utc).isoformat(), run_id, settings.get('model', 'qwen3:4b'),
           status, round(elapsed, 4), seconds('load_duration'), seconds('prompt_eval_duration'),
           seconds('eval_duration'), response.get('prompt_eval_count'), response.get('eval_count'), count, error]
    try:
        import fcntl
        path = root / 'outputs/codex/planner_history.csv'
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open('a+', encoding='utf-8', newline='') as f:
            fcntl.flock(f, fcntl.LOCK_EX)
            f.seek(0, 2)
            writer = csv.writer(f)
            if f.tell() == 0:
                writer.writerow(FIELDS)
            writer.writerow(row)
            f.flush()
    except (OSError, ImportError):
        print('[Planner] CSV 기록 실패', flush=True)


def plan(prompt, config, root, run_id, dry_run=False, *, explicit_count=None):
    settings = config['planner']
    profiles = [name for name in config['profiles'] if explicit_count is not None or name != 'advanced']
    routing = config.get('task_routing', {})
    max_tasks = min(20, max(1, routing.get('max_calls', 5))) if routing.get('enabled', False) else 1
    if explicit_count is not None:
        max_tasks = explicit_count
    started = time.monotonic()
    response = {}
    status, count, error = 'failed', None, None
    try:
        policy_path = (root / settings.get('policy_path', 'docs/codex/model-routing.md')).resolve()
        if not policy_path.is_relative_to(root.resolve()):
            raise PlannerError('Policy must be inside project')
        policy = policy_path.read_text(encoding='utf-8')
        if not policy.strip():
            raise PlannerError('Empty routing policy')
        system = ('You are a plan-only task classifier. Return JSON only. Never execute tools. '
                  'Use the policy below. Split only clearly independent requested actions; preserve order, '
                  'dependencies, filenames, exact formulas and all user constraints. Do not turn context, '
                  'examples, negated actions or conditions into tasks. Keep tightly coupled or ambiguous '
                  'actions together and choose the higher appropriate profile. Do not invent tasks. '
                  'Keep implementation, verification, and documentation of the same objective together. '
                  'Do not split checklists or constraints into tasks. '
                  f'Use at most {max_tasks} tasks and avoid unnecessary model switches. '
                  'When unclear choose standard. Use the user language. Safe Git commits use balanced. '
                  'Do not add training, CV, test evaluation, augmentation or full feature recomputation. '
                  'The original request remains authoritative. Return only tasks with profile and prompt.\n\n'
                  + policy)
        if explicit_count is not None:
            system += (f'\n\nThe user supplied an explicit Task Routing section. Return exactly {explicit_count} '
                       'tasks, one for each numbered Task, in the given order with the specified profiles. '
                       'Use each Task line as its work scope. CX handles merging after classification. '
                       'The full original request will accompany every stage.')
        payload = {'model': settings.get('model', 'qwen3:4b'), 'stream': False,
                   'think': settings.get('think', False), 'keep_alive': settings.get('keep_alive', '30m'),
                   'format': schema(profiles, max_tasks), 'messages': [
                       {'role': 'system', 'content': system}, {'role': 'user', 'content': prompt}],
                   'options': {'temperature': settings.get('temperature', 0),
                               'num_ctx': settings.get('num_ctx', 4096), 'num_predict': 1500}}
        request = Request(URL, data=json.dumps(payload, ensure_ascii=False).encode('utf-8'),
                          headers={'Content-Type': 'application/json'}, method='POST')
        opener = build_opener(ProxyHandler({}), NoRedirect())
        with opener.open(request, timeout=settings.get('timeout_seconds', 60)) as stream:
            response = json.loads(stream.read(2_000_001))
        if not isinstance(response, dict):
            response = {}
            raise PlannerError('Invalid Ollama response')
        if response.get('done') is not True or response.get('done_reason') == 'length':
            raise PlannerError('Incomplete Ollama response')
        tasks = validate_plan(json.loads(response['message']['content']), profiles, max_tasks)
        count, status = len(tasks), 'ok'
        return tasks
    except (OSError, ValueError, KeyError, TypeError, PlannerError) as exc:
        error = type(exc).__name__
        if isinstance(exc, HTTPError):
            reason = f'로컬 Ollama HTTP {exc.code}'
        elif isinstance(exc, TimeoutError) or (isinstance(exc, URLError) and isinstance(exc.reason, TimeoutError)):
            reason = '로컬 Ollama 응답 시간 초과'
        elif isinstance(exc, URLError):
            reason = f'로컬 Ollama 연결 실패 ({type(exc.reason).__name__})'
        elif isinstance(exc, PlannerError):
            reason = str(exc)  # Only fixed validation messages; never dump response bodies.
        elif isinstance(exc, json.JSONDecodeError):
            reason = 'Ollama 응답 또는 작업 계획의 JSON 형식 오류'
        elif isinstance(exc, OSError):
            reason = f'라우팅 정책 파일 읽기 실패 ({error})'
        else:
            reason = f'Ollama 응답 필드 오류 ({error})'
        raise PlannerError(reason) from exc
    finally:
        elapsed = time.monotonic() - started
        print(f'[Planner] {status}: {elapsed:.2f}s', flush=True)
        if not dry_run:
            record(root, settings, run_id, response, elapsed, status, count, error)

"""Project-local queue UI; Codex calls remain sequential and noninteractive."""
import asyncio
import hashlib
import json
import os
import re
import signal
import sys
import time
import uuid

from contextlib import redirect_stdout, redirect_stderr
from prompt_toolkit.application import Application
from prompt_toolkit.document import Document
from prompt_toolkit.layout import Layout, HSplit, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.widgets import TextArea
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding import KeyBindings

import codex_router as router
from task_queue import Request, TaskQueue
from task_status import Status, MARKERS, classify as classify_status, line_style
from prompt_toolkit.lexers import Lexer
from prompt_toolkit.formatted_text import StyleAndTextTuples
from prompt_toolkit.mouse_events import MouseEventType
from typing import Callable

class StatusLexer(Lexer):
    def lex_document(self, document: Document) -> Callable[[int], StyleAndTextTuples]:
        lines = document.lines
        def get_line(i: int) -> StyleAndTextTuples:
            return [(line_style(lines[i]), lines[i])]
        return get_line


def no_recent_session(message):
    # Only explicit absence diagnostics; never retry generic failures.
    return bool(re.fullmatch(r'(?:error:\s*)?no (?:previous |recent |resumable )?sessions? (?:found|available)(?: to resume)?(?:\.\s*start a new session first)?[.!]?', message.strip(), re.I))


def safe_display(value, limit=3000):
    text = str(value or '')
    text = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', text)
    text = ''.join(c for c in text if c in '\n\t' or c.isprintable())
    text = re.sub(r'(?i)(bearer\s+|(?:api[_-]?key|password|token|secret)\s*[=:]\s*)[^\s,;]+', r'\1[REDACTED]', text)
    return text[:limit] + ('\n… (출력 생략)' if len(text)>limit else '')


class PlannerFailure(RuntimeError):
    pass


class Controller:
    def __init__(self, config, args):
        self.config, self.args = config, args
        self.queue = TaskQueue(config.get('queue', {}).get('max_pending_tasks', 20))
        self.wake = asyncio.Event()
        self.session = args.session
        self.new = args.new
        self.active = False
        self.current_request = None
        self.paused = False
        self.cancelled = False
        self.closing = False
        self.process = None
        self.status = '대기 중'
        self.last_status = None
        self.prefetch_enabled = config.get('queue', {}).get('prefetch_planning', True)
        self.prefetch_job = None
        self.prefetch_request = None
        self.prefetch_valid = False
        self.prefetch_policy = None
        self.executing = False
        self.planner_lock = asyncio.Lock()

    async def classify(self, request, run_id):
        def call():
            try:
                return router.select_tasks(request.prompt, self.config, request.template, self.args, run_id)
            except SystemExit as exc:
                raise PlannerFailure(str(exc)) from exc
        async with self.planner_lock:
            return await asyncio.to_thread(call)

    def policy_stamp(self):
        path = router.PROJECT_ROOT / self.config.get("planner", {}).get("policy_path", "docs/codex/routing-policy.md")
        try:
            return hashlib.sha256(path.read_bytes()).digest()
        except OSError:
            return None

    def refresh_prefetch(self):
        head = (self.queue.pending[0] if self.prefetch_enabled
                and not self.paused and not self.closing and self.queue.pending else None)
        if self.prefetch_job is not None:
            if head is not self.prefetch_request and self.prefetch_valid:
                self.prefetch_valid = False
                print('[Prefetch] 기존 분석 무효화')
            if not self.prefetch_valid and self.prefetch_job.done():
                self.prefetch_job = self.prefetch_request = None
        if self.executing and head is not None and self.prefetch_job is None:
            self.prefetch_request = head
            self.prefetch_valid = True
            self.prefetch_policy = self.policy_stamp()
            self.prefetch_job = asyncio.create_task(self.prefetch(head))
            self.prefetch_job.add_done_callback(lambda _: self.refresh_prefetch())

    async def prefetch(self, request):
        run_id = uuid.uuid4().hex
        started = time.monotonic()
        print('[Prefetch] 첫 번째 대기 요청 분석 시작')
        try:
            tasks = await self.classify(request, run_id)
        except Exception as exc:
            print(f'[Prefetch] 분석 실패: {type(exc).__name__}')
            return None
        if self.prefetch_valid and self.prefetch_request is request:
            print(f'[Prefetch] 분석 완료: {time.monotonic()-started:.2f}s')
        else:
            print('[Prefetch] 무효화된 분석 결과 폐기')
        return run_id, tasks

    async def take_plan(self, request):
        job = self.prefetch_job
        valid = job is not None and self.prefetch_valid and self.prefetch_request is request
        stamp = self.prefetch_policy
        # Detach before awaiting: no callback may replace a claimed plan.
        self.prefetch_job = self.prefetch_request = None
        self.prefetch_valid = False
        if job is not None:
            result = await job
            if valid and result is not None and stamp == self.policy_stamp():
                print('[Planner] 사전 분석 결과 사용')
                return result
        if self.cancelled:
            return uuid.uuid4().hex, []
        run_id = uuid.uuid4().hex
        return run_id, await self.classify(request, run_id)

    def enqueue(self, text):
        if self.queue.editing is not None:
            self.queue.finish_edit(text)
            print('[Queue] 수정 완료')
        else:
            self.queue.add(Request(text))
            print('[Queue] 등록 완료')
        self.refresh_prefetch()
        self.wake.set()

    def show(self):
        print(f'[Queue] {len(self.queue)}개 / {self.status}')
        for i, request in enumerate(self.queue.pending, 1):
            print(f' {i}. {request.prompt}')
        if self.queue.editing:
            print(' (마지막 요청 수정 중: 실행 보류)')

    def interrupt(self):
        self.paused = True
        self.cancelled = True
        self.status = '일시 중단'
        self.refresh_prefetch()
        if self.process is not None and self.process.returncode is None:
            try:
                os.killpg(self.process.pid, signal.SIGINT)
            except ProcessLookupError:
                pass
        self.wake.set()

    async def terminate(self, process):
        if process.returncode is not None:
            return
        for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(process.pid, sig)
            except ProcessLookupError:
                break
            try:
                await asyncio.wait_for(process.wait(), 3)
                return
            except asyncio.TimeoutError:
                continue
        await process.wait()

    async def execute(self, command, prompt):
        usage, thread, final = {}, None, ''
        completed = failed = False
        self.no_session = False
        absence = False
        activity = False
        expected = self.session
        process = await asyncio.create_subprocess_exec(
            *command, cwd=router.PROJECT_ROOT, stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            start_new_session=True, limit=8 * 1024 * 1024)
        self.process = process
        assert process.stdin is not None and process.stdout is not None and process.stderr is not None
        stdin, stdout, stderr_stream = process.stdin, process.stdout, process.stderr

        async def stderr():
            nonlocal absence
            while line := await stderr_stream.readline():
                message = line.decode('utf-8', 'replace').rstrip()
                absence |= no_recent_session(message)
                print('[Codex] ' + safe_display(message), flush=True)

        async def watchdog():
            while process.returncode is None:
                if self.cancelled:
                    await self.terminate(process)
                    return
                await asyncio.sleep(0.1)

        err_task = asyncio.create_task(stderr())
        watch_task = asyncio.create_task(watchdog())
        try:
            try:
                stdin.write(prompt.encode('utf-8'))
                await stdin.drain()
            except (BrokenPipeError, ConnectionResetError):
                pass
            finally:
                stdin.close()
            while line := await stdout.readline():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if not isinstance(event, dict):
                    continue
                typ = event.get('type')
                if typ == 'thread.started':
                    thread = event.get('thread_id')
                    if not isinstance(thread, str) or not thread or (expected and expected != thread):
                        failed = True
                        await self.terminate(process)
                        break
                    # Capture ID even if the turn subsequently fails.
                    self.session, self.new = thread, False
                    print(f'[Session] {thread}')
                elif typ in ('turn.failed', 'error'):
                    failed = True
                    message = event.get('message') or event.get('error', {})
                    if isinstance(message, dict):
                        message = message.get('message', '')
                    absence |= no_recent_session(str(message))
                    print('[Codex] 실행 오류: ' + safe_display(message), flush=True)
                elif typ == 'turn.completed':
                    activity = True
                    completed = True
                    if isinstance(event.get('usage'), dict):
                        usage = event['usage']
                elif typ in ('item.started', 'item.completed'):
                    activity = True
                    item = event.get('item', {})
                    if not isinstance(item, dict):
                        continue
                    kind = item.get('type')
                    if kind == 'agent_message' and typ == 'item.completed':
                        final = str(item.get('text', ''))
                        visible = '\n'.join(line for line in final.splitlines() if line.strip() not in MARKERS)
                        if visible:
                            print(safe_display(visible, 16000), flush=True)
                    elif kind == 'command_execution':
                        if typ == 'item.started':
                            print('[Command] ' + safe_display(item.get('command', '(명령 미제공)')), flush=True)
                        else:
                            output = item.get('aggregated_output')
                            if output:
                                print(safe_display(output), flush=True)
                            exit_code = item.get('exit_code')
                            if isinstance(exit_code, int) and exit_code != 0:
                                print(f'[CODE ERROR] 명령 실패 (exit={exit_code}); 원인 및 복구 여부 확인 필요')
                            print(f'[Command] 종료 · exit={exit_code if exit_code is not None else "미제공"} · {item.get("status", "unknown")}', flush=True)
                    elif kind == 'file_change' and typ == 'item.completed':
                        for change in item.get('changes', []):
                            if isinstance(change, dict):
                                print('[File] ' + safe_display(f'{change.get("kind", "change")} {change.get("path", "")}'), flush=True)
            code = await process.wait()
            await err_task
            self.no_session = bool(code != 0 and absence and not thread and not activity and not self.cancelled)
            self.last_status = classify_status(code=code, completed=completed, failed=failed,
                                               cancelled=self.cancelled, thread=thread, final=final)
            return self.last_status == Status.SUCCESS, thread, usage, code
        finally:
            if process.returncode is None:
                await self.terminate(process)
            for task in (watch_task, err_task):
                if not task.done():
                    task.cancel()
            await asyncio.gather(watch_task, err_task, return_exceptions=True)
            self.process = None

    async def run_request(self, request):
        self.status = 'Planner 분류 중'
        self.last_status = None
        try:
            run_id, tasks = await self.take_plan(request)
        except PlannerFailure:
            self.last_status = Status.PLANNER_ERROR
            print('[PLANNER ERROR] 분류 실패 · 실행 중단')
            return False
        if any('Planner 실패' in task.reason for task in tasks):
            print('[PLANNER ERROR] Qwen 실패 · 보수적 fallback 사용')
        if self.cancelled:
            return False
        if not tasks:
            self.last_status = Status.UNVERIFIED
            return False
        self.executing = True
        self.refresh_prefetch()
        print(f'[Planner] {len(tasks)}회 호출 예정')
        for i, task in enumerate(tasks, 1):
            if self.cancelled:
                return False
            self.last_status = None
            profile = self.config['profiles'].get(task.profile, {})
            self.status = f'{i}/{len(tasks)} {task.profile or "default"}'
            print(f'[Task {i}/{len(tasks)}] {profile.get("model", "Codex 기본값")} / {profile.get("effort", "기본값")}')
            instruction = (
                f'현재 단계 {i}/{len(tasks)}만 수행하세요. 원 요청의 제한 및 AGENTS.md를 준수하세요. '
                '요청하지 않은 후속 작업을 수행하지 마세요. 학습/CV/Test/증강/전체 특징 재계산은 명시적 허가가 필요합니다. '
                f'실제 완료를 검증한 경우만 마지막 줄에 {router.SUCCESS_MARKER}, '
                '최종 응답에는 완료 항목, 미완료 항목, 검증 근거와 사유를 명시하세요. 마지막 줄은 다음 중 정확히 하나: '
                'CX_TASK_STATUS: SUCCESS (검증된 완료), CX_TASK_STATUS: CODE_ERROR (미해결 코드/테스트 오류), '
                'CX_TASK_STATUS: BLOCKED (정보/권한 부족), CX_TASK_STATUS: PARTIAL (일부 완료), '
                'CX_TASK_STATUS: UNVERIFIED (근거 부족). 중간 오류를 해결했다면 SUCCESS 가능.\n\n'
                f'[원 요청]\n{request.prompt}\n\n[현재 작업]\n{task.prompt}')
            command = router.exec_command(task, self.config, self.session, new=self.new)
            started = time.monotonic()
            ok, thread, usage, code = await self.execute(command, instruction)
            if (not ok and not self.session and not self.new and not self.args.session
                    and not self.cancelled and getattr(self, 'no_session', False)):
                print('[Session] 기존 세션 없음 → 새 세션 생성', flush=True)
                self.new = True
                ok, thread, usage, code = await self.execute(
                    router.exec_command(task, self.config, None, new=True), instruction)
            if self.cancelled:
                self.last_status = Status.CANCELLED
            elif self.last_status is None:
                self.last_status = Status.SUCCESS if ok else Status.UNVERIFIED
            if not ok and i > 1 and self.last_status == Status.BLOCKED:
                self.last_status = Status.PARTIAL
            print(f'[{self.last_status.value}] 단계 {i}/{len(tasks)} · {"완료 보고 수신 (독립 검증 아님)" if ok else "미완료 또는 실패"}')
            elapsed = time.monotonic() - started
            print(f'[Task] {"완료 보고 수신" if ok else "실패 또는 미완료"} · {elapsed:.2f}s · exit={code}', flush=True)
            print('[Usage] Input: {} | Cached: {} | Output: {}'.format(
                *(usage.get(k, '미제공') for k in ('input_tokens', 'cached_input_tokens', 'output_tokens'))), flush=True)
            router.record_usage(task, self.config, run_id, i, len(tasks), 'queue', thread or self.session,
                                usage, time.monotonic()-started, 'reported_success' if ok else self.last_status.value.lower().replace(' ', '_'), code)
            if not ok:
                return False
        return True

    async def worker(self):
        while not self.closing:
            await self.wake.wait()
            self.wake.clear()
            if self.closing:
                break
            while not self.paused and not self.closing:
                request = self.queue.pop()
                if request is None:
                    break
                self.active, self.cancelled = True, False
                self.current_request = request
                try:
                    ok = await self.run_request(request)
                except Exception as exc:
                    self.last_status = Status.CANCELLED if self.cancelled else Status.CODEX_ERROR
                    print(f'[{self.last_status.value}] 실행 실패: {type(exc).__name__}: {exc}')
                    ok = False
                finally:
                    self.active = False
                    self.current_request = None
                    self.executing = False
                if not ok:
                    if self.cancelled:
                        self.last_status = Status.CANCELLED
                    if self.last_status is None:
                        self.last_status = Status.UNVERIFIED
                    print(f'[{self.last_status.value}] 요청 중단')
                    self.paused = True
                    self.refresh_prefetch()
                    self.status = '중단됨'
                    print('[Queue] 현재 요청 중단. 남은 요청은 유지됩니다. /continue로 다음 요청 실행, /clear로 삭제.')
                else:
                    self.status = '대기 중'
                    print('[Queue] 요청 완료')


def initial_request(args):
    if args.template:
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.template):
            raise ValueError('올바르지 않은 템플릿 이름입니다.')
        text, _ = router.load_prompt(router.TEMPLATE_DIR / f'{args.template}.md')
        return Request(text, args.template)
    if args.file:
        text, path = router.load_prompt(args.file)
        template = path.stem if path.parent == router.TEMPLATE_DIR.resolve() and path.suffix == '.md' else None
        return Request(text, template)
    if args.prompt:
        return Request(' '.join(args.prompt))
    return None  # Bare queue mode waits for explicit input; /load reads current.md.


class LogStream:
    """Send output from the event loop and planner threads to the UI safely."""
    encoding = 'utf-8'
    errors = 'replace'

    def __init__(self, loop, append):
        self.loop, self.append = loop, append

    def write(self, text):
        if text:
            self.loop.call_soon_threadsafe(self.append, text)
        return len(text)

    def flush(self):
        pass

    def isatty(self):
        return False


def append_log(buffer, text, follow=True, limit=200000):
    combined = buffer.text + text
    dropped = max(0, len(combined) - limit)
    position = len(combined) - dropped if follow else max(0, buffer.cursor_position - dropped)
    buffer.set_document(Document(combined[dropped:], position), bypass_readonly=True)


class LogNavigation:
    """Navigate the log buffer without changing the input buffer or focus."""
    def __init__(self, buffer):
        self.buffer = buffer
        self.follow = True
        self.unread = 0

    def append(self, text):
        if not self.follow:
            self.unread += text.count('\n')
        append_log(self.buffer, text, self.follow)

    def latest(self):
        self.follow = True
        self.unread = 0
        self.buffer.cursor_position = len(self.buffer.text)

    def move(self, rows):
        doc = self.buffer.document
        target = doc.cursor_position_row + rows
        if rows > 0 and target >= doc.line_count - 1:
            self.latest()
        else:
            self.follow = False
            self.buffer.cursor_position = doc.translate_row_col_to_index(max(0, target), 0)

    def mouse(self, event, fallback):
        if event.event_type == MouseEventType.SCROLL_UP:
            self.move(-3)
        elif event.event_type == MouseEventType.SCROLL_DOWN:
            self.move(3)
        else:
            return fallback(event)
        return None


async def main(config, args):
    controller = Controller(config, args)
    kb = KeyBindings()
    log = TextArea(lexer=StatusLexer(), read_only=True, scrollbar=True, wrap_lines=True, focusable=True)
    entry = TextArea(height=3, prompt='cx> ', multiline=True, wrap_lines=True)
    nav = LogNavigation(log.buffer)
    original_mouse = log.control.mouse_handler
    log.control.mouse_handler = lambda mouse_event: nav.mouse(mouse_event, original_mouse)

    def preview(request):
        return ' '.join(request.prompt.split())[:160] if request else '없음'

    def queue_panel():
        pending = list(controller.queue.pending)
        lines = ['실행 중: ' + preview(controller.current_request)]
        lines += [f'대기 {i}. {preview(req)}' for i, req in enumerate(pending[:3], 1)]
        if len(pending) > 3:
            lines.append(f'외 {len(pending)-3}개 · /queue 전체 보기')
        if controller.queue.editing:
            lines.append('대기 요청 수정 중')
        return '\n'.join(lines)

    def status():
        last = f' | 마지막: {controller.last_status.value}' if controller.last_status else ''
        scroll = '' if nav.follow else f' | 이전 로그 · 새 로그 {nav.unread}줄'
        return f'{controller.status}{last} | 대기 {len(controller.queue)}{scroll} | PgUp/PgDn · F3 최신 · /help'

    app = Application(layout=Layout(HSplit([
        Window(FormattedTextControl('CX Interactive — 실행 로그'), height=1),
        log,
        Window(FormattedTextControl(queue_panel), height=6, wrap_lines=False),
        Window(FormattedTextControl('─' * 100), height=1),
        entry,
        Window(FormattedTextControl(lambda: [(line_style(f'[{controller.last_status.value}]') if controller.last_status else '', status())]), height=1),
    ]), focused_element=entry), key_bindings=kb, full_screen=True, mouse_support=True, refresh_interval=0.2)

    def receive(text):
        nav.append(text)
        app.invalidate()

    def submit(event):
        b = entry.buffer
        text = b.text.strip()
        if not text:
            return
        try:
            if controller.queue.editing is not None:
                controller.enqueue(text)
            else:
                print('cx> ' + safe_display(text, 16000))
                if text == '/exit':
                    if controller.active or len(controller.queue):
                        print('[Queue] 실행 중 또는 대기 요청이 남아 있습니다.')
                    else:
                        app.exit()
                elif text in ('/help', '/h'):
                    print('\n[명령어]\n/help, /h   도움말\n/queue      대기 요청 목록\n/remove N   N번째 대기 요청 삭제\n/clear      대기 요청 전체 삭제\n/stop       현재 작업 취소 및 일시정지\n/continue   대기열 재개\n/load       current.md 등록\n/exit       종료\n[단축키]\nEnter/Tab   요청 등록\nAlt+Enter   줄바꿈\nShift+←     마지막 대기 요청 수정\nCtrl+C      입력 삭제 또는 작업 취소\n마우스 휠   로그 탐색 (입력 포커스 유지)\nPgUp/PgDn   전역 로그 탐색\nF2          로그/입력 전환\nF3          최신 로그 및 입력창 복귀\n[규칙] 첫 대기 요청만 사전 분석; 삭제/수정 시 무효화. Codex는 순차 실행. 취소는 롤백이 아닙니다.')
                elif text == '/queue':
                    controller.show()
                elif text.startswith('/remove '):
                    controller.queue.remove(int(text.split()[1]))
                    controller.refresh_prefetch()
                    controller.wake.set()
                elif text == '/clear':
                    controller.queue.clear()
                    controller.refresh_prefetch()
                    print('[Queue] 대기 요청 삭제 (실행 중 작업은 유지)')
                elif text == '/stop':
                    controller.interrupt()
                elif text == '/continue':
                    if controller.active:
                        print('[Queue] 현재 작업 종료를 먼저 기다리세요.')
                    else:
                        controller.paused = controller.cancelled = False
                        controller.status = '대기 중'
                        controller.wake.set()
                elif text == '/load':
                    try:
                        prompt, _ = router.load_prompt(router.DEFAULT_PROMPT_PATH)
                    except SystemExit as exc:
                        raise ValueError(str(exc)) from exc
                    controller.enqueue(prompt)
                elif text.startswith('/'):
                    print('[Queue] 알 수 없는 명령. /help')
                else:
                    controller.enqueue(text)

            b.reset()
        except (ValueError, IndexError) as exc:
            print(f'[Queue] {exc}')
        app.invalidate()

    input_focus = Condition(lambda: app.layout.has_focus(entry))

    @kb.add('enter', filter=input_focus, eager=True)
    @kb.add('tab', filter=input_focus, eager=True)
    def register(event):
        submit(event)

    @kb.add('escape', 'enter', filter=input_focus, eager=True)
    def newline(event):
        entry.buffer.insert_text('\n')

    @kb.add('f2', eager=True)
    def switch_focus(event):
        if app.layout.has_focus(entry):
            nav.follow = False
            app.layout.focus(log)
        else:
            app.layout.focus(entry)

    @kb.add('f3', eager=True)
    def latest(event):
        nav.latest()
        app.layout.focus(entry)

    @kb.add('pageup', eager=True)
    def page_up(event):
        info = log.window.render_info
        nav.move(-max(1, (info.window_height if info else 10) - 1))

    @kb.add('pagedown', eager=True)
    def page_down(event):
        info = log.window.render_info
        nav.move(max(1, (info.window_height if info else 10) - 1))

    @kb.add('s-left', filter=input_focus, eager=True)
    def edit(event):
        b = entry.buffer
        if b.text:
            print('[Queue] 입력창을 비운 뒤 Shift+←를 누르세요.')
            return
        request = controller.queue.begin_edit()
        if request is None:
            print('[Queue] 수정할 대기 요청이 없습니다.')
            return
        controller.refresh_prefetch()
        b.text = request.prompt
        b.cursor_position = len(b.text)
        print('[Queue] 수정 중: Tab/Enter 저장, Ctrl+C 취소')

    @kb.add('c-c', eager=True)
    def interrupt(event):
        if controller.queue.editing is not None:
            controller.queue.cancel_edit()
            controller.refresh_prefetch()
            entry.buffer.reset()
            controller.wake.set()
            print('[Queue] 수정 취소: 원문 복원')
        elif entry.buffer.text:
            entry.buffer.reset()
        else:
            controller.interrupt()
            print('[Queue] 중단 요청. /continue로 재개')

    @kb.add('c-d', eager=True)
    def eof(event):
        if not controller.active and not len(controller.queue) and not entry.buffer.text:
            app.exit()

    initial = initial_request(args)
    if initial:
        controller.queue.add(initial)
        controller.wake.set()
    stream = LogStream(asyncio.get_running_loop(), receive)
    with redirect_stdout(stream), redirect_stderr(stream):
        worker = asyncio.create_task(controller.worker())
        print('대기열 모드: /load로 current.md 등록. F2로 로그 탐색, F3으로 최신 로그 복귀.')
        try:
            await app.run_async()
        finally:
            controller.closing = True
            controller.interrupt()
            await worker
            if controller.prefetch_job is not None:
                await controller.prefetch_job
    return 0


def run(config, args):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print('--interactive에는 실제 터미널이 필요합니다.', file=sys.stderr)
        return 2
    return asyncio.run(main(config, args))

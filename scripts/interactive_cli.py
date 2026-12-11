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

from prompt_toolkit import PromptSession
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.patch_stdout import patch_stdout

import codex_router as router
from task_queue import Request, TaskQueue


def no_recent_session(message):
    # Only explicit absence diagnostics; never retry generic failures.
    return bool(re.fullmatch(r'(?:error:\s*)?no (?:previous |recent |resumable )?sessions? (?:found|available)(?: to resume)?(?:\.\s*start a new session first)?[.!]?', message.strip(), re.I))


def safe_display(value, limit=3000):
    text = str(value or '')
    text = re.sub(r'\x1b\[[0-?]*[ -/]*[@-~]', '', text)
    text = ''.join(c for c in text if c in '\n\t' or c.isprintable())
    text = re.sub(r'(?i)(bearer\s+|(?:api[_-]?key|password|token|secret)\s*[=:]\s*)[^\s,;]+', r'\1[REDACTED]', text)
    return text[:limit] + ('\n… (출력 생략)' if len(text)>limit else '')


class Controller:
    def __init__(self, config, args):
        self.config, self.args = config, args
        self.queue = TaskQueue(config.get('queue', {}).get('max_pending_tasks', 20))
        self.wake = asyncio.Event()
        self.session = args.session
        self.new = args.new
        self.active = False
        self.paused = False
        self.cancelled = False
        self.closing = False
        self.process = None
        self.status = '대기 중'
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
                raise RuntimeError(str(exc)) from exc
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
                        visible = '\n'.join(line for line in final.splitlines() if line.strip() not in (router.SUCCESS_MARKER, router.FAILURE_MARKER))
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
                            print(f'[Command] 종료 · exit={exit_code if exit_code is not None else "미제공"} · {item.get("status", "unknown")}', flush=True)
                    elif kind == 'file_change' and typ == 'item.completed':
                        for change in item.get('changes', []):
                            if isinstance(change, dict):
                                print('[File] ' + safe_display(f'{change.get("kind", "change")} {change.get("path", "")}'), flush=True)
            code = await process.wait()
            await err_task
            self.no_session = bool(code != 0 and absence and not thread and not activity and not self.cancelled)
            marker = final.strip().splitlines()[-1] if final.strip() else ''
            ok = (code == 0 and completed and not failed and not self.cancelled
                  and bool(thread) and marker == router.SUCCESS_MARKER)
            return ok, thread, usage, code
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
        run_id, tasks = await self.take_plan(request)
        if self.cancelled:
            return False
        self.executing = True
        self.refresh_prefetch()
        print(f'[Planner] {len(tasks)}회 호출 예정')
        for i, task in enumerate(tasks, 1):
            if self.cancelled:
                return False
            profile = self.config['profiles'].get(task.profile, {})
            self.status = f'{i}/{len(tasks)} {task.profile or "default"}'
            print(f'[Task {i}/{len(tasks)}] {profile.get("model", "Codex 기본값")} / {profile.get("effort", "기본값")}')
            instruction = (
                f'현재 단계 {i}/{len(tasks)}만 수행하세요. 원 요청의 제한 및 AGENTS.md를 준수하세요. '
                '요청하지 않은 후속 작업을 수행하지 마세요. 학습/CV/Test/증강/전체 특징 재계산은 명시적 허가가 필요합니다. '
                f'실제 완료를 검증한 경우만 마지막 줄에 {router.SUCCESS_MARKER}, '
                f'미완료 또는 확인 필요 시 {router.FAILURE_MARKER}를 작성하세요.\n\n'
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
            elapsed = time.monotonic() - started
            print(f'[Task] {"완료 보고 수신" if ok else "실패 또는 미완료"} · {elapsed:.2f}s · exit={code}', flush=True)
            print('[Usage] Input: {} | Cached: {} | Output: {}'.format(
                *(usage.get(k, '미제공') for k in ('input_tokens', 'cached_input_tokens', 'output_tokens'))), flush=True)
            router.record_usage(task, self.config, run_id, i, len(tasks), 'queue', thread or self.session,
                                usage, time.monotonic()-started, 'reported_success' if ok else 'blocked', code)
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
                try:
                    ok = await self.run_request(request)
                except Exception as exc:
                    print(f'[Queue] 실행 실패: {type(exc).__name__}: {exc}')
                    ok = False
                finally:
                    self.active = False
                    self.executing = False
                if not ok:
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


async def main(config, args):
    controller = Controller(config, args)
    kb = KeyBindings()

    def submit(event):
        b = event.current_buffer
        text = b.text.strip()
        if not text:
            return
        try:
            controller.enqueue(text)
            b.reset()
        except ValueError as exc:
            print(f'[Queue] {exc}')

    @kb.add('escape', 'enter')
    def newline(event):
        event.current_buffer.insert_text('\n')

    @kb.add('tab', eager=True)
    def tab(event):
        submit(event)

    @kb.add('s-left', eager=True)
    def edit(event):
        b = event.current_buffer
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
            event.current_buffer.reset()
            controller.wake.set()
            print('[Queue] 수정 취소: 원문 복원')
        elif event.current_buffer.text:
            event.current_buffer.reset()
        else:
            controller.interrupt()
            print('[Queue] 중단 요청. /continue로 재개')

    session = PromptSession(key_bindings=kb, complete_while_typing=False,
                            bottom_toolbar=lambda: f'{controller.status} | 대기 {len(controller.queue)} | Tab 등록 · Shift+← 수정 · /help')
    initial = initial_request(args)
    if initial:
        controller.queue.add(initial)
        controller.wake.set()
    worker = asyncio.create_task(controller.worker())
    print('CX Queue — Enter/Tab 등록, Shift+← 마지막 대기 요청 수정, /help')
    print('대기열 모드는 입력을 기다립니다. current.md 실행: /load')
    try:
        with patch_stdout():
            while True:
                try:
                    text = (await session.prompt_async('cx> ')).strip()
                except EOFError:
                    if controller.active or len(controller.queue):
                        print('실행 중이거나 대기 요청이 있습니다. /clear 후 /exit 또는 작업 완료 후 종료하세요.')
                        continue
                    break
                if not text:
                    continue
                if controller.queue.editing is not None:
                    controller.enqueue(text)
                    continue
                try:
                    if text == '/exit':
                        if controller.active or len(controller.queue):
                            print('[Queue] 실행 중 또는 대기 요청이 남아 있습니다.')
                        else:
                            break
                    elif text in ('/help', '/h'):
                        print('\n[명령어]\n/help, /h   도움말\n/queue      대기 요청 목록\n/remove N   N번째 대기 요청 삭제\n/clear      대기 요청 전체 삭제\n/stop       현재 작업 취소 및 일시정지\n/continue   대기열 재개\n/load       current.md 등록\n/exit       종료\n[단축키]\nEnter/Tab   요청 등록\nAlt+Enter   줄바꿈\nShift+←     마지막 대기 요청 수정\nCtrl+C      입력 삭제 또는 작업 취소\n[규칙] 첫 대기 요청만 사전 분석; 삭제/수정 시 무효화. Codex는 순차 실행. 취소는 롤백이 아닙니다.')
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
                except ValueError as exc:
                    print(f'[Queue] {exc}')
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

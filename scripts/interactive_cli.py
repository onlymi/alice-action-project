"""Project-local queue UI; Codex calls remain sequential and noninteractive."""
import asyncio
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

    def enqueue(self, text):
        if self.queue.editing is not None:
            self.queue.finish_edit(text)
            print('[Queue] 수정 완료')
        else:
            self.queue.add(Request(text))
            print('[Queue] 등록 완료')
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
        expected = self.session
        process = await asyncio.create_subprocess_exec(
            *command, cwd=router.PROJECT_ROOT, stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            start_new_session=True, limit=8 * 1024 * 1024)
        self.process = process
        assert process.stdin is not None and process.stdout is not None and process.stderr is not None
        stdin, stdout, stderr_stream = process.stdin, process.stdout, process.stderr

        async def stderr():
            while line := await stderr_stream.readline():
                print('[Codex] ' + line.decode('utf-8', 'replace').rstrip())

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
                    print('[Codex] 실행 오류 이벤트 수신')
                elif typ == 'turn.completed':
                    completed = True
                    if isinstance(event.get('usage'), dict):
                        usage = event['usage']
                elif typ in ('item.started', 'item.completed'):
                    item = event.get('item', {})
                    if not isinstance(item, dict):
                        continue
                    kind = item.get('type')
                    if kind == 'agent_message' and typ == 'item.completed':
                        final = str(item.get('text', ''))
                        print(final)
                    elif kind == 'command_execution':
                        print('[Codex] 명령 ' + ('시작' if typ == 'item.started' else '종료'))
                    elif kind == 'file_change' and typ == 'item.completed':
                        print('[Codex] 파일 변경 이벤트')
            code = await process.wait()
            await err_task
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
        run_id = uuid.uuid4().hex
        # SystemExit inside a worker thread must not escape into the event loop.
        def classify():
            try:
                return router.select_tasks(request.prompt, self.config, request.template, self.args, run_id)
            except SystemExit as exc:
                raise RuntimeError(str(exc)) from exc
        self.status = 'Planner 분류 중'
        tasks = await asyncio.to_thread(classify)
        if self.cancelled:
            return False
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
                if not ok:
                    self.paused = True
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
        b.text = request.prompt
        b.cursor_position = len(b.text)
        print('[Queue] 수정 중: Tab/Enter 저장, Ctrl+C 취소')

    @kb.add('c-c', eager=True)
    def interrupt(event):
        if controller.queue.editing is not None:
            controller.queue.cancel_edit()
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
                    elif text == '/help':
                        print('/queue · /remove N · /clear · /continue · /stop · /load · /exit')
                    elif text == '/queue':
                        controller.show()
                    elif text.startswith('/remove '):
                        controller.queue.remove(int(text.split()[1]))
                        controller.wake.set()
                    elif text == '/clear':
                        controller.queue.clear()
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
    return 0


def run(config, args):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print('--interactive에는 실제 터미널이 필요합니다.', file=sys.stderr)
        return 2
    return asyncio.run(main(config, args))

"""Project-local queue UI; Codex turns run sequentially with in-terminal approvals."""
import asyncio
import hashlib
import json
import os
import re
import signal
import subprocess
import sys
import time
import tomllib
import uuid
from argparse import Namespace
from dataclasses import dataclass

from contextlib import redirect_stdout, redirect_stderr
from prompt_toolkit.application import Application
from prompt_toolkit.document import Document
from prompt_toolkit.layout import Layout, HSplit, Window
from prompt_toolkit.layout.containers import ConditionalContainer
from prompt_toolkit.layout.dimension import Dimension
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.widgets import TextArea
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding import KeyBindings

import codex_router as router
from codex_app_server import AppServer, Turn
from task_queue import Request, TaskQueue
from task_status import (
    Status, MARKERS, SUCCESS_STATUSES, classify as classify_status,
    diagnostic_status, error_message, line_style,
)
from prompt_toolkit.lexers import Lexer
from prompt_toolkit.formatted_text import StyleAndTextTuples
from prompt_toolkit.mouse_events import MouseEventType, MouseButton, MouseEvent
from types import NotImplementedType
from typing import Callable
from wcwidth import wcswidth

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


def separator_text(columns):
    return '─' * max(1, columns)


class PlannerFailure(RuntimeError):
    pass


@dataclass
class RetryPlan:
    request: Request
    tasks: list[router.Task]
    index: int
    session: str | None
    had_warnings: bool = False
    writer_conflict: bool = False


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
        self.server = None
        self.approvals = {}
        self.approval_number = 0
        self.status = '대기 중'
        self.last_status = None
        self.prefetch_enabled = config.get('queue', {}).get('prefetch_planning', True)
        self.prefetch_job = None
        self.prefetch_request = None
        self.prefetch_valid = False
        self.prefetch_policy = None
        self.executing = False
        self.planner_lock = asyncio.Lock()
        self.routing_args = Namespace(**vars(args))
        self.routing_revision = 0
        self.current_model: str | None = None
        self.last_model: str | None = None
        self.failed_plan: RetryPlan | None = None
        self.retry_pending = False
        self.fork_pending = False
        self.conflicted_session = None

    def set_model(self, mode):
        if mode != 'auto' and mode not in self.config['profiles']:
            choices = '|'.join(('auto', *self.config['profiles']))
            raise ValueError(f'사용법: /model {choices}')
        profile = None if mode == 'auto' else mode
        no_planner = False if mode == 'auto' else self.routing_args.no_planner
        if (profile, no_planner) != (self.routing_args.profile, self.routing_args.no_planner):
            self.routing_args = Namespace(**(vars(self.routing_args) | dict(profile=profile, no_planner=no_planner)))
            self.routing_revision += 1
            self.prefetch_valid = False

    def describe_model(self, task):
        profile = self.config['profiles'].get(task.profile, {})
        model = profile.get('model', '확인 불가 (CLI 기본값)')
        effort = profile.get('effort', '확인 불가')
        return f'{model} / 추론 {effort} / 프로필 {task.profile or "기본값"} / {task.reason}'

    def model_report(self):
        try:
            defaults = tomllib.loads((router.PROJECT_ROOT / '.codex/config.toml').read_text(encoding='utf-8'))
        except (OSError, ValueError):
            defaults = {}
        planner = self.config.get('planner', {})
        enabled = planner.get('enabled', False)
        fixed = self.routing_args.profile
        bypass = self.routing_args.no_planner or self.routing_args.single or fixed
        mode = f'{fixed} 고정' if fixed else ('Qwen 자동' if enabled and not bypass else '키워드 라우팅')
        state = '비활성' if not enabled else ('현재 설정에서 생략' if bypass else '활성 (서버 연결 미확인)')
        prefetch = '없음'
        job = self.prefetch_job
        if self.prefetch_valid and job is not None and self.prefetch_policy == self.policy_stamp():
            plan = job.result() if job.done() and not job.cancelled() else None
            prefetch = ('\n'.join(self.describe_model(task) for task in plan[1]) if plan
                        else '결과 없음' if job.done() else '분류 중')
        return (f'현재 요청 모델: {self.current_model or "없음"}\n'
                f'마지막 요청 모델: {self.last_model or "기록 없음"}\n'
                f'다음 요청 라우팅: {mode}\n'
                f'프로젝트 기본 모델: {defaults.get("model", "확인 불가")} / 추론 {defaults.get("model_reasoning_effort", "확인 불가")}\n'
                f'Qwen Planner: {planner.get("model", "설정값 없음")} · {state}\n'
                f'첫 대기 요청 사전 분석: {prefetch}')

    def schedule_retry(self, *, fork=False):
        if self.active or self.retry_pending or self.queue.editing is not None:
            raise ValueError('현재 요청 또는 대기열 수정을 먼저 마치세요.')
        if self.failed_plan is None:
            raise ValueError('재시도할 실행 계획이 없습니다.')
        if not self.failed_plan.session:
            raise ValueError('실패한 요청의 세션을 확인할 수 없어 재시도할 수 없습니다.')
        if fork and not self.failed_plan.writer_conflict:
            raise ValueError('세션 쓰기 충돌로 중단된 실행만 /fork로 이어갈 수 있습니다.')
        self.retry_pending = True
        self.fork_pending = fork
        self.paused = False
        self.prefetch_valid = False
        self.wake.set()

    async def classify(self, request, run_id):
        routing_args = Namespace(**(vars(self.routing_args) | {
            "request_type": "template" if request.template else "file" if request.source else "inline"}))
        def call():
            try:
                return router.select_tasks(request.prompt, self.config, request.template, routing_args, run_id)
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
                if not self.prefetch_job.cancelled():
                    self.record_prefetch_discard(self.prefetch_job.result(), self.prefetch_request)
                self.prefetch_job = self.prefetch_request = None
        if self.executing and head is not None and self.prefetch_job is None:
            self.prefetch_request = head
            self.prefetch_valid = True
            self.prefetch_policy = self.policy_stamp()
            self.prefetch_job = asyncio.create_task(self.prefetch(head))
            revision = self.routing_revision
            self.prefetch_job.add_done_callback(
                lambda _: self.refresh_prefetch() if revision == self.routing_revision else None)

    async def prefetch(self, request):
        run_id = uuid.uuid4().hex
        started = time.monotonic()
        print('[Prefetch] 첫 번째 대기 요청 분석 시작')
        try:
            tasks = await self.classify(request, run_id)
        except Exception as exc:
            print(f'[Prefetch] 분석 실패: {type(exc).__name__}')
            return None
        print(f'[Prefetch] 분석 완료: {time.monotonic()-started:.2f}s')
        return run_id, tasks

    def record_prefetch_discard(self, result, request):
        if result is not None and not self.args.dry_run:
            router.record_routing(result[0], 'prefetch', None, None, [], 'discarded',
                                  request.template if request else None)

    async def take_plan(self, request):
        job = self.prefetch_job
        valid = job is not None and self.prefetch_valid and self.prefetch_request is request
        prefetched_request = self.prefetch_request
        stamp = self.prefetch_policy
        revision = self.routing_revision
        # Detach before awaiting: no callback may replace a claimed plan.
        self.prefetch_job = self.prefetch_request = None
        self.prefetch_valid = False
        if job is not None:
            result = await job
            if (valid and result is not None and not self.cancelled
                    and revision == self.routing_revision and stamp == self.policy_stamp()):
                print('[Planner] 사전 분석 결과 사용')
                if not self.args.dry_run:
                    router.record_routing(result[0], 'prefetch', None, None, result[1], 'used', request.template)
                return result
            self.record_prefetch_discard(result, prefetched_request)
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

    def pending_approvals(self):
        return {
            number: approval for number, approval in self.approvals.items()
            if self.server is not None and self.server.pending.get(approval.request_id) is approval
        }

    def show_approval(self, approval):
        self.approvals = self.pending_approvals()
        self.approval_number += 1
        self.approvals[self.approval_number] = approval
        print(f'[승인 대기] #{self.approval_number} · /approval에서 내용 확인', flush=True)

    def decide_approval(self, number, accept):
        approval = self.pending_approvals().get(number)
        if approval is None or self.cancelled or self.server.stdin.is_closing():
            raise ValueError('해당 번호의 승인 요청이 없습니다. /approval')
        self.server.send(approval.response(accept))
        self.server.pending.pop(approval.request_id)
        del self.approvals[number]
        print(f'[승인] #{number} {"승인" if accept else "거절"} 응답 전송', flush=True)

    def interrupt(self):
        self.retry_pending = self.fork_pending = False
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
        new_session = self.new
        raw_usage = None
        turn = command if isinstance(command, Turn) else None
        if turn:
            command = ['codex', 'app-server']
        prompt, marker = router.correlate_prompt(command, prompt)
        completed = failed = False
        self.no_session = False
        self.conflicted_session = None
        writer_conflict = False
        absence = False
        diagnostic = None
        activity = False
        expected = None if turn and turn.fork else self.session
        process = await asyncio.create_subprocess_exec(
            *command, cwd=router.PROJECT_ROOT, stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            start_new_session=True, limit=8 * 1024 * 1024)
        self.process = process
        assert process.stdin is not None and process.stdout is not None and process.stderr is not None
        stdin, stdout, stderr_stream = process.stdin, process.stdout, process.stderr

        async def stderr():
            nonlocal absence, diagnostic, writer_conflict
            while line := await stderr_stream.readline():
                message = line.decode('utf-8', 'replace').rstrip()
                absence |= no_recent_session(message)
                writer_conflict |= bool(re.search(r'thread-store conflict: thread .* already has an active writer', message))
                diagnostic = diagnostic or diagnostic_status(message)
                print('[Codex] ' + safe_display(message), flush=True)

        async def watchdog():
            while process.returncode is None:
                if self.cancelled:
                    await self.terminate(process)
                    return
                await asyncio.sleep(0.1)

        err_task = asyncio.create_task(stderr())
        watch_task = asyncio.create_task(watchdog())
        async def exec_events():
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
                if isinstance(event, dict):
                    yield event

        try:
            if turn:
                self.server = AppServer(stdin, stdout)
                events = self.server.events(turn, prompt, self.show_approval)
            else:
                events = exec_events()
            async for event in events:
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
                    message = error_message(event)
                    writer_conflict |= bool(re.search(r'thread-store conflict: thread .* already has an active writer', message))
                    absence |= no_recent_session(message)
                    diagnostic = diagnostic or diagnostic_status(message)
                    print('[Codex] 실행 오류: ' + safe_display(message), flush=True)
                elif typ == 'turn.completed':
                    activity = True
                    completed = True
                    raw_usage = event.get('usage')
                    usage = router.completed_turn_usage(raw_usage, new_session=new_session)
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
                                status = diagnostic_status(str(output or '')) or Status.CODE_ERROR
                                print(f'[{status.value}] 명령 실패 (exit={exit_code}) · 원인 및 복구 여부 확인 필요')
                            print(f'[Command] 종료 · exit={exit_code if exit_code is not None else "미제공"} · {item.get("status", "unknown")}', flush=True)
                    elif kind == 'file_change' and typ == 'item.completed':
                        for change in item.get('changes', []):
                            if isinstance(change, dict):
                                print('[File] ' + safe_display(f'{change.get("kind", "change")} {change.get("path", "")}'), flush=True)
            if turn:
                self.server.pending.clear()
                stdin.close()
                try:
                    await asyncio.wait_for(process.wait(), 3)
                except asyncio.TimeoutError:
                    await self.terminate(process)
            code = await process.wait()
            if turn and failed and code == 0:
                code = 1
            await err_task
            if (self.server and self.server.resume_session and writer_conflict
                    and not thread and not activity and not self.cancelled):
                self.conflicted_session = self.server.resume_session
                print(f'[Session] 쓰기 충돌 · {self.conflicted_session}')
                print('[Session] 기존 세션을 닫은 뒤 /retry로 재개하거나, /fork로 저장된 대화에서 새 세션을 시작하세요.')
            self.no_session = bool(code != 0 and absence and not writer_conflict and diagnostic is None
                                   and not thread and not activity and not self.cancelled)
            self.last_status = classify_status(code=code, completed=completed, failed=failed,
                                               cancelled=self.cancelled, thread=thread, final=final,
                                               diagnostic=diagnostic)
            if not thread or code != 0 or failed or self.cancelled:
                usage = {}
            elif marker and completed:
                usage = await asyncio.to_thread(router.attributed_usage, thread, marker, raw_usage)
            return self.last_status in SUCCESS_STATUSES, thread, usage, code
        finally:
            if process.returncode is None:
                await self.terminate(process)
            for task in (watch_task, err_task):
                if not task.done():
                    task.cancel()
            await asyncio.gather(watch_task, err_task, return_exceptions=True)
            self.process = self.server = None
            self.approvals.clear()

    async def run_request(self, request):
        self.status = 'Planner 분류 중'
        self.last_status = None
        retry = self.failed_plan if self.retry_pending else None
        fork = self.fork_pending and retry is not None
        self.retry_pending = self.fork_pending = False
        if retry is not None:
            self.failed_plan = None
            self.session, self.new = retry.session, False
            run_id, tasks = uuid.uuid4().hex, retry.tasks
            if not self.args.dry_run:
                router.record_routing(run_id, 'retry', None, None, tasks[retry.index:], 'retry', request.template)
        else:
            try:
                run_id, tasks = await self.take_plan(request)
            except PlannerFailure:
                self.failed_plan = None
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
        had_warnings = retry.had_warnings if retry else False
        start = retry.index if retry else 0
        for index in range(start, len(tasks)):
            task = tasks[index]
            i = index + 1
            if self.cancelled:
                self.failed_plan = RetryPlan(request, tasks, index, self.session, had_warnings)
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
                'CX_TASK_STATUS: SUCCESS (검증된 완료), CX_TASK_STATUS: SUCCESS_WITH_WARNINGS '
                '(구현 및 필수 검증 완료, 선택적 검증만 미실시), '
                'CX_TASK_STATUS: CODE_ERROR (미해결 코드/테스트 오류), '
                'CX_TASK_STATUS: BLOCKED (정보/권한 부족), CX_TASK_STATUS: PARTIAL (일부 완료), '
                'CX_TASK_STATUS: UNVERIFIED (근거 부족). 중간 오류를 해결했다면 SUCCESS 가능.\n\n'
                f'[원 요청]\n{request.prompt}\n\n[현재 작업]\n{task.prompt}')
            command = Turn(str(router.PROJECT_ROOT), self.session, self.new,
                           profile.get('model'), profile.get('effort'), fork=fork and index == start)
            self.current_model = self.last_model = self.describe_model(task)
            if retry is not None and index == start:
                instruction += ('\n\n[재시도] 기존 세션에서 이 단계의 진행 내역과 현재 상태를 확인한 뒤 '
                                '미완료 부분만 이어서 처리하세요. 이미 완료된 변경이나 작업은 반복하지 마세요.')
            self.conflicted_session = None
            started = time.monotonic()
            try:
                ok, thread, usage, code = await self.execute(command, instruction)
                if (retry is None and not ok and not self.session and not self.new and not self.args.session
                        and not self.cancelled and getattr(self, 'no_session', False)):
                    print('[Session] 기존 세션 없음 → 새 세션 생성', flush=True)
                    self.new = True
                    ok, thread, usage, code = await self.execute(
                        Turn(command.cwd, None, True, command.model, command.effort), instruction)
            except Exception:
                self.failed_plan = RetryPlan(request, tasks, index, self.session, had_warnings)
                raise
            if self.cancelled:
                self.last_status = Status.CANCELLED
            elif self.last_status is None:
                self.last_status = Status.SUCCESS if ok else Status.UNVERIFIED
            if self.last_status == Status.SUCCESS_WITH_WARNINGS:
                had_warnings = True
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
                self.failed_plan = RetryPlan(
                    request, tasks, index, self.conflicted_session or self.session,
                    had_warnings, writer_conflict=bool(self.conflicted_session),
                )
                return False
        if had_warnings:
            self.last_status = Status.SUCCESS_WITH_WARNINGS
        return True

    async def worker(self):
        while not self.closing:
            await self.wake.wait()
            self.wake.clear()
            if self.closing:
                break
            while not self.paused and not self.closing:
                request = (self.failed_plan.request if self.retry_pending and self.failed_plan
                           else self.queue.pop())
                if request is None:
                    break
                self.active, self.cancelled = True, False
                self.current_request = request
                try:
                    ok = await self.run_request(request)
                except Exception as exc:
                    self.last_status = Status.CANCELLED if self.cancelled else Status.CODEX_ERROR
                    print(f'[{self.last_status.value}] 실행 실패: {type(exc).__name__}')
                    ok = False
                finally:
                    self.active = False
                    self.current_request = None
                    self.current_model = None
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
        text, path = router.load_prompt(router.TEMPLATE_DIR / f'{args.template}.md')
        return Request(text, args.template, path.name)
    if args.file:
        text, path = router.load_prompt(args.file)
        template = path.stem if path.parent == router.TEMPLATE_DIR.resolve() and path.suffix == '.md' else None
        return Request(text, template, path.name)
    if args.prompt:
        return Request(' '.join(args.prompt))
    return None  # Bare queue mode waits for explicit input; /load reads current.md.


def file_request(name, template=False):
    if template:
        if not re.fullmatch(r'[a-zA-Z0-9_-]+', name):
            raise ValueError('올바르지 않은 템플릿 이름입니다.')
        path = router.TEMPLATE_DIR / f'{name}.md'
    else:
        path = router.PROJECT_ROOT / name
    path = path.resolve()
    if not path.is_relative_to(router.PROJECT_ROOT.resolve()) or path.suffix.lower() != '.md':
        raise ValueError('프로젝트 내부의 Markdown 파일만 사용할 수 있습니다.')
    try:
        text = path.read_text(encoding='utf-8').strip()
    except (OSError, UnicodeError) as exc:
        raise ValueError('파일을 읽을 수 없습니다.') from exc
    if not text:
        raise ValueError('파일이 비어 있습니다.')
    template_name = path.stem if path.parent == router.TEMPLATE_DIR.resolve() else None
    return Request(text, template_name, path.name)


def input_height(text, columns, rows):
    width = max(1, columns - 4)
    lines = sum(max(1, (max(0, wcswidth(line)) + width - 1) // width)
                for line in text.split('\n'))
    return min(5, max(1, rows - 3), lines)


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
    selection = buffer.selection_state
    position = len(combined) - dropped if follow and selection is None else max(0, buffer.cursor_position - dropped)
    buffer.set_document(Document(combined[dropped:], position), bypass_readonly=True)
    if selection is not None:
        selection.original_cursor_position = max(0, selection.original_cursor_position - dropped)
        buffer.selection_state = selection


def copy_selection(buffer):
    if sys.platform != 'darwin' or buffer.selection_state is None:
        return
    _, selected = buffer.document.cut_selection()
    if selected.text:
        try:
            subprocess.run(['pbcopy'], input=selected.text, text=True, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            pass


def selection_mouse(area, app, event, fallback):
    if event.event_type == MouseEventType.MOUSE_DOWN and event.button == MouseButton.LEFT:
        app.layout.focus(area)
    result = fallback(event)
    if event.event_type == MouseEventType.MOUSE_UP and event.button == MouseButton.LEFT:
        copy_selection(area.buffer)
    return result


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
        self.buffer.selection_state = None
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


class InputResize:
    def __init__(self):
        self.manual_height: int | None = None
        self.drag_origin: tuple[int, int] | None = None

    def height(self, automatic: int, rows: int, header: bool, panel: bool) -> int:
        reserved_panel = 2 if panel and rows >= 7 else 0
        maximum = max(1, rows - 3 - int(header) - reserved_panel)
        return min(maximum, self.manual_height if self.manual_height is not None else automatic)

    def set_height(self, value: int):
        if value < 1:
            raise ValueError('높이는 1 이상의 정수여야 합니다.')
        self.manual_height = value

    def reset(self):
        self.manual_height = None
        self.drag_origin = None

    def mouse(self, event: MouseEvent, separator_row: int, height: int) -> bool:
        if (event.event_type == MouseEventType.MOUSE_DOWN and event.button == MouseButton.LEFT
                and event.position.y == separator_row):
            self.drag_origin = (event.position.y, height)
            return True
        if self.drag_origin is not None and event.event_type in (MouseEventType.MOUSE_MOVE, MouseEventType.MOUSE_UP):
            origin, initial = self.drag_origin
            self.manual_height = max(1, initial + origin - event.position.y)
            if event.event_type == MouseEventType.MOUSE_UP:
                self.drag_origin = None
            return True
        return False


async def main(config, args):
    controller = Controller(config, args)
    kb = KeyBindings()
    log = TextArea(lexer=StatusLexer(), read_only=True, scrollbar=True, wrap_lines=True, focusable=True)
    entry = TextArea(height=1, prompt='cx> ', multiline=True, wrap_lines=True)
    result = TextArea(read_only=True, scrollbar=True, wrap_lines=True, focusable=True,
                      height=Dimension(min=1, max=8))
    result_title = ''
    resize = InputResize()
    nav = LogNavigation(log.buffer)
    original_mouse = log.control.mouse_handler
    log.control.mouse_handler = lambda mouse_event: nav.mouse(
        mouse_event, lambda event: selection_mouse(log, app, event, original_mouse))

    def preview(request):
        return (request.source or ' '.join(request.prompt.split())[:160]) if request else '없음'

    def queue_panel():
        pending = list(controller.queue.pending)
        lines = (['실행 중: ' + preview(controller.current_request)] if controller.current_request else [])
        lines += [f'대기 {i}. {preview(req)}' for i, req in enumerate(pending[:3], 1)]
        if len(pending) > 3:
            lines.append(f'외 {len(pending)-3}개 · /queue 전체 보기')
        if controller.queue.editing:
            lines.append('대기 요청 수정 중')
        return '\n'.join(lines)

    def status():
        last = f' | 마지막: {controller.last_status.value}' if controller.last_status else ''
        scroll = '' if nav.follow else f' | 이전 로그 · 새 로그 {nav.unread}줄'
        approval = ' | 승인 대기 · /approval' if controller.pending_approvals() else ''
        return f'{controller.status}{last}{approval} | 대기 {len(controller.queue)}{scroll} | PgUp/PgDn · F4 최신 로그 · /help'

    def entry_height():
        size = app.output.get_size()
        header = int(size.rows >= 6)
        automatic = input_height(entry.buffer.text, size.columns, size.rows + 1 - header)
        return resize.height(automatic, size.rows, bool(header), bool(result_title))

    def panel_budget():
        rows = app.output.get_size().rows
        return max(0, rows - 3 - int(rows >= 6) - entry_height())

    queue_window = Window(FormattedTextControl(queue_panel), height=lambda: min(len(queue_panel().splitlines()), panel_budget()), wrap_lines=False)
    result_header = Window(FormattedTextControl(lambda: result_title + ' · ESC 닫기'), height=1)
    result_top_margin = Window(FormattedTextControl(''), height=1)
    separator = Window(FormattedTextControl(lambda: separator_text(app.output.get_size().columns)),
                       height=1, style='class:separator')
    app = Application(layout=Layout(HSplit([
        ConditionalContainer(Window(FormattedTextControl('CX Interactive — 실행 로그'), height=1),
                             filter=Condition(lambda: app.output.get_size().rows >= 6)),
        log,
        separator,
        ConditionalContainer(queue_window, filter=Condition(lambda: not result_title and bool(queue_panel()))),
        ConditionalContainer(HSplit([result_top_margin, result_header, result]), filter=Condition(lambda: bool(result_title) and panel_budget() >= 3)),
        entry,
        Window(FormattedTextControl(lambda: [(line_style(f'[{controller.last_status.value}]') if controller.last_status else '', status())]), height=1),
    ]), focused_element=entry), key_bindings=kb, full_screen=True, mouse_support=True, refresh_interval=0.2)
    entry.window.height = lambda: Dimension.exact(entry_height())
    log.window.height = Dimension(min=1)
    result.window.height = lambda: Dimension(min=1, max=max(1, min(8, panel_budget() - 2)))
    result_mouse = result.control.mouse_handler
    def scroll_result(mouse_event):
        if mouse_event.event_type in (MouseEventType.SCROLL_UP, MouseEventType.SCROLL_DOWN):
            document = result.buffer.document
            offset = -3 if mouse_event.event_type == MouseEventType.SCROLL_UP else 3
            result.buffer.cursor_position = document.translate_row_col_to_index(max(0, document.cursor_position_row + offset), 0)
            return None
        return selection_mouse(result, app, mouse_event, result_mouse)
    result.control.mouse_handler = scroll_result
    entry_mouse = entry.control.mouse_handler
    entry.control.mouse_handler = lambda mouse_event: selection_mouse(entry, app, mouse_event, entry_mouse)

    def capture_drag(application):
        screen = application.renderer.last_rendered_screen
        if screen is None:
            return
        position = screen.visible_windows_to_write_positions.get(separator)
        if position is None:
            return
        handlers = application.renderer.mouse_handlers.mouse_handlers
        for row in handlers.values():
            for column, original in list(row.items()):
                def handle(event: MouseEvent, fallback=original, separator_row=position.ypos) -> NotImplementedType | None:
                    if resize.mouse(event, separator_row, entry_height()):
                        application.invalidate()
                        return None
                    return fallback(event)
                row[column] = handle
    app.after_render += capture_drag

    def receive(text):
        nav.append(text)
        app.invalidate()

    def submit(event):
        nonlocal result_title
        b = entry.buffer
        text = b.text.strip()
        if not text:
            return
        try:
            approval_command = re.fullmatch(r'/(approve|deny) ([0-9]+)', text)
            if text == '/approval':
                result_title = '승인 요청'
                details = '\n\n'.join(
                    f'#{number} · /approve {number} · /deny {number}\n{safe_display(approval.describe(), limit=sys.maxsize)}'
                    for number, approval in controller.pending_approvals().items()
                ) or '대기 중인 승인 요청이 없습니다.'
                result.buffer.set_document(Document(details), bypass_readonly=True)
            elif approval_command:
                action, number = approval_command.groups()
                controller.decide_approval(int(number), action == 'approve')
                if result_title == '승인 요청':
                    result_title = ''
            elif controller.queue.editing is not None:
                controller.enqueue(text)
            else:
                if text not in ('/help', '/h', '/queue', '/model'):
                    print('cx> ' + safe_display(text, 16000))
                if text == '/exit':
                    if controller.active or controller.retry_pending or len(controller.queue):
                        print('[Queue] 실행 중 또는 대기 요청이 남아 있습니다.')
                    else:
                        app.exit()
                elif text in ('/help', '/h'):
                    result_title = '도움말'
                    result.buffer.set_document(Document('/help /h 도움말\n/queue 대기열\n/model 모델 및 사전 분석 정보\n/model auto|economy|balanced|standard|advanced 모델 설정\n/approval 승인 요청 상세\n/approve N 1회 승인 · /deny N 거절\n/retry 실패 요청의 미완료 단계 재시도\n/fork 쓰기 충돌 시 저장된 대화에서 새 세션으로 재시도\n/load, /current 현재 파일\n/load <경로> Markdown 파일\n/commit /report /advanced_report 템플릿\n/template <이름> 템플릿\n/resize <줄 수> 입력창 높이 · /resize reset 자동\n/remove N 삭제 · /clear 전체 삭제\n/stop 중단 · /continue 재개 · /exit 종료\nEnter/Tab 등록 · Alt+Enter 줄바꿈\nShift+← 수정 · Ctrl+C 취소\nF2 포커스 · F4 최신 로그 · PgUp/PgDn 로그 탐색'), bypass_readonly=True)
                elif text == '/model':
                    result_title = '모델 정보'
                    result.buffer.set_document(Document(safe_display(controller.model_report())), bypass_readonly=True)
                elif text.startswith('/model '):
                    mode = text.split(maxsplit=1)[1]
                    controller.set_model(mode)
                    print(f'[Model] 이후 요청 설정: {mode}')
                elif text in ('/retry', '/fork'):
                    fork = text == '/fork'
                    controller.schedule_retry(fork=fork)
                    print('[Queue] 저장된 대화에서 새 세션으로 재시도' if fork else '[Queue] 미완료 요청 우선 재시도')
                elif text.startswith('/resize '):
                    value = text[len('/resize '):].strip()
                    if value == 'reset':
                        resize.reset()
                        print('[화면] 입력창 자동 높이')
                    else:
                        resize.set_height(int(value))
                        print(f'[화면] 입력창 높이 {entry_height()}줄')
                elif text == '/queue':
                    result_title = '대기열'
                    pending = list(controller.queue.pending)
                    content = '\n'.join(f'{i}. {preview(req)}' for i, req in enumerate(pending, 1)) or '대기 요청이 없습니다.'
                    result.buffer.set_document(Document(content), bypass_readonly=True)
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
                    elif not len(controller.queue):
                        print('[Queue] 대기 요청이 없습니다.')
                    else:
                        controller.paused = controller.cancelled = False
                        controller.status = '대기 중'
                        controller.wake.set()
                elif text in ('/load', '/current', '/commit', '/report', '/advanced_report') or text.startswith(('/load ', '/template ')):
                    if text in ('/commit', '/report', '/advanced_report'):
                        request = file_request(text[1:], template=True)
                    elif text.startswith('/template '):
                        request = file_request(text[len('/template '):].strip(), template=True)
                    else:
                        name = text[len('/load '):].strip() if text.startswith('/load ') else 'prompts/current.md'
                        request = file_request(name)
                    controller.queue.add(request)
                    controller.refresh_prefetch()
                    controller.wake.set()
                    print('[Queue] 파일 등록 완료: ' + (request.source or ''))
                elif text.startswith('/'):
                    print('[Queue] 알 수 없는 명령. /help')
                else:
                    controller.enqueue(text)

            b.reset()
        except (ValueError, IndexError) as exc:
            print(f'[Queue] {exc}')
        app.invalidate()

    input_focus = Condition(lambda: app.layout.has_focus(entry))

    @kb.add('escape', filter=Condition(lambda: bool(result_title)))
    def close_result(event):
        nonlocal result_title
        result_title = ''
        app.layout.focus(entry)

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

    @kb.add('f4', eager=True)
    def latest(event):
        nonlocal result_title
        result_title = ''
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
        if not controller.active and not controller.retry_pending and not len(controller.queue) and not entry.buffer.text:
            app.exit()

    initial = initial_request(args)
    if initial:
        controller.queue.add(initial)
        controller.wake.set()
    stream = LogStream(asyncio.get_running_loop(), receive)
    with redirect_stdout(stream), redirect_stderr(stream):
        worker = asyncio.create_task(controller.worker())
        print('대기열 모드: /load로 current.md 등록. F2로 로그 탐색, F4로 최신 로그 복귀.')
        try:
            await app.run_async()
        finally:
            controller.closing = True
            controller.interrupt()
            await worker
            if controller.prefetch_job is not None:
                await controller.prefetch_job
                controller.refresh_prefetch()
    return 0


def run(config, args):
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        print('--interactive에는 실제 터미널이 필요합니다.', file=sys.stderr)
        return 2
    return asyncio.run(main(config, args))

import asyncio
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch, AsyncMock

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from task_queue import Request, TaskQueue
import interactive_cli as ui
import codex_router as router


def args(**kwargs):
    return SimpleNamespace(**(dict(session=None, new=True, no_planner=False, profile=None,
                                  single=False, dry_run=False, template=None, file=None, prompt=[]) | kwargs))


class QueueTests(unittest.TestCase):
    def test_explicit_task_routing_uses_planner_and_preserves_scope(self):
        config = router.load_config()
        header = (
            '## 1. Task Routing\n'
            '- Task 1 (standard): 실험 설계\n'
            '- Task 2 (balanced): 코드 구현 및 테스트\n'
            '- Task 3 (economy): 실험 실행\n'
            '- Task 4 (economy): 결과 집계\n'
            '서로 다른 Profile의 작업을 병합하지 않는다.\n'
            '이전 Task가 실패하면 후속 Task를 중단한다.\n'
        )
        constraints = '\n## 2. 실험 설정\nSplit Seed: 42, 43, 44\n학습하지 않는다.\n'
        plan = [{'profile': profile, 'prompt': 'Qwen 작업 범위'} for profile in
                ('standard', 'balanced', 'economy', 'economy')]
        with patch.object(router.task_planner, 'plan', return_value=plan) as planner:
            for rule, expected in [
                ('Task 3과 Task 4는 병합할 수 있다.\n', ['standard', 'balanced', 'economy']),
                ('Task 3과 Task 4는 병합할 수 없다.\n', ['standard', 'balanced', 'economy', 'economy']),
                ('', ['standard', 'balanced', 'economy', 'economy']),
            ]:
                prompt = header + rule + constraints
                tasks = router.select_tasks(prompt, config, None, args(dry_run=True), 'test')
                planner.assert_called_with(prompt, config, router.PROJECT_ROOT, 'test', True, explicit_count=4)
                self.assertEqual([task.profile for task in tasks], expected)
                self.assertTrue(all(router.model_overrides(task, config)[-1] ==
                                    'model_reasoning_effort="low"' for task in tasks))
                self.assertNotIn('코드 구현', tasks[0].prompt)
                self.assertEqual('Task 4:' in tasks[2].prompt, len(expected) == 3)
                with patch.object(router, 'run_exec', side_effect=[
                    (True, 'same-thread', {}, 0) for _ in expected
                ]) as run, patch.object(router, 'record_usage'):
                    self.assertEqual(router.run_sequence(tasks, config, args(), prompt, 'test'), 0)
                self.assertEqual(run.call_count, len(expected))
                for call, task in zip(run.call_args_list, tasks):
                    self.assertIn(prompt, call.args[1])
                    self.assertTrue(call.args[1].endswith(task.prompt))
                self.assertTrue(all(call.args[2] == 'same-thread' for call in run.call_args_list[1:]))

            config['task_routing']['merge_same_profile'] = False
            permitted = header + 'Task 3과 Task 4는 병합할 수 있다.\n' + constraints
            self.assertEqual(len(router.select_tasks(permitted, config, None, args(dry_run=True), 'test')), 4)
            for invalid in [
                header.replace('Task 2', 'Task 1'),
                header.replace('(balanced)', '(unknown)'),
                header.replace('(balanced):', 'balanced:'),
                header + 'Task 2와 Task 3은 병합할 수 있다.\n',
                header + 'Task 1과 Task 2는 병합할 수 있다.\n',
                header + '병합 여부는 상황에 따라 결정한다.\n',
                '## Task Routing\n',
            ]:
                with self.assertRaisesRegex(SystemExit, '명시적 Task Routing 오류'):
                    router.select_tasks(invalid, config, None, args(dry_run=True), 'test')
            forced, = router.select_tasks(header, config, None, args(dry_run=True, profile='economy'), 'test')
            self.assertEqual(forced.profile, 'economy')
            templated, = router.select_tasks(header, config, 'advanced_report', args(dry_run=True), 'test')
            self.assertEqual(templated.profile, 'advanced')
            self.assertEqual(planner.call_count, 4)
            for invalid_plan in (plan[:3], [plan[1], plan[0], *plan[2:]]):
                planner.return_value = invalid_plan
                with self.assertRaisesRegex(SystemExit, 'Qwen 작업 수 또는 Profile 순서'):
                    router.select_tasks(permitted, config, None, args(dry_run=True), 'test')
            planner.side_effect = router.task_planner.PlannerError('로컬 Ollama 연결 실패')
            with self.assertRaisesRegex(SystemExit, 'Planner 실패: 실행 중단'):
                router.select_tasks(permitted, config, None, args(dry_run=True), 'test')

        with patch.object(router.task_planner, 'plan', return_value=[
            {'profile': 'economy', 'prompt': '단순 집계'},
        ]) as planner:
            ordinary = '저장된 결과를 집계해줘.'
            task, = router.select_tasks(ordinary, config, None, args(dry_run=True), 'test')
            self.assertEqual((task.profile, task.prompt), ('economy', ordinary))
            planner.assert_called_once()

        with patch.object(router.task_planner, 'plan', return_value=[
            {'profile': 'standard', 'prompt': '실험을 설계해줘.'},
            {'profile': 'economy', 'prompt': '결과를 집계해줘.'},
        ]) as planner:
            for restricted in (
                '실험을 설계하고 결과를 집계해줘. 학습은 진행하지 않는다.',
                '실험을 설계해줘. 성공하면 결과를 집계해줘.',
            ):
                task, = router.select_tasks(restricted, config, None, args(dry_run=True), 'test')
                self.assertEqual((task.profile, task.prompt), ('standard', restricted))
            self.assertEqual(planner.call_count, 2)

    def test_contextual_advanced_report_bypasses_qwen_and_preserves_argv(self):
        config = router.load_config()
        prompt = ('# Advanced Research Report\n\n'
                  '현재까지 진행한 전체 연구 및 실험 결과를 바탕으로 고급 연구 보고서를 PDF로 작성해줘.')
        profile = config['profiles']['advanced']
        with patch.object(router.task_planner, 'plan', return_value=[
            {'profile': 'standard', 'prompt': '보고서를 작성해줘.'},
        ]) as planner:
            task, = router.select_tasks(prompt, config, None, args(dry_run=True), 'test')
            planner.assert_not_called()
            self.assertEqual(task.profile, 'advanced')
            self.assertIn('[고급 보고서 작성 지침]', task.prompt)
            for session, new in [(None, True), (None, False), ('existing', False)]:
                manual, = router.select_tasks(prompt, config, None, args(
                    dry_run=True, profile='advanced', session=session, new=new), 'test')
                for selected in (task, manual):
                    interactive = args(session=session, new=new)
                    for command in (router.exec_command(selected, config, session, new=new),
                                    router.interactive_command(selected, config, interactive)):
                        self.assertEqual(command[command.index('-m') + 1], profile['model'])
                        self.assertIn(f'model_reasoning_effort={json.dumps(profile["effort"])}', command)
                        if session:
                            self.assertIn(session, command)
            for ordinary in ('연구 보고서를 PDF로 작성해줘.',
                             '> 고급 연구 보고서를 PDF로 작성해줘.\n일반 보고서로 작성해줘.',
                             '필요하면 이를 바탕으로 고급 연구 보고서를 PDF로 작성해줘.'):
                result, = router.select_tasks(ordinary, config, None, args(dry_run=True), 'test')
                self.assertEqual(result.profile, 'standard')
            self.assertEqual(planner.call_count, 3)
            del config['profiles']['advanced']
            with self.assertRaisesRegex(SystemExit, 'advanced 프로필'):
                router.select_tasks(prompt, config, None, args(dry_run=True), 'test')
            self.assertEqual(planner.call_count, 3)

    def test_advanced_routing_and_template(self):
        config = router.load_config()
        def route(prompt, **kwargs):
            return router.select_tasks(prompt, config, None, args(dry_run=True, **kwargs), 'test')

        with patch.object(router.task_planner, 'plan', side_effect=router.task_planner.PlannerError('test')) as planner:
            self.assertEqual(route('연구 보고서를 작성해줘')[0].profile, 'standard')
            request = '고급 연구 보고서를 작성하고 커밋 남겨줘'
            tasks = route(request)
            self.assertEqual([task.profile for task in tasks], ['advanced', 'balanced'])
            self.assertIn('Statistical Reliability and Validation', tasks[0].prompt)
            self.assertNotIn('Statistical Reliability and Validation', tasks[1].prompt)
            self.assertEqual(route('고급 보고서 생성해줘')[0].profile, 'advanced')
            self.assertEqual(route(request, profile='economy')[0].profile, 'economy')
            self.assertEqual(route('고급 연구 보고서를 작성하지 말고 연구 결과를 분석해줘')[0].profile, 'standard')
            self.assertEqual(route('데이터 누수와 실험 결과 해석을 검토해줘. ' * 40)[0].profile, 'standard')
            self.assertEqual(planner.call_count, 3)

        with patch.object(router.task_planner, 'plan', return_value=[
            {'profile': 'advanced', 'prompt': '고급 보고서를 작성해줘'},
        ]):
            self.assertEqual(route('새로운 특징을 설계해줘')[0].profile, 'standard')

        for template, expected in [('advanced_report', 'advanced'), ('report', 'standard'), ('commit', 'balanced')]:
            request = ui.file_request(template, template=True)
            tasks = router.select_tasks(request.prompt, config, request.template, args(dry_run=True), 'test')
            self.assertEqual(tasks[0].profile, expected)
            self.assertEqual(tasks[0].prompt, request.prompt)

    def test_log_selection_survives_append_and_copies(self):
        from prompt_toolkit.buffer import Buffer
        from prompt_toolkit.document import Document
        buffer = Buffer(document=Document('first\nsecond\n', 1))
        buffer.start_selection()
        buffer.cursor_position = 9
        with patch.object(ui.sys, 'platform', 'darwin'), patch.object(ui.subprocess, 'run') as copy:
            ui.append_log(buffer, 'more\n')
            ui.copy_selection(buffer)
        self.assertEqual(copy.call_args.kwargs['input'], 'irst\nsec')
        self.assertEqual(buffer.cursor_position, 9)
        self.assertIsNotNone(buffer.selection_state)

    def test_input_resize_drag_and_bounds(self):
        from prompt_toolkit.data_structures import Point
        from prompt_toolkit.mouse_events import MouseButton, MouseEvent, MouseEventType
        resize = ui.InputResize()
        def mouse(kind, y, button=MouseButton.LEFT):
            return MouseEvent(Point(x=5, y=y), kind, button, frozenset())
        self.assertFalse(resize.mouse(mouse(MouseEventType.SCROLL_UP, 10), 10, 2))
        self.assertTrue(resize.mouse(mouse(MouseEventType.MOUSE_DOWN, 10), 10, 2))
        self.assertTrue(resize.mouse(mouse(MouseEventType.MOUSE_MOVE, 3), 10, 2))
        self.assertEqual(resize.height(1, 30, True, False), 9)
        self.assertTrue(resize.mouse(mouse(MouseEventType.MOUSE_UP, 3), 3, 9))
        self.assertEqual(resize.height(1, 8, True, False), 4)
        self.assertEqual(resize.height(1, 30, True, False), 9)
        self.assertIsNone(resize.drag_origin)
        resize.reset()
        self.assertEqual(resize.height(3, 30, True, False), 3)
        with self.assertRaises(ValueError):
            resize.set_height(0)

    def test_separator_uses_terminal_width(self):
        from prompt_toolkit.data_structures import Size
        from prompt_toolkit.output import DummyOutput

        class WideOutput(DummyOutput):
            def get_size(self):
                return Size(rows=24, columns=132)

        output = WideOutput()
        self.assertEqual(ui.separator_text(output.get_size().columns), '─' * 132)

    def test_file_requests_and_input_height(self):
        request = ui.file_request('commit', template=True)
        self.assertEqual((request.template, request.source), ('commit', 'commit.md'))
        self.assertTrue(request.prompt)
        with self.assertRaises(ValueError):
            ui.file_request('../outside.md')
        with self.assertRaises(ValueError):
            ui.file_request('missing.md')
        self.assertEqual(ui.input_height('', 80, 24), 1)
        self.assertEqual(ui.input_height('a\nb\nc', 80, 24), 3)
        self.assertEqual(ui.input_height('x' * 30, 14, 24), 3)
        self.assertEqual(ui.input_height('a\n' * 20, 80, 5), 2)

    def test_fifo_and_edit(self):
        q = TaskQueue(2)
        q.add(Request('first')); q.add(Request('last'))
        edited = q.begin_edit(); self.assertIsNotNone(edited); assert edited is not None
        self.assertEqual(edited.prompt, 'last')
        self.assertIsNone(q.pop())
        with self.assertRaises(ValueError): q.add(Request('overflow'))
        q.finish_edit('changed')
        self.assertEqual(q.pop(), Request('first'))
        self.assertEqual(q.pop(), Request('changed'))

    def test_cancel_edit(self):
        q = TaskQueue(); q.add(Request('original', 'commit'))
        q.begin_edit(); q.cancel_edit()
        self.assertEqual(q.pop(), Request('original', 'commit'))

    def test_remove(self):
        q = TaskQueue(); q.add(Request('one')); q.add(Request('two'))
        q.remove(1); self.assertEqual(q.pop(), Request('two'))
        self.assertIsNone(q.pop())

    def test_key_registration(self):
        from prompt_toolkit.keys import Keys
        self.assertEqual(Keys.ShiftLeft.value, 's-left')


class ExecutionTests(unittest.IsolatedAsyncioTestCase):
    async def test_f4_displays_latest_log_without_resuming_work(self):
        from prompt_toolkit.application import Application, create_app_session
        from prompt_toolkit.data_structures import Size
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput

        class TerminalOutput(DummyOutput):
            def get_size(self):
                return Size(rows=12, columns=80)

        apps = []
        calls = []
        started, release = asyncio.Event(), asyncio.Event()

        def make_app(*args, **kwargs):
            app = Application(*args, **kwargs)
            apps.append(app)
            return app

        async def fake_run(controller, request):
            calls.append(request.prompt)
            print(''.join(f'log line {i:03d}\n' for i in range(50)), flush=True)
            started.set()
            await release.wait()
            return True

        def screen_text(app):
            screen = app.renderer.last_rendered_screen
            return '\n'.join(''.join(screen.data_buffer[y][x].char for x in range(80)) for y in range(12))

        with create_pipe_input() as pipe, create_app_session(input=pipe, output=TerminalOutput()):
            with patch.object(ui, 'Application', side_effect=make_app), patch.object(ui.Controller, 'run_request', fake_run):
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                try:
                    pipe.send_text('start\r')
                    await asyncio.wait_for(started.wait(), 3)
                    await asyncio.sleep(.3)
                    pipe.send_text('\x1b[5~\x1b[5~')  # Page Up twice
                    await asyncio.sleep(.3)
                    self.assertNotIn('log line 049', screen_text(apps[0]))
                    pipe.send_text('/help\r')
                    await asyncio.sleep(.3)
                    pipe.send_text('\x1bOS')  # F4
                    await asyncio.sleep(.3)
                    self.assertIn('log line 049', screen_text(apps[0]))
                    self.assertNotIn('도움말 · ESC 닫기', screen_text(apps[0]))
                    self.assertTrue(apps[0].layout.current_buffer.text == '')
                    self.assertEqual(calls, ['start'])
                finally:
                    release.set()
                    apps[0].exit()
                    await asyncio.wait_for(task, 5)

    async def test_mouse_drag_in_entry_copies_selected_text(self):
        from prompt_toolkit.application import Application, create_app_session
        from prompt_toolkit.data_structures import Size
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput

        class TerminalOutput(DummyOutput):
            def get_size(self):
                return Size(rows=24, columns=80)

        apps = []
        def make_app(*args, **kwargs):
            app = Application(*args, **kwargs)
            apps.append(app)
            return app

        with create_pipe_input() as pipe, create_app_session(input=pipe, output=TerminalOutput()):
            with patch.object(ui, 'Application', side_effect=make_app), \
                 patch.object(ui.sys, 'platform', 'darwin'), \
                 patch.object(ui.subprocess, 'run') as copy:
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                try:
                    await asyncio.sleep(.2)
                    pipe.send_text('abcdef')
                    await asyncio.sleep(.2)
                    app = apps[0]
                    window = app.layout.current_window
                    position = app.renderer.last_rendered_screen.visible_windows_to_write_positions[window]
                    row = position.ypos + 1
                    pipe.send_text(f'\x1b[<0;5;{row}M\x1b[<32;9;{row}M\x1b[<0;9;{row}m')
                    await asyncio.sleep(.2)
                    self.assertEqual(copy.call_args.kwargs['input'], 'abcd')
                    self.assertEqual(window.content.buffer.text, 'abcdef')
                finally:
                    apps[0].exit()
                    await asyncio.wait_for(task, 5)

    async def test_resize_commands_preserve_manual_mode(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            with patch.object(ui.InputResize, 'set_height', autospec=True, wraps=ui.InputResize.set_height) as setter, patch.object(ui.InputResize, 'reset', autospec=True) as reset:
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                await asyncio.sleep(.1)
                pipe.send_text('/resize 8\r')
                await asyncio.sleep(.1)
                pipe.send_text('/resize reset\r')
                await asyncio.sleep(.1)
                pipe.send_text('/exit\r')
                await asyncio.wait_for(task, 5)
        self.assertEqual(setter.call_args.args[1], 8)
        self.assertEqual(reset.call_count, 1)

    async def test_model_switch_invalidates_prefetch_without_calling_planner(self):
        c = ui.Controller(router.load_config(), args(profile='economy'))
        c.executing = True
        classify = AsyncMock(return_value=[router.Task('next', 'economy', 'test')])
        c.classify = classify
        c.enqueue('next')
        job = c.prefetch_job
        assert job is not None
        await job
        self.assertIn('economy', c.model_report())
        c.set_model('standard')
        self.assertFalse(c.prefetch_valid)
        self.assertIn('standard 고정', c.model_report())
        self.assertEqual(classify.await_count, 1)
        c.set_model('advanced')
        self.assertIn('advanced 고정', c.model_report())
        c.set_model('auto')
        self.assertIsNone(c.routing_args.profile)

    async def test_retry_resumes_failed_step_before_pending_request(self):
        c = ui.Controller(router.load_config(), args(session='existing', new=False))
        c.prefetch_enabled = False
        c.queue.add(Request('original'))
        c.queue.add(Request('queued'))
        calls = []
        finished = asyncio.Event()

        async def execute(command, prompt):
            calls.append((command, prompt))
            if len(calls) == 4:
                finished.set()
            return len(calls) != 2, 'existing', {}, 0

        c.execute = execute
        plans = [
            [router.Task('completed step', 'standard', 'test'),
             router.Task('failed step', 'advanced', 'test')],
            [router.Task('queued step', 'economy', 'test')],
        ]
        with patch.object(router, 'select_tasks', side_effect=plans) as planner, patch.object(router, 'record_usage'):
            worker = asyncio.create_task(c.worker())
            try:
                c.wake.set()
                for _ in range(100):
                    if c.paused:
                        break
                    await asyncio.sleep(.01)
                self.assertTrue(c.paused)
                c.set_model('economy')
                c.schedule_retry()
                await asyncio.wait_for(finished.wait(), 3)
                self.assertEqual(planner.call_count, 2)
                self.assertEqual(calls[1][0], calls[2][0])
                self.assertEqual(calls[2][0].model,
                                 c.config['profiles']['advanced']['model'])
                effort = c.config['profiles']['advanced']['effort']
                self.assertEqual(calls[2][0].effort, effort)
                self.assertEqual(calls[2][0].session, 'existing')
                self.assertIn('[현재 작업]\nfailed step', calls[2][1])
                self.assertIn('[재시도]', calls[2][1])
                self.assertIn('[현재 작업]\nqueued step', calls[3][1])
                self.assertFalse(c.paused)
                self.assertIsNone(c.failed_plan)
            finally:
                c.closing = True
                c.wake.set()
                await worker

    async def test_warning_status_continues_queue(self):
        c = ui.Controller(router.load_config(), args())
        c.queue.add(Request('one')); c.queue.add(Request('two'))
        async def execute(command, prompt):
            c.last_status = ui.Status.SUCCESS_WITH_WARNINGS
            return True, 'session-a', {}, 0
        c.execute = execute
        with patch.object(router, 'select_tasks', return_value=[router.Task('task', 'balanced', 'test')]), patch.object(router, 'record_usage'):
            worker = asyncio.create_task(c.worker()); c.wake.set()
            for _ in range(100):
                if not len(c.queue) and not c.active:
                    break
                await asyncio.sleep(.01)
            self.assertFalse(c.paused)
            self.assertEqual(c.last_status, ui.Status.SUCCESS_WITH_WARNINGS)
            c.closing = True; c.wake.set(); await worker

    async def test_warning_marker_is_success(self):
        c = ui.Controller(router.load_config(), args())
        script = '''import json,sys
sys.stdin.read()
for e in [{'type':'thread.started','thread_id':'test-thread'},{'type':'item.completed','item':{'type':'agent_message','text':'manual check pending\\nCX_TASK_STATUS: SUCCESS_WITH_WARNINGS'}},{'type':'turn.completed'}]: print(json.dumps(e),flush=True)
'''
        ok, _, _, _ = await c.execute([sys.executable, '-c', script], 'test')
        self.assertTrue(ok)
        self.assertEqual(c.last_status, ui.Status.SUCCESS_WITH_WARNINGS)

    async def test_file_commands_during_running_task(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        started, release = asyncio.Event(), asyncio.Event()
        seen = []
        async def fake_run(controller, request):
            seen.append(request)
            if len(seen) == 1:
                started.set()
                await release.wait()
            return True
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            with patch.object(ui.Controller, 'run_request', fake_run):
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                await asyncio.sleep(.1)
                pipe.send_text('first\r')
                await asyncio.wait_for(started.wait(), 3)
                pipe.send_text('/advanced_report\r')
                await asyncio.sleep(.1)
                pipe.send_text('/queue\r')
                await asyncio.sleep(.1)
                release.set()
                for _ in range(100):
                    if len(seen) == 2: break
                    await asyncio.sleep(.02)
                pipe.send_text('/exit\r')
                await asyncio.wait_for(task, 5)
        self.assertEqual(len(seen), 2)
        self.assertEqual((seen[1].template, seen[1].source), ('advanced_report', 'advanced_report.md'))
        self.assertTrue(seen[1].prompt)

    async def test_alt_enter_with_help_open(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        seen = []
        async def fake_run(controller, request):
            seen.append(request.prompt)
            return True
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            with patch.object(ui.Controller, 'run_request', fake_run):
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                await asyncio.sleep(.1)
                pipe.send_text('/help\r')
                await asyncio.sleep(.1)
                pipe.send_text('first\x1b\rsecond\r')
                for _ in range(100):
                    if seen: break
                    await asyncio.sleep(.02)
                pipe.send_text('/exit\r')
                await asyncio.wait_for(task, 5)
        self.assertEqual(seen, ['first\nsecond'])

    async def test_help_escape_preserves_draft(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.data_structures import Size
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput

        class SmallOutput(DummyOutput):
            def get_size(self):
                return Size(rows=5, columns=40)

        seen = []
        async def fake_run(controller, request):
            seen.append(request.prompt)
            return True
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=SmallOutput()):
            with patch.object(ui.Controller, 'run_request', fake_run):
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                await asyncio.sleep(.1)
                pipe.send_text('/help\r')
                await asyncio.sleep(.1)
                pipe.send_text('draft\x1b')
                await asyncio.sleep(.7)
                pipe.send_text(' text\r')
                for _ in range(100):
                    if seen: break
                    await asyncio.sleep(.02)
                pipe.send_text('/exit\r')
                await asyncio.wait_for(task, 5)
        self.assertEqual(seen, ['draft text'])

    async def test_json_and_session(self):
        c = ui.Controller(router.load_config(), args())
        script = '''import json,sys
tokens = int(sys.stdin.read())
usage = {'input_tokens': tokens, 'cached_input_tokens': 2, 'output_tokens': 1}
events = [
    {'type': 'thread.started', 'thread_id': 'test-thread'},
    {'type': 'thread/tokenUsage/updated', 'usage': {'input_tokens': 1000000}},
    {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'done\\nCX_TASK_STATUS: SUCCESS'}},
    {'type': 'turn.completed', 'usage': usage},
    {'type': 'turn.completed', 'usage': usage},
]
for event in events: print(json.dumps(event), flush=True)
'''
        ok, thread, usage, code = await c.execute([sys.executable, '-c', script], '10')
        self.assertTrue(ok); self.assertEqual(c.session, 'test-thread'); self.assertFalse(c.new)
        self.assertEqual(usage['input_tokens'],10)
        c.set_model('standard')
        # The resumed total includes usage from outside CX since the previous run.
        ok, _, usage, _ = await c.execute([sys.executable, '-c', script], '47830283')
        self.assertTrue(ok)
        self.assertEqual(usage, {})
        c.session = 'wrong'
        ok, *_ = await c.execute([sys.executable, '-c', script], '10')
        self.assertFalse(ok)

    async def test_failure_pauses_queue(self):
        c = ui.Controller(router.load_config(), args())
        c.queue.add(Request('one')); c.queue.add(Request('two'))
        c.run_request = AsyncMock(return_value=False)
        task = asyncio.create_task(c.worker()); c.wake.set()
        await asyncio.sleep(.02)
        self.assertTrue(c.paused); self.assertEqual(len(c.queue),1)
        self.assertEqual(c.run_request.await_count,1)
        c.closing = True; c.wake.set(); await task

    async def test_model_switch_and_usage(self):
        c = ui.Controller(router.load_config(), args())
        calls = []
        async def execute(command, prompt):
            calls.append(command)
            c.session, c.new = 'session-a', False
            return True, 'session-a', {}, 0
        c.execute = execute
        with patch.object(router,'select_tasks',return_value=[router.Task('a','standard','test'),router.Task('b','balanced','test')]), patch.object(router,'record_usage') as log:
            self.assertTrue(await c.run_request(Request('a then b')))
            self.assertEqual(log.call_count,2)
        self.assertEqual(calls[0].model, 'gpt-6.2-sol')
        self.assertEqual(calls[1].model, 'gpt-6.1-terra')
        self.assertEqual(calls[1].session, 'session-a')

    async def test_tab_and_shift_left_input(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        started = asyncio.Event()
        release = asyncio.Event()
        seen = []
        async def fake_run(controller, request):
            seen.append(request.prompt)
            started.set()
            await release.wait()
            return True
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            with patch.object(ui.Controller, 'run_request', fake_run):
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                await asyncio.sleep(.1)
                pipe.send_text('first\t')
                await asyncio.wait_for(started.wait(), 3)
                pipe.send_text('second\t')
                await asyncio.sleep(.1)
                pipe.send_text('\x1b[1;2D')  # Shift+Left xterm sequence
                await asyncio.sleep(.1)
                pipe.send_text(' changed\t')
                await asyncio.sleep(.1)
                release.set()
                for _ in range(100):
                    if len(seen) == 2: break
                    await asyncio.sleep(.02)
                pipe.send_text('/exit\r')
                await asyncio.wait_for(task, 5)
        self.assertEqual(seen, ['first', 'second changed'])

    async def test_input_survives_background_output(self):
        from prompt_toolkit.application import create_app_session
        from prompt_toolkit.input import create_pipe_input
        from prompt_toolkit.output import DummyOutput
        started, flood, flooded, release = (asyncio.Event() for _ in range(4))
        seen = []
        async def fake_run(controller, request):
            seen.append(request.prompt)
            if len(seen) == 1:
                started.set()
                await flood.wait()
                await asyncio.to_thread(lambda: print('background log\n' * 100))
                flooded.set()
                await release.wait()
            return True
        with create_pipe_input() as pipe, create_app_session(input=pipe, output=DummyOutput()):
            with patch.object(ui.Controller, 'run_request', fake_run):
                task = asyncio.create_task(ui.main(router.load_config(), args()))
                await asyncio.sleep(.1)
                pipe.send_text('first\r')
                await asyncio.wait_for(started.wait(), 3)
                pipe.send_text('second')
                await asyncio.sleep(.1)
                flood.set()
                await asyncio.wait_for(flooded.wait(), 3)
                pipe.send_text(' request\r')
                await asyncio.sleep(.1)
                release.set()
                for _ in range(100):
                    if len(seen) == 2: break
                    await asyncio.sleep(.02)
                pipe.send_text('/exit\r')
                await asyncio.wait_for(task, 5)
        self.assertEqual(seen, ['first', 'second request'])

    async def test_log_follow_and_retention(self):
        from prompt_toolkit.buffer import Buffer
        b = Buffer(read_only=True)
        ui.append_log(b, 'abcdef', limit=6)
        self.assertEqual(b.cursor_position, 6)
        b.cursor_position = 3
        ui.append_log(b, 'gh', follow=False, limit=6)
        self.assertEqual((b.text, b.cursor_position), ('cdefgh', 1))
        ui.append_log(b, 'i', follow=True, limit=6)
        self.assertEqual((b.text, b.cursor_position), ('defghi', 6))

    async def test_cancel_child(self):
        c = ui.Controller(router.load_config(), args())
        t = asyncio.create_task(c.execute([sys.executable,'-c','import time; time.sleep(30)'], 'test'))
        for _ in range(100):
            if c.process is not None: break
            await asyncio.sleep(.01)
        await asyncio.sleep(.2)
        c.interrupt()
        ok, *_ = await asyncio.wait_for(t, 8)
        self.assertFalse(ok); self.assertIsNone(c.process)

class AutoSessionTests(unittest.IsolatedAsyncioTestCase):
    async def test_fallback(self):
        c = ui.Controller(router.load_config(), args(new=False))
        calls = []
        async def execute(command, prompt):
            calls.append(command)
            if len(calls) == 1:
                c.no_session = True
                return False, None, {}, 1
            c.session, c.new = 'new-id', False
            return True, 'new-id', {}, 0
        c.execute = execute
        with patch.object(router, 'select_tasks', return_value=[router.Task('a','balanced','test')]), patch.object(router,'record_usage'):
            self.assertTrue(await c.run_request(Request('a')))
        self.assertIsNone(calls[0].session)
        self.assertFalse(calls[0].new)
        self.assertTrue(calls[1].new)

    async def test_diagnostics(self):
        c = ui.Controller(router.load_config(), args(new=False))
        for message, expected in [('No previous sessions found.', True), ('Authentication failed', False)]:
            await c.execute([sys.executable, '-c', f'import sys; print({message!r}, file=sys.stderr); sys.exit(1)'], 'test')
            self.assertEqual(c.no_session, expected)

    async def test_approval_and_usage_errors_on_resume(self):
        for event, stderr, expected in (
            ({'type': 'turn.failed', 'error': {'message': 'approval policy is Never'}},
             'No previous sessions found.', ui.Status.APPROVAL_ERROR),
            ({'type': 'error', 'message': "You've hit your usage limit."}, '',
             ui.Status.USAGE_LIMIT),
            ({'type': 'error', 'message': "The 'gpt-6.3-astra' model is not supported."}, '',
             ui.Status.MODEL_ERROR),
        ):
            c = ui.Controller(router.load_config(), args(new=False))
            script = (
                f'import sys; sys.stdin.read(); print({json.dumps(event)!r}); '
                f'print({stderr!r}, file=sys.stderr); sys.exit(1)'
            )
            ok, _, _, code = await c.execute([sys.executable, '-c', script], 'test')
            self.assertFalse(ok)
            self.assertEqual(code, 1)
            self.assertEqual(c.last_status, expected)
            self.assertFalse(c.no_session)

class PrefetchTests(unittest.IsolatedAsyncioTestCase):
    async def test_head_only_and_reuse(self):
        c = ui.Controller(router.load_config(), args())
        c.executing = True
        plan = [router.Task('first', 'balanced', 'test')]
        c.classify = AsyncMock(return_value=plan)
        c.enqueue('first'); c.enqueue('second')
        assert c.prefetch_job is not None
        await c.prefetch_job
        self.assertEqual(c.classify.await_count, 1)
        c.executing = False
        _, tasks = await c.take_plan(c.queue.pop())
        self.assertEqual(tasks, plan)
        self.assertEqual(c.classify.await_count, 1)

    async def test_remove_inflight(self):
        c = ui.Controller(router.load_config(), args())
        c.executing = True
        release = asyncio.Event()
        seen = []
        async def classify(request, run_id):
            seen.append(request.prompt)
            if request.prompt == 'first': await release.wait()
            return [router.Task(request.prompt, 'balanced', 'test')]
        c.classify = classify
        c.enqueue('first'); c.enqueue('second'); c.enqueue('third')
        await asyncio.sleep(0)
        old = c.prefetch_job
        assert old is not None
        c.queue.remove(1); c.refresh_prefetch()
        self.assertFalse(c.prefetch_valid)
        self.assertEqual(seen, ['first'])
        release.set(); await old; await asyncio.sleep(0)
        assert c.prefetch_job is not None
        await c.prefetch_job
        self.assertEqual(seen, ['first', 'second'])
        c.executing = False
        _, tasks = await c.take_plan(c.queue.pop())
        self.assertEqual([task.prompt for task in tasks], ['second'])

    async def test_clear_and_pause(self):
        c = ui.Controller(router.load_config(), args())
        c.executing = True
        c.classify = AsyncMock(return_value=['plan'])
        c.enqueue('first'); assert c.prefetch_job is not None; await c.prefetch_job
        c.queue.clear(); c.refresh_prefetch()
        self.assertIsNone(c.prefetch_job)
        c.enqueue('second'); assert c.prefetch_job is not None; await c.prefetch_job
        c.interrupt()
        self.assertIsNone(c.prefetch_job)
        self.assertEqual(len(c.queue), 1)

    async def test_edit_invalidates(self):
        c = ui.Controller(router.load_config(), args())
        c.executing = True
        c.classify = AsyncMock(side_effect=lambda req, _: [router.Task(req.prompt, 'balanced', 'test')])
        c.enqueue('old'); assert c.prefetch_job is not None; await c.prefetch_job
        c.queue.begin_edit(); c.refresh_prefetch()
        c.enqueue('new'); assert c.prefetch_job is not None; await c.prefetch_job
        c.executing = False
        _, tasks = await c.take_plan(c.queue.pop())
        self.assertEqual([task.prompt for task in tasks], ['new'])

class LogNavigationTests(unittest.TestCase):
    def test_scroll_preserves_input_and_unread(self):
        from prompt_toolkit.buffer import Buffer
        from prompt_toolkit.mouse_events import MouseEventType
        log, entry = Buffer(), Buffer()
        entry.text = 'draft'
        entry.cursor_position = 2
        nav = ui.LogNavigation(log)
        nav.append('one\ntwo\nthree\nfour\nfive\n')
        nav.mouse(SimpleNamespace(event_type=MouseEventType.SCROLL_UP), None)
        position = log.cursor_position
        nav.append('six\n')
        self.assertFalse(nav.follow)
        self.assertEqual(nav.unread, 1)
        self.assertEqual(log.cursor_position, position)
        self.assertEqual((entry.text, entry.cursor_position), ('draft', 2))
        nav.move(100)
        self.assertTrue(nav.follow)
        self.assertEqual(nav.unread, 0)
        self.assertEqual(log.cursor_position, len(log.text))

    def test_latest_clears_selection_and_follows_new_output(self):
        from prompt_toolkit.buffer import Buffer
        log = Buffer()
        nav = ui.LogNavigation(log)
        nav.append('old\n')
        log.cursor_position = 0
        log.start_selection()
        nav.latest()
        nav.append('new\n')
        self.assertIsNone(log.selection_state)
        self.assertEqual(log.cursor_position, len(log.text))
        self.assertTrue(nav.follow)

if __name__ == '__main__': unittest.main()

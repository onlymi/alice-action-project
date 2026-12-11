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
    async def test_json_and_session(self):
        c = ui.Controller(router.load_config(), args())
        script = '''import json,sys
sys.stdin.read()
for e in [{'type':'thread.started','thread_id':'test-thread'},{'type':'item.completed','item':{'type':'agent_message','text':'done\\nCX_TASK_STATUS: SUCCESS'}},{'type':'turn.completed','usage':{'input_tokens':10,'output_tokens':2}}]: print(json.dumps(e),flush=True)
'''
        ok, thread, usage, code = await c.execute([sys.executable, '-c', script], 'test')
        self.assertTrue(ok); self.assertEqual(c.session, 'test-thread'); self.assertFalse(c.new)
        self.assertEqual(usage['input_tokens'],10)
        c.session = 'wrong'
        ok, *_ = await c.execute([sys.executable, '-c', script], 'test')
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
        self.assertIn('gpt-6.2-sol',calls[0]); self.assertIn('gpt-6.1-terra',calls[1]); self.assertIn('session-a',calls[1])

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
        self.assertIn('--last', calls[0]); self.assertNotIn('resume', calls[1])

    async def test_diagnostics(self):
        c = ui.Controller(router.load_config(), args(new=False))
        for message, expected in [('No previous sessions found.', True), ('Authentication failed', False)]:
            await c.execute([sys.executable, '-c', f'import sys; print({message!r}, file=sys.stderr); sys.exit(1)'], 'test')
            self.assertEqual(c.no_session, expected)

class PrefetchTests(unittest.IsolatedAsyncioTestCase):
    async def test_head_only_and_reuse(self):
        c = ui.Controller(router.load_config(), args())
        c.executing = True
        c.classify = AsyncMock(return_value=['plan'])
        c.enqueue('first'); c.enqueue('second')
        assert c.prefetch_job is not None
        await c.prefetch_job
        self.assertEqual(c.classify.await_count, 1)
        c.executing = False
        _, tasks = await c.take_plan(c.queue.pop())
        self.assertEqual(tasks, ['plan'])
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
        c.classify = AsyncMock(side_effect=lambda req, _: [req.prompt])
        c.enqueue('old'); assert c.prefetch_job is not None; await c.prefetch_job
        c.queue.begin_edit(); c.refresh_prefetch()
        c.enqueue('new'); assert c.prefetch_job is not None; await c.prefetch_job
        c.executing = False
        _, tasks = await c.take_plan(c.queue.pop())
        self.assertEqual(tasks, ['new'])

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

if __name__ == '__main__': unittest.main()

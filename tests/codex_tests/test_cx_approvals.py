import asyncio
import sys
import unittest
from unittest.mock import patch

from test_cx_queue import args, router, ui

SERVER = r'''
import json
import sys

def receive(method):
    msg = json.loads(sys.stdin.readline())
    assert msg['method'] == method, msg
    return msg

def send(value):
    print(json.dumps(value), flush=True)

def respond(request, result):
    send({'id': request['id'], 'result': result})

def notify(method, **params):
    send({'method': method, 'params': {'threadId': 'existing', 'turnId': 'turn', **params}})

respond(receive('initialize'), {})
receive('initialized')
resume = receive('thread/resume')
assert resume['params']['threadId'] == 'existing'
assert resume['params']['approvalPolicy'] == 'on-request'
assert resume['params']['approvalsReviewer'] == 'user'
assert 'sandbox' not in resume['params']
respond(resume, {'thread': {'id': 'existing'}})
respond(receive('turn/start'), {'turn': {'id': 'turn'}})

send({'id': 'command', 'method': 'item/commandExecution/requestApproval', 'params': {
    'threadId': 'existing', 'turnId': 'turn', 'command': 'example command', 'cwd': '/tmp',
}})
assert json.loads(sys.stdin.readline()) == {'id': 'command', 'result': {'decision': 'accept'}}

send({'id': 'permissions', 'method': 'item/permissions/requestApproval', 'params': {
    'threadId': 'existing', 'turnId': 'turn', 'permissions': {'network': {'enabled': True}},
}})
assert json.loads(sys.stdin.readline()) == {
    'id': 'permissions', 'result': {'permissions': {}, 'scope': 'turn'},
}

notify('item/completed', item={'type': 'agentMessage', 'text': 'CX_TASK_STATUS: SUCCESS'})
notify('turn/completed', turn={'id': 'turn', 'status': 'completed'})
assert not sys.stdin.read()
'''


class ApprovalTests(unittest.IsolatedAsyncioTestCase):
    async def test_approval_and_denial_resume_same_turn(self):
        controller = ui.Controller(router.load_config(), args(session='existing', new=False))
        turn = ui.Turn(str(router.PROJECT_ROOT), 'existing', False, None, None)
        requested = asyncio.Queue()
        show = controller.show_approval

        def capture(approval):
            show(approval)
            requested.put_nowait(approval)

        spawn = asyncio.create_subprocess_exec

        async def fake_server(*command, **kwargs):
            self.assertEqual(command, ('codex', 'app-server'))
            return await spawn(sys.executable, '-c', SERVER, **kwargs)

        with patch.object(controller, 'show_approval', capture), patch.object(
                asyncio, 'create_subprocess_exec', fake_server):
            task = asyncio.create_task(controller.execute(turn, 'test'))
            try:
                approval = await asyncio.wait_for(requested.get(), 3)
                self.assertIn('example command', approval.describe())
                self.assertFalse(task.done())
                with self.assertRaises(ValueError):
                    controller.decide_approval(2, True)
                controller.decide_approval(1, True)
                approval = await asyncio.wait_for(requested.get(), 3)
                self.assertIn('network', approval.describe())
                with self.assertRaises(ValueError):
                    controller.decide_approval(1, True)
                controller.decide_approval(2, False)
                ok, thread, _, code = await asyncio.wait_for(task, 5)
            finally:
                if not task.done():
                    controller.interrupt()
                    await asyncio.wait_for(task, 5)

        self.assertEqual((ok, thread, code), (True, 'existing', 0))
        self.assertEqual(controller.pending_approvals(), {})


class WriterConflictTests(unittest.IsolatedAsyncioTestCase):
    async def test_implicit_resume_conflict_preserves_plan_for_explicit_fork(self):
        conflict_server = SERVER[:SERVER.index("resume = receive")] + r'''
listing = receive('thread/list')
respond(listing, {'data': [{'id': 'existing'}]})
resume = receive('thread/resume')
assert resume['params']['threadId'] == 'existing'
print('thread-store conflict: thread existing already has an active writer', file=sys.stderr)
send({'id': resume['id'], 'error': {'code': -32603, 'message': 'Failed to create session'}})
assert not sys.stdin.read()
'''
        fork_server = SERVER[:SERVER.index("resume = receive")] + r'''
fork = receive('thread/fork')
assert fork['params']['threadId'] == 'existing'
respond(fork, {'thread': {'id': 'forked'}})
start = receive('turn/start')
assert start['params']['threadId'] == 'forked'
assert '[재시도]' in start['params']['input'][0]['text']
respond(start, {'turn': {'id': 'turn'}})
send({'method': 'item/completed', 'params': {'threadId': 'forked', 'turnId': 'turn',
     'item': {'type': 'agentMessage', 'text': 'CX_TASK_STATUS: SUCCESS'}}})
send({'method': 'turn/completed', 'params': {'threadId': 'forked',
     'turn': {'id': 'turn', 'status': 'completed'}}})
assert not sys.stdin.read()
'''
        controller = ui.Controller(router.load_config(), args(new=False))
        request = ui.Request('continue the interrupted work')
        scripts = iter((conflict_server, fork_server))
        spawn = asyncio.create_subprocess_exec

        async def fake_server(*command, **kwargs):
            return await spawn(sys.executable, '-c', next(scripts), **kwargs)

        with (patch.object(asyncio, 'create_subprocess_exec', fake_server),
              patch.object(router, 'select_tasks', return_value=[router.Task('resume', 'standard', 'test')]) as plan,
              patch.object(router, 'record_routing'), patch.object(router, 'record_usage')):
            self.assertFalse(await asyncio.wait_for(controller.run_request(request), 5))
            self.assertIsNone(controller.session)
            self.assertEqual(controller.failed_plan.session, 'existing')
            self.assertTrue(controller.failed_plan.writer_conflict)
            controller.schedule_retry(fork=True)
            self.assertTrue(await asyncio.wait_for(controller.run_request(request), 5))
            self.assertEqual(controller.session, 'forked')
            self.assertEqual(plan.call_count, 1)

import sys
import unittest
import json
import csv
import tempfile
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from task_status import Status, classify, diagnostic_status, line_style
import codex_router
import task_planner

class StatusTests(unittest.TestCase):
    def test_routing_history_preserves_plan_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(codex_router, 'PROJECT_ROOT', Path(directory)):
                task = codex_router.Task('private request', 'balanced', 'private reason')
                codex_router.record_routing('test-run', 'planner', 3, 1, [task], 'merged', 'commit', 0.25)
                path = Path(directory) / 'outputs/codex/routing_history.csv'
                with path.open() as stream:
                    row = next(csv.DictReader(stream))
                self.assertEqual(row['raw_task_count'], '3')
                self.assertEqual(row['final_call_count'], '1')
                self.assertEqual(row['selected_profiles'], 'balanced')
                self.assertNotIn('private', path.read_text())

    def test_planner_task_limit(self):
        profiles = {'economy': {}}
        self.assertEqual(task_planner.schema(profiles, 2)['properties']['tasks']['maxItems'], 2)
        tasks = {'tasks': [{'profile': 'economy', 'prompt': 'a'}] * 3}
        with self.assertRaises(task_planner.PlannerError):
            task_planner.validate_plan(tasks, profiles, 2)

    def check(self, expected, **kwargs):
        base = dict(code=0, completed=True, failed=False, cancelled=False, thread='id', final='CX_TASK_STATUS: SUCCESS')
        self.assertEqual(classify(**(base | kwargs)), expected)
    def test_markers(self):
        for status in (Status.SUCCESS, Status.SUCCESS_WITH_WARNINGS, Status.BLOCKED, Status.PARTIAL, Status.CODE_ERROR, Status.UNVERIFIED):
            self.check(status, final='report\nCX_TASK_STATUS: '+status.value.replace(' ', '_'))
    def test_missing_marker(self):
        self.check(Status.UNVERIFIED, final='done')
    def test_transport_priority(self):
        self.check(Status.CODEX_ERROR, code=1)
        self.check(Status.CODEX_ERROR, failed=True)
        self.check(Status.CANCELLED, code=1, cancelled=True)
        self.check(Status.APPROVAL_ERROR, code=1, diagnostic=diagnostic_status(
            'approval policy is Never; reject command'))
        self.check(Status.USAGE_LIMIT, failed=True, diagnostic=diagnostic_status(
            "You've hit your usage limit."))
        self.check(Status.CODEX_ERROR, code=1, diagnostic=diagnostic_status('Authentication failed'))
        self.check(Status.SUCCESS, diagnostic=diagnostic_status('approval denied'))

    def test_headless_approval_override_preserves_resume_and_model(self):
        config = {'profiles': {'standard': {'model': 'example', 'effort': 'low'}}}
        task = codex_router.Task('request', 'standard', 'test')
        prefix = ['codex', 'exec', '--json', '-c', 'approval_policy="never"',
                  '-m', 'example', '-c', 'model_reasoning_effort="low"']
        self.assertEqual(codex_router.exec_command(task, config, None, new=True), prefix + ['--', '-'])
        self.assertEqual(codex_router.exec_command(task, config, None), prefix + ['resume', '--last', '--', '-'])
        self.assertEqual(codex_router.exec_command(task, config, 'id'), prefix + ['resume', '--', 'id', '-'])

    def test_sequence_runner_labels_approval_failure_from_stderr(self):
        script = "import sys; sys.stdin.read(); sys.stderr.write('approval request failed\\n'); sys.exit(1)"
        output = StringIO()
        with redirect_stdout(output):
            ok, _, _, code = codex_router.run_exec([sys.executable, '-c', script], 'test')
        self.assertFalse(ok)
        self.assertEqual(code, 1)
        self.assertIn('[APPROVAL ERROR]', output.getvalue())
    def test_missing_completion(self):
        self.check(Status.UNVERIFIED, completed=False)
    def test_styles(self):
        self.assertEqual(len({line_style(f'[{s.value}]') for s in Status}), len(Status))
        self.assertEqual(line_style('[Queue] 요청 완료'), 'fg:'+ '#4ade80')
        self.assertEqual(line_style('[Queue] 현재 요청 중단'), 'fg:'+ '#fb923c')

    def test_sequence_runner_accepts_warning_marker(self):
        events = [
            {'type': 'thread.started', 'thread_id': 'test'},
            {'type': 'item.completed', 'item': {'type': 'agent_message', 'text': 'manual check pending\nCX_TASK_STATUS: SUCCESS_WITH_WARNINGS'}},
            {'type': 'turn.completed'},
        ]
        script = 'import sys; sys.stdin.read(); print(' + repr('\n'.join(json.dumps(event) for event in events)) + ')'
        ok, _, _, _ = codex_router.run_exec([sys.executable, '-c', script], 'test')
        self.assertTrue(ok)

    def test_exec_usage_requires_new_session(self):
        events = [
            {'type': 'thread.started', 'thread_id': 'test'},
            {'type': 'turn.completed', 'usage': {'input_tokens': 42, 'output_tokens': 3}},
            {'type': 'thread/tokenUsage/updated', 'usage': {'input_tokens': 1000000}},
        ]
        script = 'import sys; sys.stdin.read(); print(' + repr('\n'.join(json.dumps(event) for event in events)) + ')'
        command = [sys.executable, '-c', script]
        for expected_session, new_session, expected_usage in (
            (None, True, {'input_tokens': 42, 'output_tokens': 3}),
            (None, False, {}),  # resume --last
            ('test', False, {}),
        ):
            with self.subTest(expected_session=expected_session, new_session=new_session):
                ok, _, usage, _ = codex_router.run_exec(
                    command, 'test', expected_session, require_marker=False, new_session=new_session)
                self.assertTrue(ok)
                self.assertEqual(usage, expected_usage)

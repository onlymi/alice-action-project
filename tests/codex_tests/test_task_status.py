import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from task_status import Status, classify, line_style

class StatusTests(unittest.TestCase):
    def check(self, expected, **kwargs):
        base = dict(code=0, completed=True, failed=False, cancelled=False, thread='id', final='CX_TASK_STATUS: SUCCESS')
        self.assertEqual(classify(**(base | kwargs)), expected)
    def test_markers(self):
        for status in (Status.SUCCESS, Status.BLOCKED, Status.PARTIAL, Status.CODE_ERROR, Status.UNVERIFIED):
            self.check(status, final='report\nCX_TASK_STATUS: '+status.value.replace(' ', '_'))
    def test_missing_marker(self):
        self.check(Status.UNVERIFIED, final='done')
    def test_transport_priority(self):
        self.check(Status.CODEX_ERROR, code=1)
        self.check(Status.CODEX_ERROR, failed=True)
        self.check(Status.CANCELLED, code=1, cancelled=True)
    def test_missing_completion(self):
        self.check(Status.UNVERIFIED, completed=False)
    def test_styles(self):
        self.assertEqual(len({line_style(f'[{s.value}]') for s in Status}), len(Status))

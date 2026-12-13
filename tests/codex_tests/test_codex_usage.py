import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from codex_usage import KEYS, attributed_usage


class CodexUsageTests(unittest.TestCase):
    def test_only_correlated_turn_is_counted(self):
        events = []
        def add(kind, **payload):
            events.append(dict(type=kind, timestamp='t', payload=payload))
        def boundary(kind, turn_id):
            add('event_msg', type=kind, turn_id=turn_id)
        own = dict(zip(KEYS, (10, 8, 3, 1)))
        raw = dict(zip(KEYS, (110, 88, 33, 11)))
        for turn_id, message in [('external', 'another request'), ('own', 'request\n[reference]')]:
            boundary('task_started', turn_id)
            add('response_item', role='user', content=[{'text': message}])
            for _ in range(2):
                add('token_usage_record', thread_id='thread', turn_id=turn_id,
                    response_id=turn_id, usage=own, turn_token_usage=own, thread_token_usage=raw)
            boundary('task_complete', turn_id)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'rollout.jsonl'
            path.write_text('\n'.join(map(json.dumps, events)), encoding='utf-8')
            with patch('codex_usage.rollout_path', return_value=path):
                self.assertEqual(attributed_usage('thread', 'reference', raw),
                                 {**own, 'source': 'rollout.turn_token_usage'})
                self.assertEqual(attributed_usage('thread', 'missing', raw),
                                 {'source': 'unavailable:turn_unconfirmed'})
                self.assertEqual(attributed_usage('thread', 'reference', {}),
                                 {'source': 'unavailable:completion_mismatch'})

"""Read Codex rollout accounting without persisting request text."""
import json
import os
import re
from pathlib import Path
from uuid import uuid4

KEYS = ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens')


def rollout_path(thread):
    if not isinstance(thread, str) or not re.fullmatch(r'[0-9a-f-]{36}', thread):
        return None
    home = Path(os.environ.get('CODEX_HOME') or Path.home() / '.codex')
    matches = list((home / 'sessions').rglob(f'rollout-*-{thread}.jsonl'))
    return matches[0] if len(matches) == 1 else None


def correlate_prompt(command, prompt):
    if command[:2] not in (['codex', 'exec'], ['codex', 'app-server']):
        return prompt, None
    marker = f'CX execution reference: {uuid4().hex}'
    return f'{prompt}\n\n[{marker}]', marker


def read_turns(path, thread, marker=None):
    turns = {}
    active = None
    with path.open(encoding='utf-8') as stream:
        for line in stream:
            try:
                event = json.loads(line)
            except ValueError:
                if not line.endswith('\n'):
                    break
                raise
            payload = event['payload']
            kind = payload.get('type') if event['type'] == 'event_msg' else event['type']
            turn_id = payload.get('turn_id')
            if kind == 'task_started' and turn_id:
                active = turns.setdefault(turn_id, {'records': {}, 'timestamp': event['timestamp']})
            elif kind in ('task_complete', 'turn_aborted') and turn_id in turns:
                turns[turn_id].update(status=kind, duration_ms=payload.get('duration_ms'),
                                      ended=event['timestamp'])
                active = None
            elif kind == 'turn_context' and turn_id in turns:
                turns[turn_id].update(model=payload.get('model'), effort=payload.get('effort'))
            elif (kind == 'response_item' and active is not None
                  and payload.get('role') == 'user'):
                content = '\n'.join(item.get('text', '') for item in payload.get('content', []))
                active['request'] = True
                if marker and content.rstrip().endswith(f'[{marker}]'):
                    active['matched'] = True
                active['retry'] = active.get('retry', False) or '[재시도]' in content
                active['excluded'] = active.get('excluded', False) or 'Codex 사용량 분석 및 CX 개선 마무리' in content
            elif kind == 'token_usage_record' and payload.get('thread_id') == thread and turn_id in turns:
                turn = turns[turn_id]
                response = payload.get('response_id')
                records = turn['records']
                if not response or (response in records and records[response] != payload):
                    turn['ambiguous'] = True
                else:
                    records[response] = payload
    return turns


def totals(turn):
    records = list(turn['records'].values())
    if not records or turn.get('ambiguous'):
        return {}
    result = {}
    for key in KEYS:
        values = [row.get('usage', {}).get(key) for row in records]
        if any(type(value) is not int or value < 0 for value in values):
            return {}
        result[key] = sum(values)
    if any(result[key] != records[-1].get('turn_token_usage', {}).get(key) for key in KEYS):
        return {}
    if result['cached_input_tokens'] > result['input_tokens']:
        return {}
    return result


def attributed_usage(thread, marker, raw):
    try:
        path = rollout_path(thread)
        if path is None:
            return {'source': 'unavailable:rollout_missing'}
        candidates = [t for t in read_turns(path, thread, marker).values() if t.get('matched')]
        if len(candidates) != 1 or candidates[0].get('status') != 'task_complete':
            return {'source': 'unavailable:turn_unconfirmed'}
        turn = candidates[0]
        counts = totals(turn)
        if not counts:
            return {'source': 'unavailable:token_records_incomplete'}
        final = list(turn['records'].values())[-1]['thread_token_usage']
        if not isinstance(raw, dict) or any(raw.get(k) != final.get(k) for k in KEYS[:3]):
            return {'source': 'unavailable:completion_mismatch'}
        return {**counts, 'source': 'rollout.turn_token_usage'}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return {'source': 'unavailable:rollout_unreadable'}

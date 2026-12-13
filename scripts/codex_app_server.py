"""Translate a queue turn from Codex app-server to CX's execution events."""

import json
from dataclasses import dataclass

APPROVAL_METHODS = {
    'item/commandExecution/requestApproval': '명령 실행',
    'item/fileChange/requestApproval': '파일 변경',
    'item/permissions/requestApproval': '추가 권한',
}


@dataclass(frozen=True)
class Turn:
    cwd: str
    session: str | None
    new: bool
    model: str | None
    effort: str | None
    fork: bool = False


@dataclass(frozen=True)
class Approval:
    request_id: str | int
    method: str
    params: dict
    changes: tuple[str, ...]

    def describe(self):
        # JSON escapes newlines and control characters inside untrusted fields.
        details = {
            key: self.params[key]
            for key in ('kind', 'command', 'commandActions', 'cwd', 'environmentId',
                        'grantRoot', 'networkApprovalContext', 'permissions', 'reason')
            if self.params.get(key) is not None
        }
        if self.changes:
            details['paths'] = self.changes
        return f'{APPROVAL_METHODS[self.method]}\n' + json.dumps(details, ensure_ascii=False, indent=2)

    def response(self, accept):
        if self.method == 'item/permissions/requestApproval':
            result = {'permissions': self.params['permissions'] if accept else {}, 'scope': 'turn'}
        else:
            result = {'decision': 'accept' if accept else 'decline'}
        return {'id': self.request_id, 'result': result}


class AppServer:
    def __init__(self, stdin, stdout):
        self.stdin, self.stdout = stdin, stdout
        self.next_id = 0
        self.pending = {}
        self.file_paths = {}
        self.resume_session = None

    def send(self, message):
        self.stdin.write((json.dumps(message) + '\n').encode('utf-8'))

    def request(self, method, params):
        self.next_id += 1
        self.send({'id': self.next_id, 'method': method, 'params': params})
        return self.next_id

    async def events(self, turn, prompt, show_approval):
        init = self.request('initialize', {
            'clientInfo': {'name': 'cx', 'version': '1'},
            'capabilities': {'experimentalApi': True},
        })
        session = turn.session
        listing = opening = starting = thread = turn_id = usage = None

        def open_thread():
            # The server enforces configured sandbox and managed approval requirements.
            params = {'cwd': turn.cwd, 'approvalPolicy': 'on-request', 'approvalsReviewer': 'user'}
            if turn.model is not None:
                params['model'] = turn.model
            if turn.effort is not None:
                params['config'] = {'model_reasoning_effort': turn.effort}
            if session:
                if not turn.fork:
                    self.resume_session = session
                method = 'thread/fork' if turn.fork else 'thread/resume'
                return self.request(method, {**params, 'threadId': session, 'excludeTurns': True})
            return self.request('thread/start', params)

        while line := await self.stdout.readline():
            message = json.loads(line)
            method = message.get('method')
            request_id = message.get('id')
            params = message.get('params') or {}
            if method is None and request_id is not None:
                if 'error' in message:
                    yield {'type': 'turn.failed', 'error': message['error']}
                    return
                result = message.get('result') or {}
                if request_id == init:
                    self.send({'method': 'initialized'})
                    if turn.new or session:
                        opening = open_thread()
                    else:
                        listing = self.request('thread/list', {
                            'cwd': turn.cwd, 'limit': 1,
                            'sourceKinds': ['cli', 'vscode', 'exec', 'appServer'],
                        })
                elif request_id == listing:
                    rows = result['data']
                    if not rows:
                        yield {'type': 'turn.failed', 'message': 'No previous sessions found.'}
                        return
                    session = rows[0]['id']
                    opening = open_thread()
                elif request_id == opening:
                    thread = result['thread']['id']
                    yield {'type': 'thread.started', 'thread_id': thread}
                    starting = self.request('turn/start', {
                        'threadId': thread, 'input': [{'type': 'text', 'text': prompt}],
                    })
                elif request_id == starting:
                    turn_id = result['turn']['id']
            elif request_id is not None:
                if (method in APPROVAL_METHODS and thread is not None and turn_id is not None
                        and params.get('threadId') == thread and params.get('turnId') == turn_id):
                    approval = Approval(request_id, method, params,
                                        self.file_paths.get(params.get('itemId'), ()))
                    self.pending[request_id] = approval
                    show_approval(approval)
                else:
                    self.send({'id': request_id, 'error': {'code': -32601, 'message': 'Unsupported request in CX'}})
            elif thread is not None and params.get('threadId') == thread:
                if method == 'turn/started':
                    turn_id = params['turn']['id']
                elif method == 'serverRequest/resolved':
                    self.pending.pop(params['requestId'], None)
                elif method == 'turn/completed' and params['turn']['id'] == turn_id:
                    finished = params['turn']
                    if finished['status'] == 'completed':
                        yield {'type': 'turn.completed', 'usage': usage}
                    else:
                        yield {'type': 'turn.failed', 'error': finished.get('error') or finished['status']}
                    return
                elif params.get('turnId') == turn_id and turn_id is not None:
                    if method == 'thread/tokenUsage/updated':
                        counts = params['tokenUsage']['total']
                        usage = {local: counts.get(remote) for local, remote in (
                            ('input_tokens', 'inputTokens'), ('cached_input_tokens', 'cachedInputTokens'),
                            ('output_tokens', 'outputTokens'),
                        )}
                    elif method in ('item/started', 'item/completed'):
                        item = params['item']
                        kind = item['type']
                        if kind == 'fileChange' and method == 'item/started':
                            self.file_paths[item['id']] = tuple(change['path'] for change in item['changes'])
                        if kind in ('agentMessage', 'commandExecution', 'fileChange'):
                            yield {'type': method.replace('/', '.'), 'item': {
                                **item,
                                'type': {'agentMessage': 'agent_message', 'commandExecution': 'command_execution',
                                         'fileChange': 'file_change'}[kind],
                                'aggregated_output': item.get('aggregatedOutput'),
                                'exit_code': item.get('exitCode'),
                            }}

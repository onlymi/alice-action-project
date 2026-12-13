"""In-memory FIFO; all mutations occur on the UI event loop."""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Request:
    prompt: str
    template: str | None = None
    source: str | None = None


class TaskQueue:
    def __init__(self, limit=20):
        self.limit = limit
        self.pending = deque()
        self.editing = None

    def __len__(self):
        return len(self.pending) + int(self.editing is not None)

    def add(self, request):
        if not request.prompt.strip():
            raise ValueError('빈 요청입니다.')
        if len(self) >= self.limit:
            raise ValueError('대기열이 가득 찼습니다.')
        self.pending.append(request)

    def pop(self):
        if self.editing is not None or not self.pending:
            return None
        return self.pending.popleft()

    def begin_edit(self):
        if self.editing is not None or not self.pending:
            return None
        self.editing = self.pending.pop()
        return self.editing

    def finish_edit(self, prompt):
        if self.editing is None or not prompt.strip():
            raise ValueError('수정할 요청 또는 입력 내용이 없습니다.')
        # Edited natural-language requests are classified again, not forced to a template.
        self.pending.append(Request(prompt))
        self.editing = None

    def cancel_edit(self):
        if self.editing is not None:
            self.pending.append(self.editing)
            self.editing = None

    def remove(self, number):
        if self.editing is not None:
            raise ValueError('먼저 수정을 완료하거나 취소하세요.')
        if not 1 <= number <= len(self.pending):
            raise ValueError('잘못된 대기열 번호입니다.')
        del self.pending[number - 1]

    def clear(self):
        self.pending.clear()
        self.editing = None

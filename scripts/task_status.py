"""Conservative classification of a Codex turn; markers are self-reports."""
from enum import Enum
import re

class Status(str, Enum):
    SUCCESS = 'SUCCESS'
    SUCCESS_WITH_WARNINGS = 'SUCCESS WITH WARNINGS'
    PLANNER_ERROR = 'PLANNER ERROR'
    CODE_ERROR = 'CODE ERROR'
    CODEX_ERROR = 'CODEX ERROR'
    APPROVAL_ERROR = 'APPROVAL ERROR'
    USAGE_LIMIT = 'USAGE LIMIT'
    MODEL_ERROR = 'MODEL ERROR'
    BLOCKED = 'BLOCKED'
    PARTIAL = 'PARTIAL'
    UNVERIFIED = 'UNVERIFIED'
    CANCELLED = 'CANCELLED'

COLORS = dict(zip(Status, ('#4ade80','#a3e635','#facc15','#fb923c','#f87171','#e879f9','#38bdf8','#f472b6','#c084fc','#fbbf24','#94a3b8','#9ca3af')))
MARKERS = {'CX_TASK_STATUS: '+s.value.replace(' ', '_'): s for s in (Status.SUCCESS, Status.SUCCESS_WITH_WARNINGS, Status.CODE_ERROR, Status.BLOCKED, Status.PARTIAL, Status.UNVERIFIED)}
SUCCESS_STATUSES = frozenset((Status.SUCCESS, Status.SUCCESS_WITH_WARNINGS))

def diagnostic_status(message: str) -> Status | None:
    if re.search(
        r'\bapproval[_ -]policy\b|\bapprovals_reviewer\b|'
        r'\b(?:approval required|user approval is required|approval request failed|'
        r'approval denied|approval rejected|rejected by (?:policy|auto.review)|'
        r'auto.review (?:rejected|denied)|cannot (?:ask for|request) approval)\b',
        message, re.I,
    ):
        return Status.APPROVAL_ERROR
    if re.search(
        r'\b(?:usage[_ -]limit|rate[_ -]limit|too many requests|'
        r'insufficient_quota|quota exceeded)\b|\b429\s+too many requests\b',
        message, re.I,
    ):
        return Status.USAGE_LIMIT
    if re.search(
        r'\b(?:model_not_found|unsupported_model|model_not_supported|unknown model|unsupported model)\b'
        r'|\bmodel\b[^\n]*?\b(?:does not exist|not found|not supported|not available)\b'
        r'|\b(?:do not|don.t) have access to (?:this|the) model\b',
        message, re.I,
    ):
        return Status.MODEL_ERROR
    return None


def error_message(event: dict) -> str:
    error = event.get('message') or event.get('error', {})
    return str(error.get('message', '')) if isinstance(error, dict) else str(error)


def classify(*, code, completed, failed, cancelled, thread, final, diagnostic=None):
    if cancelled: return Status.CANCELLED
    if code != 0 or failed: return diagnostic or Status.CODEX_ERROR
    if not completed or not thread: return Status.UNVERIFIED
    lines = final.strip().splitlines()
    return MARKERS.get(lines[-1].strip(), Status.UNVERIFIED) if lines else Status.UNVERIFIED

def line_style(line):
    if line.startswith('[Queue] 요청 완료'):
        return 'fg:'+COLORS[Status.SUCCESS]
    if line.startswith('[Queue] 현재 요청 중단'):
        # The adjacent status line carries the precise failure category; use a clear failure color here.
        return 'fg:'+COLORS[Status.CODE_ERROR]
    match = re.match(r'^\[([^\]]+)\]', line)
    if match:
        for status, color in COLORS.items():
            if match[1] == status.value: return 'fg:'+color
    if line.startswith(('[Planner] 실패', '[Prefetch] 분석 실패')): return 'fg:'+COLORS[Status.PLANNER_ERROR]
    return ''

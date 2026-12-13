"""Read user-authored stages for validating planner output and applying merge directives."""
import re
from collections.abc import Collection
from dataclasses import dataclass


HEADING = re.compile(r'^\s{0,3}(#{1,6})\s+(.+?)\s*#*\s*$')
ROUTING_TITLE = re.compile(r'(?:\d+[.)]\s*)?Task Routing', re.I)
TASK = re.compile(r'(?:[-*+]\s+)?Task\s+([1-9][0-9]*)\s+\(([\w-]+)\)\s*:\s*(\S.*)', re.I)
PAIR = re.compile(
    r'Task\s+([1-9][0-9]*)\s*(?:과|와|and)\s*Task\s+([1-9][0-9]*)\s*(?:(?:의|는|은)\s*)?'
    r'(?:병합(?:이)?\s*(?:가능하다|허용된다|금지된다|금지)|'
    r'병합할\s+수\s+(?:있다|없다)|병합하지\s+않는다)[.!]?', re.I
)
NO_MERGE = {'병합 금지', '병합 금지한다', '병합하지 않는다', '병합하지 마세요', 'no merge'}
CROSS_PROFILE = re.compile(
    r'서로 다른 Profile의 (?:Task|작업)(?:는|은|를|을)?\s*병합하지 않는다[.!]?', re.I
)


@dataclass(frozen=True)
class Stage:
    number: int
    profile: str
    work: str


def parse(prompt: str, profiles: Collection[str], *, merge: bool) -> tuple[int, list[list[Stage]]] | None:
    stages: list[Stage] = []
    level = None
    found = False
    forbid_merge = False
    pairs: dict[tuple[int, int], bool] = {}
    for raw in prompt.splitlines():
        heading = HEADING.fullmatch(raw)
        if heading:
            depth = len(heading[1])
            if ROUTING_TITLE.fullmatch(heading[2].strip()):
                if found:
                    raise ValueError('Task Routing 섹션은 하나만 지정하세요.')
                found, level = True, depth
                continue
            if level is not None and depth <= level:
                level = None
        if level is None or not raw.strip():
            continue

        line = raw.strip()
        task = TASK.fullmatch(line)
        if task:
            expected = len(stages) + 1
            if task[1] != str(expected):
                raise ValueError(f'Task 번호는 1부터 순서대로 지정하세요. 예상 번호: {expected}')
            profile = task[2].casefold()
            if profile not in profiles:
                raise ValueError(f'Task {expected}: 등록되지 않은 Profile {profile}')
            stages.append(Stage(expected, profile, task[3]))
            continue

        directive = re.sub(r'^[-*+]\s+', '', line)
        if directive.rstrip('.!').casefold() in NO_MERGE:
            forbid_merge = True
        elif pair := PAIR.fullmatch(directive):
            # Bound conversion and report oversized task references as invalid routing.
            if max(len(pair[1]), len(pair[2])) > 2:
                raise ValueError('병합 대상 Task 번호가 범위를 벗어났습니다.')
            key = (int(pair[1]), int(pair[2]))
            allowed = not any(word in directive for word in ('금지', '없다', '않는다'))
            if key in pairs and pairs[key] != allowed:
                raise ValueError('같은 Task에 병합 허용과 금지가 함께 지정되었습니다.')
            pairs[key] = allowed
        elif CROSS_PROFILE.fullmatch(directive):
            continue
        elif (re.match(r'(?:(?:\d+[.)])\s+)?Task\b', directive, re.I)
              or re.search(r'병합|\bmerge\b', directive, re.I)):
            raise ValueError(f'Task 또는 병합 지시 형식을 확인하세요: {line}')

    if not found:
        return None
    if not stages:
        raise ValueError('Task Routing에 실행할 Task가 없습니다.')
    for (first, second), allowed in pairs.items():
        if first >= second or second > len(stages):
            raise ValueError('병합 대상 Task 번호를 실행 순서대로 지정하세요.')
        if allowed and (forbid_merge or second != first + 1
                        or stages[first - 1].profile != stages[second - 1].profile):
            raise ValueError('병합 허용은 금지 지시 없이 연속된 동일 Profile Task에만 지정할 수 있습니다.')
    groups: list[list[Stage]] = []
    for stage in stages:
        if merge and groups and pairs.get((stage.number - 1, stage.number), False):
            groups[-1].append(stage)
        else:
            groups.append([stage])
    return len(stages), groups

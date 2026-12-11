"""실행 위치와 무관한 프로젝트 기준 경로."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def resolve_episode_path(value: str | Path) -> Path:
    """이전 결과의 원본 경로도 새 data1/data2 위치로 해석합니다."""
    path = Path(value).expanduser()
    path = (PROJECT_ROOT/path if not path.is_absolute() else path).resolve()
    if path.exists() or not path.is_relative_to(PROJECT_ROOT):
        return path
    relative = path.relative_to(PROJECT_ROOT).as_posix()
    aliases = {
        'data/raw/26_2_machinelearning_2nd_data/data/': 'data/raw/data2/',
        'data/raw/26_2_machinelearning_2nd_data/video/': 'data/raw/data2/video/',
        'data/raw/fail/': 'data/raw/data1/fail/',
        'data/raw/success/': 'data/raw/data1/success/',
        'data/raw/video/': 'data/raw/data1/video/',
    }
    for old, new in aliases.items():
        if relative.startswith(old):
            return (PROJECT_ROOT/new/relative[len(old):]).resolve()
    return path


def episode_identity_path(value: str | Path) -> Path:
    """통합 복사본과 data1 변환본을 같은 원본 에피소드 경로로 식별합니다."""
    path = resolve_episode_path(value)
    raw = PROJECT_ROOT / 'data/raw'
    if path.is_relative_to(raw):
        parts = path.relative_to(raw).parts
        if len(parts) == 3 and parts[1] in ('fail', 'success'):
            dataset, label, filename = parts
            if dataset == 'data1_sim':
                return raw / 'data1' / label / filename
            if dataset == 'combine':
                source, _, original = filename.partition('_')
                if source in ('data1', 'data2') and original.startswith('episode_'):
                    return raw / source / label / original
    return path


def episode_comparison_id(value: str | Path) -> str:
    """OOF 비교에서 서로 다른 데이터셋의 같은 번호를 합치지 않습니다."""
    path = episode_identity_path(value)
    raw = PROJECT_ROOT / 'data/raw'
    if path.is_relative_to(raw):
        parts = path.relative_to(raw).parts
        if parts and parts[0] in ('data1', 'data2'):
            return f'{parts[0]}/{path.stem}'
    return path.stem

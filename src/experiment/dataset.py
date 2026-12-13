"""데이터셋별 원본·분할·출력 경로와 표본 수 설정."""
from dataclasses import dataclass, field
from pathlib import Path
import re

from .paths import PROJECT_ROOT


@dataclass(frozen=True)
class DatasetConfig:
    name: str = 'data1'
    raw_dir: str = 'data/raw/data1'
    split_dir: str = 'data/splits_data1'
    output_root: str = 'outputs/data1/baseline'
    expected_counts: dict[str, int] = field(default_factory=lambda: {'success': 27, 'fail': 21})
    test_counts: dict[str, int] = field(default_factory=lambda: {'success': 4, 'fail': 4})
    n_splits: int = 5
    seed: int = 42

    def __post_init__(self):
        if not isinstance(self.name, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', self.name):
            raise ValueError('dataset.name은 영문·숫자·밑줄·하이픈을 사용하세요.')
        for key in ('raw_dir', 'split_dir', 'output_root'):
            if not isinstance(getattr(self, key), str) or not getattr(self, key).strip():
                raise ValueError(f'dataset.{key} 경로가 비어 있습니다.')
        for key in ('expected_counts', 'test_counts'):
            counts = getattr(self, key)
            if not isinstance(counts, dict) or set(counts) != {'success', 'fail'} or any(type(v) is not int or v < 1 for v in counts.values()):
                raise ValueError(f'dataset.{key}에는 success/fail 양의 정수 개수가 필요합니다.')
        if type(self.n_splits) is not int or self.n_splits < 2:
            raise ValueError('dataset.n_splits는 2 이상의 정수여야 합니다.')
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError('dataset.seed는 0 이상의 정수여야 합니다.')
        if any(self.expected_counts[k] - self.test_counts[k] < self.n_splits for k in self.expected_counts):
            raise ValueError('Test 제외 후 각 클래스에 Fold 수 이상의 Development가 필요합니다.')
        if self.name != 'data1':
            for path, protected in ((self.split_path, PROJECT_ROOT/'data/splits_data1'),
                                    (self.output_path, PROJECT_ROOT/'outputs/data1/baseline')):
                if path == protected.resolve() or path in protected.resolve().parents:
                    raise ValueError('data2 등 새 데이터셋의 분할·출력은 기존 data1 경로와 분리하세요.')
        for path in (self.split_path, self.output_path):
            if path == self.raw_path or path in self.raw_path.parents or self.raw_path in path.parents:
                raise ValueError('분할·출력 폴더는 원본 데이터 폴더와 분리하세요.')

    def resolve(self, value):
        p = Path(value).expanduser()
        return (p if p.is_absolute() else PROJECT_ROOT/p).resolve()

    @property
    def raw_path(self): return self.resolve(self.raw_dir)

    @property
    def split_path(self): return self.resolve(self.split_dir)

    @property
    def output_path(self): return self.resolve(self.output_root)

    @property
    def development_counts(self):
        return {0: self.expected_counts['fail']-self.test_counts['fail'],
                1: self.expected_counts['success']-self.test_counts['success']}

    @property
    def test_label_counts(self): return {0: self.test_counts['fail'], 1: self.test_counts['success']}

    @property
    def valid_sizes(self):
        n = sum(self.development_counts.values())
        return {n//self.n_splits, (n+self.n_splits-1)//self.n_splits}


def read_dataset_config():
    from .settings import read_settings
    return DatasetConfig(**read_settings().get('dataset', {}))

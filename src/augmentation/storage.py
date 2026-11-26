"""증강 시계열의 영구·임시 저장을 공통 관리합니다."""
from contextlib import contextmanager
from pathlib import Path
import tempfile


@contextmanager
def timeseries_directory(output_dir, save):
    if save:
        directory = output_dir / 'augmented_timeseries'
        directory.mkdir(parents=True, exist_ok=True)
        yield directory
    else:
        with tempfile.TemporaryDirectory(prefix='alice-augmentation-') as temporary:
            yield Path(temporary)

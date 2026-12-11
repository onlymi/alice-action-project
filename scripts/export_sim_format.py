"""data1의 기록값을 보존하며 data2 컬럼 형식으로 내보냅니다."""

import csv
import json
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/data1"
SIM = ROOT / "data/raw/data1_sim"
SOURCE_SPLITS = ROOT / "data/splits_data1"
SPLITS = ROOT / "data/splits_data1_sim"
MAPPING = ROOT / "config/sim_column_mapping.json"


def header(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return next(csv.reader(stream))


def main():
    mapping = json.loads(MAPPING.read_text())
    data2_files = sorted((ROOT / "data/raw/data2").glob("*/*.csv"))
    if not data2_files:
        raise ValueError("data2의 기준 CSV가 필요합니다.")
    target = header(data2_files[0])
    if any(header(path) != target for path in data2_files):
        raise ValueError("data2 CSV 헤더가 서로 다릅니다.")
    inverse = {value: key for key, value in mapping.items()}
    source = [inverse.get(column, column) for column in target]
    files = sorted(path for label in ("fail", "success") for path in (RAW / label).glob("*.csv"))
    if not files or len(set(source)) != len(source):
        raise ValueError("원본 파일 또는 컬럼 매핑을 확인하세요.")

    with TemporaryDirectory(dir=SIM.parent) as temporary:
        staged = Path(temporary)
        for path in files:
            dest = staged / path.relative_to(RAW)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with path.open(newline="", encoding="utf-8-sig") as stream:
                reader = csv.reader(stream)
                columns = next(reader)
                if len(columns) != len(source) or set(columns) != set(source):
                    raise ValueError(f"{path}: 변환할 컬럼이 일치하지 않습니다.")
                indices = [columns.index(column) for column in source]
                with dest.open("w", newline="", encoding="utf-8") as output:
                    writer = csv.writer(output)
                    writer.writerow(target)
                    for row in reader:
                        if len(row) != len(columns):
                            raise ValueError(f"{path}:{reader.line_num}: 열 수가 다릅니다.")
                        writer.writerow(row[index] for index in indices)
        SIM.mkdir(exist_ok=True)
        for path in files:
            relative = path.relative_to(RAW)
            destination = SIM / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            (staged / relative).replace(destination)

    for path in SOURCE_SPLITS.rglob("*.csv"):
        dest = SPLITS / path.relative_to(SOURCE_SPLITS)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with path.open(newline="") as stream, dest.open("w", newline="") as output:
            reader = csv.DictReader(stream)
            writer = csv.DictWriter(output, fieldnames=reader.fieldnames or [], lineterminator="\n")
            writer.writeheader()
            for row in reader:
                relative = (ROOT / row["path"]).resolve().relative_to(RAW)
                row["path"] = (SIM / relative).relative_to(ROOT).as_posix()
                writer.writerow(row)
    print(f"{SIM}: {len(files)}개 CSV 변환 완료")


if __name__ == "__main__":
    main()

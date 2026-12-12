import csv
import io


def parse_csv_bytes(file_bytes: bytes) -> list[dict[str, str]]:
    text: str = file_bytes.decode("utf-8-sig")
    stream: io.StringIO = io.StringIO(text)
    reader: csv.DictReader[str] = csv.DictReader(stream)
    
    rows: list[dict[str, str]] = list(reader)
    return rows
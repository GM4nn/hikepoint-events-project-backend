import csv
import io
import secrets

CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

def parse_csv_bytes(file_bytes: bytes) -> list[dict[str, str]]:
    text: str = file_bytes.decode("utf-8-sig")
    stream: io.StringIO = io.StringIO(text)
    reader: csv.DictReader[str] = csv.DictReader(stream)
    
    rows: list[dict[str, str]] = list(reader)
    return rows

def generate_code() -> str:
    return "".join(secrets.choice(CODE_CHARS) for _ in range(12))
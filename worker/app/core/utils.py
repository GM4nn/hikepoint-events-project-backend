import csv
import io
import secrets
from openpyxl import load_workbook


CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def parse_csv_bytes(file_bytes: bytes) -> list[dict[str, str]]:
    text: str = file_bytes.decode("utf-8-sig")
    stream: io.StringIO = io.StringIO(text)
    reader: csv.DictReader[str] = csv.DictReader(stream)
    
    rows: list[dict[str, str]] = list(reader)
    return rows


def generate_code() -> str:
    return "".join(secrets.choice(CODE_CHARS) for _ in range(12))


def _cell_to_str(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        return str(int(value))  # Excel guarda 4 como 4.0
    return str(value).strip()


def parse_xlsx_bytes(file_bytes: bytes) -> list[dict]:
    workbook = load_workbook(io.BytesIO(file_bytes), read_only=True, data_only=True)
    try:
        lines = workbook.worksheets[0].iter_rows(values_only=True)
        headers = [_cell_to_str(value) for value in next(lines, ())]
        rows = []

        for number, values in enumerate(lines, start=2):
            row = {h: _cell_to_str(v) for h, v in zip(headers, values) if h}
            if any(row.values()):  # Excel suele dejar filas vacías al final
                row["_row"] = number
                rows.append(row)

        return rows
    finally:
        workbook.close()


def parse_rows(key: str, file_bytes: bytes) -> list[dict]:
    if key.lower().endswith(".xlsx"):
        return parse_xlsx_bytes(file_bytes)

    rows = parse_csv_bytes(file_bytes)
    for number, row in enumerate(rows, start=2):
        row["_row"] = number
    return rows
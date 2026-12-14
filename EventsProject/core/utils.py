import csv
import io

from django.utils.crypto import get_random_string
from openpyxl import Workbook, load_workbook

CODE_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
REQUIRED_HEADERS = ["guest_name", "party_size", "code"]
TEMPLATE_HEADERS = [
    "guest_name", "label", "is_graduate", "party_size",
    "code", "rsvp_status", "ticket_status", "sale_price",
]
TEMPLATE_EXAMPLE = ["Familia Ejemplo", "Familia", "false", "4", "EJEMPLO-0001", "PENDING", "PENDING", ""]


def generate_event_code():
    return get_random_string(8, CODE_CHARS)


def generate_code():
    return get_random_string(12, CODE_CHARS)


def validate_guest_file(filename: str, content: bytes) -> str | None:

    is_xlsx = filename.lower().endswith(".xlsx")
    result = _read_xlsx(content) if is_xlsx else _read_csv(content)

    if result is None:

        if is_xlsx:
            return "El archivo Excel está dañado o no es un .xlsx válido."

        return "El archivo está dañado o no está en UTF-8."

    headers, has_rows = result
    missing = [name for name in REQUIRED_HEADERS if name not in headers]

    if missing:
        return f"Faltan encabezados: {', '.join(missing)}"
    if not has_rows:
        return "El archivo no tiene invitados."

    return None


def _read_csv(content: bytes) -> tuple[list[str], bool] | None:
    
    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None

    lines = csv.reader(io.StringIO(text))
    headers = next(lines, [])
    return headers, any(any(line) for line in lines)


def _read_xlsx(content: bytes) -> tuple[list[str], bool] | None:

    try:
        workbook = load_workbook(io.BytesIO(content), read_only=True, data_only=True)
        lines = workbook.worksheets[0].iter_rows(values_only=True)
        headers = [str(value).strip() for value in next(lines, ()) if value is not None]
        has_rows = any(any(value is not None for value in line) for line in lines)
        workbook.close()

    except Exception:
        return None

    return headers, has_rows

def build_guest_template() -> str:
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Invitados"
    
    sheet.append(TEMPLATE_HEADERS)
    sheet.append(TEMPLATE_EXAMPLE)

    for column in sheet.columns:
        sheet.column_dimensions[column[0].column_letter].width = 18

    output = io.BytesIO()
    workbook.save(output)
    return output.getvalue()
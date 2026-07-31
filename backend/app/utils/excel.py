from io import BytesIO
from typing import Iterable

from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE

from app.core.exceptions import AppError


def sanitize_excel_value(value):
    if value is None:
        return None
    value = str(value).strip()
    if value.startswith(("=", "+", "-", "@")):
        value = "'" + value
    return ILLEGAL_CHARACTERS_RE.sub("", value)


def make_workbook(headers: list[str], rows: Iterable[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.append(headers)
    for row in rows:
        ws.append([sanitize_excel_value(row.get(header, "")) for header in headers])
    bio = BytesIO()
    wb.save(bio)
    return bio.getvalue()


def parse_xlsx(content: bytes, headers: list[str]) -> list[dict]:
    try:
        wb = load_workbook(BytesIO(content))
    except Exception as exc:
        raise AppError("Excel 文件解析失败", 40010, 400) from exc
    ws = wb.active
    found = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    if found[: len(headers)] != headers:
        raise AppError("Excel 表头不正确", 40011, 400)
    rows: list[dict] = []
    for row in ws.iter_rows(min_row=2, values_only=True):
        item = {headers[index]: (row[index] if index < len(row) else None) for index in range(len(headers))}
        if any(value is not None and str(value).strip() for value in item.values()):
            rows.append(item)
    return rows


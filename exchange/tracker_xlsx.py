"""Excel export and import in the "Grants tracker" layout used by the funding team.

The layout copies the team's Google Sheet: sheet "Assignments", title in B2,
header row 3 (Grants, Status, Start date, Due on, Grant Description,
Link to External Application), data from row 6, status list
Not started / In progress / Skipped / Done.
"""

from __future__ import annotations

import datetime as dt
import io
import re
from dataclasses import dataclass
from decimal import Decimal

from openpyxl import Workbook, load_workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from erp.models import Stage

SHEET_NAME = "Assignments"
TITLE = "GRANTS TRACKER"
SUBTITLE = (
    "List of grants/fundings for Dollar Scholars Foundation! Grants that are <= $5K are "
    "mainly project-based grants, but we still qualify and can definitely apply for!"
)
HEADERS = [
    "Grants",
    "Status",
    "Start date",
    "Due on",
    "Grant Description",
    "Link to External Application",
]
STATUSES = ["Not started", "In progress", "Skipped", "Done"]
HEADER_ROW = 3
FIRST_DATA_ROW = 6
FIRST_COL = 2  # column B

# ERP stage -> tracker status. The tracker is a to-do list, so every
# finished application (submitted, won, lost) is "Done".
STAGE_TO_STATUS = {
    Stage.PROSPECT: "Not started",
    Stage.APPLYING: "In progress",
    Stage.SUBMITTED: "Done",
    Stage.WON: "Done",
    Stage.LOST: "Done",
    Stage.DROPPED: "Skipped",
}
STATUS_TO_STAGE = {
    "not started": Stage.PROSPECT,
    "in progress": Stage.APPLYING,
    "done": Stage.SUBMITTED,
    "skipped": Stage.DROPPED,
}

GREEN = "FFD9EAD3"
GOLD = "FFCCA777"
RED = "FFFF0000"
GREY_TEXT = "FF666666"
THIN_BLACK = Side(style="thin", color="FF000000")
THIN_WHITE = Side(style="thin", color="FFFFFFFF")
BOX = Border(left=THIN_BLACK, right=THIN_BLACK, top=THIN_BLACK, bottom=THIN_BLACK)
TOP_LEFT = Alignment(horizontal="left", vertical="top", wrap_text=True)


# ---------------------------------------------------------------- export


def build_workbook(opportunities) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = SHEET_NAME
    ws.sheet_view.showGridLines = False

    for col, width in {
        "A": 2.5,
        "B": 47.75,
        "C": 12.25,
        "D": 18,
        "E": 18,
        "F": 48.5,
        "G": 60.38,
    }.items():
        ws.column_dimensions[col].width = width
    for row, height in {1: 12, 2: 44.25, 3: 29.25, 4: 4.5, 5: 1.5}.items():
        ws.row_dimensions[row].height = height

    white_box = Border(left=THIN_WHITE, right=THIN_WHITE, top=THIN_WHITE, bottom=THIN_WHITE)
    for r in (1, 2):
        for c in range(1, 8):
            cell = ws.cell(r, c)
            cell.fill = PatternFill("solid", fgColor="FFFFFFFF")
            cell.border = white_box

    title = ws["B2"]
    title.value = TITLE
    title.font = Font(name="Economica", size=36, bold=True, color="FF000000")
    title.fill = PatternFill("solid", fgColor=GREEN)
    title.alignment = Alignment(vertical="top", wrap_text=True)

    ws.merge_cells("C2:E2")
    sub = ws["C2"]
    sub.value = SUBTITLE
    sub.font = Font(name="Open Sans", size=10, color=GREY_TEXT)
    sub.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    for i, header in enumerate(HEADERS):
        cell = ws.cell(HEADER_ROW, FIRST_COL + i, header)
        red = header in ("Start date", "Due on")
        cell.font = Font(name="Economica", size=14, bold=True, color=RED if red else "FF000000")
        cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    for c in range(1, 8):
        ws.cell(4, c).fill = PatternFill("solid", fgColor=GOLD)

    row = FIRST_DATA_ROW
    for opp in opportunities:
        _write_row(ws, row, opp)
        row += 1
    last = max(row - 1, FIRST_DATA_ROW + 30)

    dv = DataValidation(type="list", formula1='"' + ",".join(STATUSES) + '"', allow_blank=True)
    dv.add(f"C{FIRST_DATA_ROW}:C{last}")
    ws.add_data_validation(dv)

    rng = f"A{FIRST_DATA_ROW}:G{last}"
    c6 = f"$C{FIRST_DATA_ROW}"
    ws.conditional_formatting.add(
        rng,
        FormulaRule(
            formula=[f'ISNUMBER(SEARCH("Done",{c6}))'],
            font=Font(color=GREY_TEXT),
            fill=PatternFill("solid", fgColor="FFEFEFEF", bgColor="FFEFEFEF"),
        ),
    )
    ws.conditional_formatting.add(
        f"C{FIRST_DATA_ROW}:C{last}",
        CellIsRule(operator="equal", formula=['"In progress"'], font=Font(color="FF008000")),
    )
    ws.conditional_formatting.add(
        f"E{FIRST_DATA_ROW}:E{last}",
        FormulaRule(
            formula=[
                f'AND(OR({c6}="In progress",{c6}="Not started"),'
                f"ISNUMBER($E{FIRST_DATA_ROW}),$E{FIRST_DATA_ROW}<=TODAY()+1)"
            ],
            font=Font(color="FFCC0000", bold=True),
        ),
    )
    ws.freeze_panes = "A5"

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _write_row(ws, row: int, opp) -> None:
    values = [
        opp.title,
        STAGE_TO_STATUS.get(opp.stage, "Not started"),
        _date_or_note(opp.opens_on, opp.opens_note),
        _date_or_note(opp.deadline, opp.deadline_note),
        opp.description,
        opp.link,
    ]
    ws.cell(row, 1).border = Border(
        left=THIN_BLACK, top=THIN_BLACK, bottom=Side(style="thin", color="FFF3F3F3")
    )
    for i, value in enumerate(values):
        cell = ws.cell(row, FIRST_COL + i, value if value not in ("", None) else None)
        cell.border = BOX
        cell.alignment = TOP_LEFT
        col = FIRST_COL + i
        if col == 2:
            cell.font = Font(name="Open Sans", bold=True)
        elif col in (4, 5):
            is_date = isinstance(value, dt.date)
            cell.font = Font(name="Open Sans", color=RED, bold=is_date and col == 5)
            if is_date:
                cell.number_format = "m/d/yyyy"
        elif col == 7 and value:
            cell.font = Font(name="Open Sans", color="FF0000FF", underline="single")
            cell.hyperlink = value
        else:
            cell.font = Font(name="Open Sans", color="FF000000")


def _date_or_note(date, note):
    return note or date or None


# ---------------------------------------------------------------- import


@dataclass
class TrackerRow:
    title: str
    status: str
    stage: str
    funder_name: str
    opens_on: dt.date | None
    opens_note: str
    deadline: dt.date | None
    deadline_note: str
    description: str
    amount_text: str
    amount_requested: Decimal | None
    link: str


class TrackerFormatError(ValueError):
    pass


def read_workbook(data: bytes) -> list[TrackerRow]:
    try:
        wb = load_workbook(io.BytesIO(data), data_only=True, read_only=True)
    except Exception as exc:  # noqa: BLE001 - any parse failure is a format error
        raise TrackerFormatError("The file is not a readable .xlsx workbook.") from exc
    ws = wb[SHEET_NAME] if SHEET_NAME in wb.sheetnames else wb.worksheets[0]
    rows = list(ws.iter_rows(values_only=True))
    header_idx, col = _find_header(rows)
    out = []
    for raw in rows[header_idx + 1 :]:
        cells = list(raw[col : col + 6]) + [None] * 6
        title = _text(cells[0])
        if not title:
            continue
        out.append(_parse_row(title, cells))
    return out


def _find_header(rows):
    for i, row in enumerate(rows[:20]):
        texts = [_text(v).lower() for v in row]
        if "grants" in texts and "status" in texts:
            return i, texts.index("grants")
    raise TrackerFormatError('No header row with "Grants" and "Status" was found.')


def _parse_row(title: str, cells) -> TrackerRow:
    status = _text(cells[1]) or "Not started"
    opens_on, opens_note = _parse_date(cells[2])
    deadline, deadline_note = _parse_date(cells[3])
    description = _text(cells[4])
    amount_text, amount = _parse_amount(description)
    return TrackerRow(
        title=title,
        status=status,
        stage=STATUS_TO_STAGE.get(status.lower(), Stage.PROSPECT),
        funder_name=re.split(r"\s+[—–-]\s+", title, maxsplit=1)[0].strip(),
        opens_on=opens_on,
        opens_note=opens_note,
        deadline=deadline,
        deadline_note=deadline_note,
        description=description,
        amount_text=amount_text,
        amount_requested=amount,
        link=_text(cells[5]),
    )


DATE_FORMATS = ("%B %d, %Y", "%b %d, %Y", "%m/%d/%Y", "%Y-%m-%d")


def _parse_date(value) -> tuple[dt.date | None, str]:
    """Return (date, note). The note keeps the original text when it says more than a date."""
    if value is None:
        return None, ""
    if isinstance(value, dt.datetime):
        return value.date(), ""
    if isinstance(value, dt.date):
        return value, ""
    text = _text(value)
    head = re.split(r";|, at ", text, maxsplit=1)[0].strip()
    for fmt in DATE_FORMATS:
        try:
            parsed = dt.datetime.strptime(head, fmt).date()
        except ValueError:
            continue
        return parsed, ("" if head == text else text)
    return None, text


AMOUNT_RE = re.compile(r"\$\s?([\d,]+(?:\.\d+)?)\s*[kK]?")


def _parse_amount(description: str) -> tuple[str, Decimal | None]:
    """'Up to $500; Supports...' -> ('Up to $500', 500). Ranges keep the upper bound."""
    head = description.split(";", 1)[0].strip() if description else ""
    if len(head) > 80:
        head = ""
    numbers = [Decimal(m.replace(",", "")) for m in AMOUNT_RE.findall(head)]
    return head, (max(numbers) if numbers else None)


def _text(value) -> str:
    if value is None:
        return ""
    return str(value).strip()

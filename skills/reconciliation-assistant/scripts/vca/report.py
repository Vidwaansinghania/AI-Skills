"""The output workbook the analyst reviews and signs off."""

from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from .check import Result
from .draft import DraftRun
from .variance import Variance, money, pct

BOLD = Font(bold=True)
PASS = PatternFill("solid", fgColor="E2EFDA")
FAIL = PatternFill("solid", fgColor="FCE4D6")
WRAP = Alignment(wrap_text=True, vertical="top")


def _header(ws, cols, widths):
    ws.append(cols)
    for cell in ws[ws.max_row]:
        cell.font = BOLD
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    ws.freeze_panes = "A2"


def write(path: Path, period: str, variances: list[Variance], run: DraftRun,
          results: dict[str, Result]) -> None:
    wb = Workbook()
    flagged = [v for v in variances if v.flagged]
    passed = sum(r.passed for r in results.values())

    ws = wb.active
    ws.title = "Summary"
    for row in [
        ("Period", period),
        ("Lines in pack", len(variances)),
        ("Lines flagged for commentary", len(flagged)),
        ("Drafts passing the number check", passed),
        ("Drafts needing a fix before review", len(flagged) - passed),
        ("Drafting mode", run.mode),
        ("Drafted by", run.source),
        ("Generated", datetime.now().strftime("%Y-%m-%d %H:%M")),
        ("", ""),
        ("Figures come from the variance calculation, not the drafter. "
         "Nothing here is final until a reviewer approves it on the Commentary sheet.", ""),
    ]:
        ws.append(list(row))
    for cell in ws["A"]:
        cell.font = BOLD
    ws.column_dimensions["A"].width = 36
    ws.column_dimensions["B"].width = 28

    ws = wb.create_sheet("Commentary")
    _header(ws, ["GL", "Line", "Draft commentary", "Check", "Issues",
                 "Reviewer", "Approved (Y/N)", "Final commentary"],
            [8, 28, 70, 8, 45, 14, 14, 70])
    for v in flagged:
        r = results[v.line.gl]
        ws.append([v.line.gl, v.line.name, run.texts.get(v.line.gl, ""),
                   "PASS" if r.passed else "FAIL", "; ".join(r.issues), "", "", ""])
        for cell in ws[ws.max_row]:
            cell.alignment = WRAP
        ws.cell(ws.max_row, 4).fill = PASS if r.passed else FAIL

    ws = wb.create_sheet("Variances")
    _header(ws, ["GL", "Line", "Type", "Budget", "Actual", "Variance", "Variance %",
                 "Assessment", "Flagged", "Owner", "Owner note"],
            [8, 28, 10, 14, 14, 14, 11, 13, 9, 20, 70])
    for v in variances:
        ws.append([v.line.gl, v.line.name, v.line.kind, v.line.budget, v.line.actual,
                   v.variance, round(v.pct, 1) if v.pct is not None else None,
                   "favourable" if v.favourable else "unfavourable",
                   "yes" if v.flagged else "", v.line.owner, v.line.note])
        for col in (4, 5, 6):
            ws.cell(ws.max_row, col).number_format = "#,##0;(#,##0)"
        ws.cell(ws.max_row, 11).alignment = WRAP

    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def console(period: str, variances: list[Variance], run: DraftRun, results: dict[str, Result]) -> str:
    flagged = [v for v in variances if v.flagged]
    lines = [f"{period}: {len(flagged)} of {len(variances)} lines flagged "
             f"({run.mode}: {run.source})", ""]
    for v in flagged:
        r = results[v.line.gl]
        pct_ = pct(abs(v.pct)) if v.pct is not None else "n/a"
        lines.append(f"[{'PASS' if r.passed else 'FAIL'}] {v.line.gl} {v.line.name}: "
                     f"{money(v.variance)} ({pct_})")
        lines.append(f"       {run.texts.get(v.line.gl, '')}")
        for issue in r.issues:
            lines.append(f"       ! {issue}")
    return "\n".join(lines)

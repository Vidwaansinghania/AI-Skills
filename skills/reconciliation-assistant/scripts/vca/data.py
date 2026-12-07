"""The input workbook: a synthetic sample generator and a loader.

The sample is made up. It is shaped like a credit union's monthly
budget-vs-actual pack, but no figure in it belongs to any real organisation.
"""

import random
from dataclasses import dataclass
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

SAMPLE_PERIOD = "August 2026"

# (GL code, line name, revenue or expense, budget, actual, budget owner)
SAMPLE_LINES = [
    ("4100", "Net interest income", "revenue", 4_850_000, 4_712_300, "Treasury"),
    ("4200", "Fee and commission income", "revenue", 612_000, 655_400, "Retail Banking"),
    ("4300", "Card interchange income", "revenue", 298_000, 301_150, "Payments"),
    ("5100", "Salaries and benefits", "expense", 2_140_000, 2_196_800, "People and Culture"),
    ("5200", "Technology and software", "expense", 486_000, 561_900, "Technology"),
    ("5300", "Occupancy", "expense", 312_000, 309_400, "Facilities"),
    ("5400", "Marketing", "expense", 145_000, 118_600, "Marketing"),
    ("5500", "Professional fees", "expense", 88_000, 131_250, "Finance"),
    ("5600", "Provision for credit losses", "expense", 410_000, 538_000, "Credit Risk"),
    ("5700", "Card processing", "expense", 176_000, 181_900, "Payments"),
    ("5800", "Training and development", "expense", 42_000, 39_100, "People and Culture"),
    ("5900", "Community investment grants", "expense", 95_000, 95_000, "Community Investment"),
]

# What budget owners told Finance. 5600 is deliberately missing: the draft
# must say the driver is pending instead of guessing one.
SAMPLE_NOTES = {
    "4100": "Two prime rate cuts of 25 bp each passed through to variable-rate loans "
            "faster than planned. Deposit rates reprice about one quarter later.",
    "4200": "Higher foreign exchange and wire volumes over the summer travel season.",
    "5200": "Core banking upgrade: two contractor invoices ($41K and $22K) landed in "
            "August instead of September. Timing only.",
    "5400": "Fall campaign launch moved from August to October.",
    "5500": "External review of the AI governance framework. Not in budget, one-off.",
}


# The other 88 lines are generated: revenue by branch region, expenses by
# department. A fixed seed means the same pack every run.
REGIONS = ["Downtown Vancouver", "East Vancouver", "Burnaby", "Surrey", "Richmond",
           "North Shore", "Fraser Valley", "Tri-Cities", "Victoria"]
REVENUE_ACCOUNTS = [  # (account, budget range)
    ("Mortgage interest income", (800_000, 2_400_000)),
    ("Personal loan interest income", (150_000, 500_000)),
    ("Service fee income", (60_000, 200_000)),
]
DEPARTMENTS = ["Member Service Centre", "Commercial Lending", "Wealth Management",
               "Payments", "Technology", "People and Culture", "Marketing", "Finance",
               "Risk and Compliance", "Facilities", "Legal", "Internal Audit"]
EXPENSE_ACCOUNTS = [
    ("Salaries and benefits", (150_000, 900_000)),
    ("Contractors", (10_000, 120_000)),
    ("Software licences", (5_000, 150_000)),
    ("Travel", (2_000, 25_000)),
    ("Supplies", (2_000, 15_000)),
]
# Owner explanations by account and direction ("over" = actual above budget).
NOTE_BANK = {
    ("Mortgage interest income", "over"): ["Renewal volumes in the region ran ahead of plan.",
                                           "Fewer early payouts than the budget assumed."],
    ("Mortgage interest income", "under"): ["Fewer purchase mortgages funded as the spring market cooled.",
                                            "Rate cuts passed through to variable-rate mortgages faster than planned."],
    ("Personal loan interest income", "over"): ["Auto loan and line-of-credit draws ran above plan."],
    ("Personal loan interest income", "under"): ["Unsecured lending paused for part of the month during a credit policy review."],
    ("Service fee income", "over"): ["Account package migration finished early, lifting monthly fees."],
    ("Service fee income", "under"): ["Fee waivers under the member hardship program ran higher than planned."],
    ("Salaries and benefits", "over"): ["Overtime to clear the month-end queue, plus a backfill hired ahead of plan."],
    ("Salaries and benefits", "under"): ["Vacancies still open; hiring pushed to next quarter."],
    ("Contractors", "over"): ["Project contractors extended by a month to finish testing."],
    ("Contractors", "under"): ["Project start moved to next month."],
    ("Software licences", "over"): ["Annual renewal billed in full this month instead of spread across the year."],
    ("Software licences", "under"): ["Licence true-up came in lower after unused seats were removed."],
    ("Travel", "over"): ["Team travel for the regional planning session."],
    ("Travel", "under"): ["Conference attendance cancelled."],
    ("Supplies", "over"): ["Refresh materials ordered earlier than planned."],
    ("Supplies", "under"): ["Bulk order deferred to next month."],
}


def _generated(seed: int = 2026):
    """88 lines plus owner notes. About one flagged line in five has no note, on purpose."""
    from . import config  # local import keeps data.py free of pipeline dependencies

    rng = random.Random(seed)
    specs = [(f"{6000 + 10 * i + j}", f"{region} - {acct}", "revenue", rng_, region + " branches")
             for i, region in enumerate(REGIONS)
             for j, (acct, rng_) in enumerate(REVENUE_ACCOUNTS)]
    specs += [(f"{7000 + 10 * i + j}", f"{dept} - {acct}", "expense", rng_, dept)
              for i, dept in enumerate(DEPARTMENTS)
              for j, (acct, rng_) in enumerate(EXPENSE_ACCOUNTS)]
    specs.append(("7900", "Corporate - Insurance premiums", "expense", (180_000, 260_000), "Finance"))

    lines, notes = [], {}
    for gl, name, kind, (lo, hi), owner in specs:
        budget = round(rng.uniform(lo, hi), -3)
        r = rng.random()
        if r < 0.70:
            move = rng.gauss(0, 0.025)
        elif r < 0.90:
            move = rng.choice([-1, 1]) * rng.uniform(0.06, 0.20)
        else:
            move = rng.choice([-1, 1]) * rng.uniform(0.20, 0.45)
        actual = round(budget * (1 + move) / 50) * 50
        lines.append((gl, name, kind, budget, actual, owner))

        var = actual - budget
        flagged = abs(var) >= config.ALWAYS_FLAG_DOLLARS or (
            abs(var) >= config.MIN_VARIANCE_DOLLARS and abs(var) / budget * 100 >= config.MIN_VARIANCE_PCT)
        account = name.split(" - ", 1)[1]
        options = NOTE_BANK.get((account, "over" if var > 0 else "under"))
        if flagged and options and rng.random() >= 0.2:
            notes[gl] = rng.choice(options)
    return lines, notes


@dataclass
class Line:
    gl: str
    name: str
    kind: str  # "revenue" or "expense"
    budget: float
    actual: float
    owner: str
    note: str = ""


def write_sample(path: Path) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Budget vs Actual"
    ws.append(["Period", SAMPLE_PERIOD])
    ws.append([])
    ws.append(["GL", "Line", "Type", "Budget", "Actual", "Owner"])
    gen_lines, gen_notes = _generated()
    for row in SAMPLE_LINES + gen_lines:
        ws.append(list(row))
    for cell in ws[3]:
        cell.font = Font(bold=True)
    for row in ws.iter_rows(min_row=4, min_col=4, max_col=5):
        for cell in row:
            cell.number_format = "#,##0"

    notes = wb.create_sheet("Owner Notes")
    notes.append(["GL", "Note"])
    notes["A1"].font = notes["B1"].font = Font(bold=True)
    for gl, note in {**SAMPLE_NOTES, **gen_notes}.items():
        notes.append([gl, note])

    for sheet, widths in ((ws, [8, 48, 10, 14, 14, 24]), (notes, [8, 100])):
        for col, width in zip("ABCDEF", widths):
            sheet.column_dimensions[col].width = width
    path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(path)


def load(path: Path) -> tuple[str, list[Line]]:
    """Read the period label and every line, with owner notes attached."""
    wb = load_workbook(path, data_only=True)
    ws = wb["Budget vs Actual"]
    period = str(ws["B1"].value or "").strip()
    lines = []
    for gl, name, kind, budget, actual, owner in ws.iter_rows(min_row=4, max_col=6, values_only=True):
        if gl is None:
            continue
        kind = str(kind).strip().lower()
        if kind not in ("revenue", "expense"):
            raise ValueError(f"GL {gl}: type must be revenue or expense, got {kind!r}")
        lines.append(Line(str(gl), str(name), kind, float(budget), float(actual), str(owner or "")))

    if "Owner Notes" in wb.sheetnames:
        notes = {str(gl): str(note).strip()
                 for gl, note in wb["Owner Notes"].iter_rows(min_row=2, max_col=2, values_only=True)
                 if gl is not None and note}
        for line in lines:
            line.note = notes.get(line.gl, "")
    return period, lines

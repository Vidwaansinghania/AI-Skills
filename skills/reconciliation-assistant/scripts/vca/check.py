"""The guardrail. A draft passes only if every number in it traces back to the source.

Rules, per commentary line:
  1. Every dollar figure, percentage and bare number must match a source figure
     at the precision it is written in ($48K matches 48,213; $49K does not).
  2. Words about direction (over/under budget, favourable/unfavourable) must
     agree with the computed variance.
  3. The draft must state the dollar variance itself.
  4. With no owner note, the draft must use the standard pending sentence and
     must not offer a cause of its own.
"""

import re
from dataclasses import dataclass, field

from . import config
from .variance import Variance

NUMBER = re.compile(
    r"(?<![A-Za-z0-9.])"                 # not glued to a word: skips Q3, FY2026, v1.2
    r"(?P<dollar>\$)?\s?"
    r"(?P<int>\d{1,3}(?:,\d{3})+|\d+)"
    r"(?:\.(?P<dec>\d+))?"
    r"\s?(?P<scale>K|M|million|thousand)?(?![A-Za-z])"
    r"\s?(?P<pct>%|percent)?",
    re.IGNORECASE,
)
SCALES = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6}
CAUSAL = re.compile(r"\b(due to|driven by|because|caused by|reflects|as a result of|owing to)\b", re.I)


@dataclass
class Token:
    text: str
    kind: str        # "money", "pct" or "plain"
    value: float
    tolerance: float  # half of the last written digit


@dataclass
class Result:
    gl: str
    passed: bool
    issues: list[str] = field(default_factory=list)


def tokens(text: str) -> list[Token]:
    out = []
    for m in NUMBER.finditer(text):
        decimals = len(m["dec"] or "")
        raw = float(m["int"].replace(",", "") + ("." + m["dec"] if m["dec"] else ""))
        scale = SCALES.get((m["scale"] or "").lower(), 1.0)
        unit = 10 ** -decimals * scale
        if m["pct"]:
            kind = "pct"
        elif m["dollar"] or m["scale"]:
            kind = "money"
        else:
            kind = "plain"
        out.append(Token(m.group(0).strip(), kind, raw * scale, unit / 2))
    return out


def allowed_values(v: Variance, period: str) -> dict[str, list[float]]:
    line = v.line
    allowed = {
        "money": [abs(line.budget), abs(line.actual), abs(v.variance)],
        "pct": [abs(v.pct)] if v.pct is not None else [],
        "plain": [],
    }
    # Numbers in the period label (the year) and the GL code may be quoted freely.
    for t in tokens(period) + tokens(line.gl):
        allowed["plain"].append(t.value)
    # Anything the budget owner wrote may be repeated, in its own units.
    for t in tokens(line.note):
        allowed[t.kind].append(t.value)
    return allowed


def matches(tok: Token, candidates: list[float]) -> bool:
    return any(abs(tok.value - c) <= tok.tolerance + 1e-9 for c in candidates)


def check_line(v: Variance, text: str, period: str) -> Result:
    if not text.strip():
        return Result(v.line.gl, False, ["no draft returned for this line"])
    issues = []
    allowed = allowed_values(v, period)

    found = tokens(text)
    if not any(t.kind == "money" and matches(t, [abs(v.variance)]) for t in found):
        issues.append("does not state the dollar variance")

    for tok in found:
        pool = allowed[tok.kind]
        if tok.kind == "plain":
            # A bare number might be money or a percent written loosely; accept it
            # only if it matches something in the source at its written precision.
            pool = allowed["plain"] + allowed["money"] + allowed["pct"]
        if not matches(tok, pool):
            issues.append(f"'{tok.text}' does not match any source figure")

    lower = text.lower()
    over = v.variance > 0
    if over and re.search(r"\b(under|below) budget\b", lower):
        issues.append("says under budget, but actual is above budget")
    if not over and v.variance != 0 and re.search(r"\b(over|above) budget\b", lower):
        issues.append("says over budget, but actual is below budget")
    says_unfav = re.search(r"\bunfavou?rable\b", lower)
    says_fav = re.search(r"\bfavou?rable\b", lower)   # \b stops this matching inside "unfavourable"
    if v.favourable and says_unfav:
        issues.append("says unfavourable, but the variance is favourable")
    if not v.favourable and says_fav:
        issues.append("says favourable, but the variance is unfavourable")

    if not v.line.note:
        if config.DRIVER_PENDING.lower() not in lower:
            issues.append("no owner note, and the pending sentence is missing")
        if CAUSAL.search(text):
            issues.append("gives a cause, but no owner note supports one")

    return Result(v.line.gl, not issues, issues)

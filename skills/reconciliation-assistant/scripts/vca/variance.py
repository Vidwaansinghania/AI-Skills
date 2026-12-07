"""Variance maths and flagging. All numbers in the output come from here, never from the model."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from . import config
from .data import Line


@dataclass
class Variance:
    line: Line
    variance: float      # actual minus budget
    pct: float | None    # variance as % of budget; None when budget is zero
    favourable: bool
    flagged: bool

    def facts(self) -> dict:
        """The pre-formatted figures the drafting step is allowed to use."""
        return {
            "gl": self.line.gl,
            "line": self.line.name,
            "type": self.line.kind,
            "budget": money(self.line.budget),
            "actual": money(self.line.actual),
            "variance": money(abs(self.variance)),
            "variance_pct": pct(abs(self.pct)) if self.pct is not None else "n/a",
            "direction": "over budget" if self.variance > 0 else "under budget",
            "assessment": "favourable" if self.favourable else "unfavourable",
            "owner": self.line.owner,
            "owner_note": self.line.note,
        }


def _half_up(value: float, places: int) -> Decimal:
    # Python's own rounding sends 43.25 to 43.2; a finance reader expects 43.3.
    return Decimal(str(value)).quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)


def money(value: float) -> str:
    """$48.2K below a million, $1.25M above it."""
    value = abs(value)
    if value >= 1_000_000:
        return f"${_half_up(value / 1_000_000, 2)}M"
    return f"${_half_up(value / 1_000, 1):,}K"


def pct(value: float) -> str:
    return f"{_half_up(value, 1)}%"


def analyse(lines: list[Line]) -> list[Variance]:
    out = []
    for line in lines:
        var = line.actual - line.budget
        pct_ = var / line.budget * 100 if line.budget else None
        favourable = var >= 0 if line.kind == "revenue" else var <= 0
        big = abs(var) >= config.ALWAYS_FLAG_DOLLARS
        material = abs(var) >= config.MIN_VARIANCE_DOLLARS and (
            pct_ is None or abs(pct_) >= config.MIN_VARIANCE_PCT)
        out.append(Variance(line, var, pct_, favourable, big or material))
    return out

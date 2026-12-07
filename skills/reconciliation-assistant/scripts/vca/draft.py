"""Drafts. The drafting model (or a person) writes sentences from figures it is handed.

This package never calls a model. Any AI assistant that can read facts.json and
write drafts.json will do. `offline` builds a fixed-template baseline with no
model at all, which is useful for demos and as a check that the number check
accepts text that is right by construction.
"""

from dataclasses import dataclass

from . import config
from .variance import Variance


@dataclass
class DraftRun:
    texts: dict[str, str]   # GL code -> commentary
    mode: str               # "ai" or "offline"
    source: str             # label shown on the Summary sheet, for example the assistant's name


def offline(flagged: list[Variance]) -> DraftRun:
    texts = {}
    for v in flagged:
        f = v.facts()
        pct = f" ({f['variance_pct']})" if f["variance_pct"] != "n/a" else ""
        text = (f"{f['line']} came in {f['variance']}{pct} {f['direction']}, "
                f"{f['assessment']}.")
        text += f" Owner note: {v.line.note}" if v.line.note else f" {config.DRIVER_PENDING}"
        texts[v.line.gl] = text
    return DraftRun(texts, "offline", "fixed template")

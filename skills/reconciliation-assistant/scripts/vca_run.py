"""Reconciliation Assistant: variance commentary for a budget-vs-actual workbook, checked by script.

Any AI assistant (or a person) can be the drafter. This script does the arithmetic and the checking.

    python vca_run.py facts  INPUT.xlsx [--out facts.json]      flagged lines and their pre-formatted figures
    python vca_run.py check  INPUT.xlsx --drafts drafts.json [--out review.xlsx]
                                                                 check every draft, write the review workbook
    python vca_run.py offline INPUT.xlsx [--out review.xlsx]     template drafts, no model (demo and baseline)
    python vca_run.py sample PATH.xlsx                          write the synthetic sample pack

Every command except `sample` also takes --min-dollars, --min-pct and --always-flag to change the
flagging thresholds for that run (defaults are in vca/config.py).

drafts.json is {"<GL>": "<commentary>", ...} or {"items": [{"gl": ..., "commentary": ...}]}.
`check` exits 1 while any draft fails, so the loop is: draft, check, fix the failing lines, check again.
"""

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # embedded Python doesn't add the script folder

from vca import check, config, data, draft, report, variance  # noqa: E402


def default_out(inp: Path) -> Path:
    return inp.with_name(f"{inp.stem} - variance commentary.xlsx")


def apply_thresholds(a) -> None:
    for attr, name in (("min_dollars", "MIN_VARIANCE_DOLLARS"), ("min_pct", "MIN_VARIANCE_PCT"),
                       ("always_flag", "ALWAYS_FLAG_DOLLARS")):
        value = getattr(a, attr, None)
        if value is not None:
            setattr(config, name, value)


def load(inp: Path):
    period, lines = data.load(inp)
    variances = variance.analyse(lines)
    return period, variances, [v for v in variances if v.flagged]


def cmd_facts(a) -> int:
    apply_thresholds(a)
    period, variances, flagged = load(a.input)
    payload = {
        "period": period,
        "lines_in_pack": len(variances),
        "thresholds": {
            "min_variance_dollars": config.MIN_VARIANCE_DOLLARS,
            "min_variance_pct": config.MIN_VARIANCE_PCT,
            "always_flag_dollars": config.ALWAYS_FLAG_DOLLARS,
        },
        "driver_pending_sentence": config.DRIVER_PENDING,
        "flagged": [v.facts() for v in flagged],
    }
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
        print(f"{period}: {len(flagged)} of {len(variances)} lines flagged. Facts written to {a.out}")
    else:
        print(text)
    return 0


def read_drafts(path: Path) -> dict[str, str]:
    raw = json.loads(path.read_text(encoding="utf-8-sig"))  # PowerShell writes a BOM
    if isinstance(raw, dict) and "items" in raw:
        raw = {str(i["gl"]): i["commentary"] for i in raw["items"]}
    return {str(k): str(v).strip() for k, v in raw.items()}


def finish(a, period, variances, flagged, run) -> int:
    expected = {v.line.gl for v in flagged}
    extra = sorted(run.texts.keys() - expected)
    for gl in extra:
        del run.texts[gl]
    results = {v.line.gl: check.check_line(v, run.texts.get(v.line.gl, ""), period) for v in flagged}
    out = a.out or default_out(a.input)
    report.write(out, period, variances, run, results)
    print(report.console(period, variances, run, results))
    if extra:
        print(f"\nIgnored drafts for lines that are not flagged: {', '.join(extra)}")
    failed = [gl for gl, r in results.items() if not r.passed]
    print(f"\n{len(results) - len(failed)} of {len(results)} drafts pass. Review workbook: {out}")
    return 1 if failed else 0


def cmd_check(a) -> int:
    apply_thresholds(a)
    period, variances, flagged = load(a.input)
    run = draft.DraftRun(read_drafts(a.drafts), "ai", a.drafted_by)
    return finish(a, period, variances, flagged, run)


def cmd_offline(a) -> int:
    apply_thresholds(a)
    period, variances, flagged = load(a.input)
    return finish(a, period, variances, flagged, draft.offline(flagged))


def cmd_sample(a) -> int:
    data.write_sample(a.path)
    print(f"Sample pack written to {a.path}")
    return 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("facts")
    f.add_argument("input", type=Path)
    f.add_argument("--out", type=Path)
    f.set_defaults(fn=cmd_facts)

    c = sub.add_parser("check")
    c.add_argument("input", type=Path)
    c.add_argument("--drafts", type=Path, required=True)
    c.add_argument("--out", type=Path)
    c.add_argument("--drafted-by", default="AI assistant", help="label written to the Summary sheet")
    c.set_defaults(fn=cmd_check)

    o = sub.add_parser("offline")
    o.add_argument("input", type=Path)
    o.add_argument("--out", type=Path)
    o.set_defaults(fn=cmd_offline)

    for sp in (f, c, o):
        sp.add_argument("--min-dollars", type=float, help="flag when variance is at least this many dollars AND --min-pct")
        sp.add_argument("--min-pct", type=float, help="percent of budget for the check above")
        sp.add_argument("--always-flag", type=float, help="flag any variance at least this large, whatever the percent")

    s = sub.add_parser("sample")
    s.add_argument("path", type=Path)
    s.set_defaults(fn=cmd_sample)

    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())

"""Edge cases for the number check. Runs with pytest, or directly: python tests/test_check.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from vca import config
from vca.check import check_line, tokens
from vca.data import Line
from vca.variance import analyse

PERIOD = "August 2026"
TECH = analyse([Line("5200", "Technology and software", "expense", 486_000, 561_900, "Technology",
                     "Two contractor invoices ($41K and $22K) landed in August. Timing only.")])[0]
PCL = analyse([Line("5600", "Provision for credit losses", "expense", 410_000, 538_000, "Credit Risk")])[0]
MKTG = analyse([Line("5400", "Marketing", "expense", 145_000, 118_600, "Marketing",
                     "Fall campaign moved to October.")])[0]


def ok(v, text):
    return check_line(v, text, PERIOD)


def test_exact_figures_pass():
    assert ok(TECH, "Technology came in $75.9K (15.6%) over budget, unfavourable. "
                    "Two contractor invoices ($41K and $22K) landed early.").passed


def test_rounded_figures_pass_at_written_precision():
    assert ok(TECH, "Technology was about $76K over budget, unfavourable.").passed
    assert ok(TECH, "Technology spend was $561,900 against $486,000, $75,900 over budget, "
                    "unfavourable.").passed


def test_draft_must_state_the_variance():
    r = ok(TECH, "Technology spend was $561,900 against $486,000, over budget, unfavourable.")
    assert not r.passed and "dollar variance" in r.issues[0]


def test_wrong_rounding_fails():
    assert not ok(TECH, "Technology was $77K over budget, unfavourable.").passed


def test_invented_number_fails():
    r = ok(TECH, "Technology came in $75.9K over budget, unfavourable, including $15K of licences.")
    assert not r.passed and "$15K" in r.issues[0]


def test_wrong_percent_fails():
    assert not ok(TECH, "Technology came in $75.9K (16.6%) over budget, unfavourable.").passed


def test_wrong_direction_fails():
    assert not ok(TECH, "Technology came in $75.9K under budget, unfavourable.").passed
    assert not ok(MKTG, "Marketing came in $26.4K over budget, favourable.").passed


def test_unfavourable_is_not_read_as_favourable():
    assert ok(TECH, "Technology came in $75.9K over budget, unfavourable.").passed
    assert not ok(MKTG, "Marketing came in $26.4K under budget, unfavourable.").passed


def test_us_spelling_checked_too():
    assert not ok(TECH, "Technology came in $75.9K over budget, favorable.").passed


def test_missing_note_needs_pending_sentence():
    assert ok(PCL, f"Provisions came in $128.0K (31.2%) over budget, unfavourable. "
                   f"{config.DRIVER_PENDING}").passed
    assert not ok(PCL, "Provisions came in $128.0K over budget, unfavourable.").passed


def test_missing_note_blocks_invented_cause():
    r = ok(PCL, f"Provisions came in $128.0K over budget, unfavourable, driven by higher "
                f"mortgage delinquencies. {config.DRIVER_PENDING}")
    assert not r.passed and any("cause" in i for i in r.issues)


def test_year_and_labels_are_not_numbers():
    assert ok(TECH, "In August 2026 (Q3, FY2026) technology came in $75.9K over budget, unfavourable.").passed


def test_empty_draft_fails():
    assert not ok(PCL, "").passed
    assert not ok(TECH, "").passed   # an owner note is no excuse for a missing draft


def test_tokeniser_units():
    got = {(t.kind, t.value) for t in tokens("$1.25M, $48.2K, 12.4%, 3 million, 7")}
    assert got == {("money", 1_250_000), ("money", 48_200), ("pct", 12.4),
                   ("money", 3_000_000), ("plain", 7)}


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"pass  {name}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL  {name} {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} passed")
    sys.exit(1 if failed else 0)

# Reconciliation Assistant

A variance commentary checker. An AI skill that drafts month-end variance commentary from a budget-vs-actual workbook, then checks every number in the draft against the source before a reviewer sees it.

It works with any capable AI model. The skill is a plain Markdown prompt (`SKILL.md`) in the open Agent Skills format plus a small Python package, so nothing in it is tied to one vendor.

## What it does

Finance teams write a sentence or two for each line that moved. The slow part is not the writing. It is the reviewer re-checking every figure, direction word and cause. This skill takes that check away from the reviewer.

Python does all the arithmetic: it computes each variance, flags the lines that matter, and formats the figures (`$75.9K`, `15.6%`). The assistant writes sentences around those figures and the budget owners' notes. Python then reads each sentence back and fails it if a number doesn't trace to the source, if it says "over budget" when the line came in under, if it calls an adverse variance favourable, or if it invents a cause where the owner gave none.

The output is an Excel workbook with the draft, a PASS or FAIL for each line and the reason for any failure, and blank reviewer, approval and final-wording columns. Nothing is final until a person signs off.

## How it works

| Step | What happens |
|---|---|
| 1. Facts | `vca_run.py facts` reads the workbook and writes `facts.json`: each flagged line with its budget, actual, variance, variance %, direction, favourable or unfavourable, owner and owner note. |
| 2. Draft | The assistant writes one or two sentences per flagged line into `drafts.json`, using only those figures and the owner note. With no owner note, it writes the figures and the fixed sentence "Driver not yet confirmed with the budget owner." |
| 3. Check | `vca_run.py check` tests every draft and exits 1 while any fails. The assistant rewrites the failing lines and runs it again. |
| 4. Review | The Excel workbook has Summary, Commentary and Variances sheets. A reviewer approves each line or edits the final wording. |

What the check tests, per line:

| Test | Example of a failure |
|---|---|
| Every dollar figure, percentage and bare number matches a source figure at the precision it is written in | `$80K` when the variance is $75.9K |
| The draft states the dollar variance | A sentence that only gives a percentage |
| Direction and assessment words agree with the numbers | "under budget" on a line that is over |
| With no owner note, the pending sentence is present and no cause is offered | "due to hiring" with nothing from the owner |

Numbers inside the owner's note, the period label and the GL code can be quoted freely.

## What it does not do

It confirms that the numbers and direction words are right. It cannot confirm that an owner's explanation is true, and it does not read the budget owner's note for sense. A reviewer still owns the judgement.

Flagging uses dollar and percent thresholds only (default: at least $25K and at least 5%, or at least $100K on its own). It reads one workbook layout, described below, and treats every figure as dollars.

## Requirements

| Need | Why |
|---|---|
| Python 3.10 or newer | Runs `scripts/vca_run.py` |
| `openpyxl` (`pip install -r requirements.txt`) | Reads and writes the workbooks |
| An agent that can run commands and edit files, optional | To run the whole loop for you. Otherwise run the commands yourself and paste `facts.json` into any chat assistant, then save its answer as `drafts.json`. |

## Install

| Where you run it | How |
|---|---|
| An agent that reads skills folders (Claude Code, OpenAI Codex, Gemini CLI, GitHub Copilot, Cursor and the others listed at [agentskills.io](https://agentskills.io)) | Copy this folder into the agent's skills folder as `reconciliation-assistant`, for example `git clone https://github.com/Vidwaansinghania/AI-Skills.git` and then `cp -r AI-Skills/skills/reconciliation-assistant ~/.claude/skills/`, then `pip install -r requirements.txt`. Each agent documents its own folder. |
| A chat assistant without skills | Run `facts` yourself, paste `SKILL.md` (below the `---` header) and `facts.json` into the chat, save the reply as `drafts.json` and run `check`. |

## Input layout

| Where | What |
|---|---|
| Sheet `Budget vs Actual`, cell B1 | Period label, for example "August 2026" |
| Row 3 | Headers |
| Row 4 onward, columns A to F | GL code, line name, type (`revenue` or `expense`), budget, actual, budget owner |
| Sheet `Owner Notes` (optional) | GL code in A, the owner's explanation in B, from row 2 |

Type matters: a revenue line over budget is favourable, an expense line over budget is not.

## Try it

```bash
python scripts/vca_run.py sample work/budget_vs_actual.xlsx
python scripts/vca_run.py facts work/budget_vs_actual.xlsx --out work/facts.json
python scripts/vca_run.py offline work/budget_vs_actual.xlsx --out work/review.xlsx
```

The sample is 100 invented lines shaped like a credit union's income statement. Twelve are flagged at the default thresholds and two have no owner note on purpose. `offline` drafts from a fixed template with no model, so it shows the workbook and the check without needing an assistant.

With an assistant, ask:

```
Draft variance commentary for work/budget_vs_actual.xlsx using the reconciliation-assistant skill.
```

Change the thresholds for one run with `--min-dollars`, `--min-pct` and `--always-flag`. Change the defaults in `scripts/vca/config.py`.

## Tests

```bash
python scripts/tests/test_check.py
```

Fourteen edge cases for the number check, including rounding, scale words (`K`, `million`), years and labels that look like numbers, and favourable versus unfavourable wording.

## Licence

Apache-2.0, like the rest of this repo. See [LICENSE](../../LICENSE). Anyone who uses or builds on this work must keep the [NOTICE](../../NOTICE) file and credit Vidwaan Singhania.

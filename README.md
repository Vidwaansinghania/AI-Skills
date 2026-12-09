# AI Skills

Seven AI skills for analysts and finance teams, and for anyone who works with a coding agent. Each one targets a specific failure: a single model hedging when it argues both sides of a trade, prose that reads as machine-written, draft numbers a reviewer has to re-check by hand, and the same correction repeated session after session.

![Terminal demo of reconciliation-assistant: the script flags 12 of 100 budget lines, fails a draft with a wrong figure, then passes all 12 once it is fixed](assets/demo.gif)

<sub>One of the seven, [reconciliation-assistant](skills/reconciliation-assistant), on its synthetic sample data. The wrong figure was planted to show the check; output is trimmed to two of the 12 lines.</sub>

Each skill is a plain Markdown prompt (`SKILL.md`) in the open [Agent Skills](https://agentskills.io) format, some with a small Python script, so they work with Claude, Codex, Gemini, Copilot, Cursor or any model that can load a prompt.

What the seven have in common:

- Plain Markdown. A skill is a `SKILL.md` you can read, edit and paste into any model, so nothing depends on one vendor.
- Code checks the numbers. Where a skill handles figures or your logs, a script does the arithmetic, redaction and verification instead of the model.
- Tests ship with the scripts: 14 for the number check in reconciliation-assistant, 12 for the digest in self-improve-suggestions.

[Skills](#skills) · [Investment committee](#investment-committee) · [Examples](#examples) · [Install](#install) · [Layout](#layout) · [Licence](#licence)

## Skills

| Skill | What it does | Code |
|---|---|---|
| [human-voice](skills/human-voice) | Rules that keep generated prose from reading like a language model wrote it: banned vocabulary, plain swaps and a final pass, distilled from Wikipedia's *Signs of AI writing* guide | Prompt only |
| [self-improve-suggestions](skills/self-improve-suggestions) | Reads your recent coding-agent sessions, reports what keeps going wrong and which hand work should become a skill, then checks on the next run whether the fixes worked | Python, with tests |
| [reconciliation-assistant](skills/reconciliation-assistant) | Drafts month-end budget-vs-actual commentary, then a script checks every number, direction word and missing driver against the workbook before a reviewer signs off | Python, with tests |
| [buy-side-equity-analyst](skills/buy-side-equity-analyst) | Builds the investment case for one company | Prompt only |
| [chief-risk-officer](skills/chief-risk-officer) | Assumes the case is wrong and attacks it | Prompt only |
| [macro-analyst](skills/macro-analyst) | Sorts the economy into one of six regimes and turns it into positioning | Prompt only |
| [portfolio-manager](skills/portfolio-manager) | Sizes the position against your holdings and gives a verdict | Prompt only |

## Investment committee

The last four skills split an investment committee into separate roles. One model arguing both sides of a trade tends to hedge; giving each argument its own prompt makes each one get made properly.

| Order | Skill | Input |
|---|---|---|
| Any time | macro-analyst | Current rate, inflation and growth data. It doesn't pick stocks |
| 1 | buy-side-equity-analyst | A company name, plus filings or financials if you have them |
| 2 | chief-risk-officer | The analyst's write-up |
| 3 | portfolio-manager | All of the above and your current holdings |

Each one also works alone. The risk officer is most useful on ideas you already like. Give them current data, through web search or numbers you paste in, because a model's training data has a cutoff and these prompts can't catch stale figures on their own.

## Examples

### Check a draft's numbers

reconciliation-assistant on its sample workbook, 100 invented budget lines. The assistant writes `work/drafts.json`; the script then checks every sentence.

```bash
cd AI-Skills/skills/reconciliation-assistant
pip install -r requirements.txt
python scripts/vca_run.py sample work/budget_vs_actual.xlsx
python scripts/vca_run.py facts work/budget_vs_actual.xlsx --out work/facts.json
python scripts/vca_run.py check work/budget_vs_actual.xlsx --drafts work/drafts.json
```

Real output, trimmed to two of the 12 lines. A wrong figure ($79.5K for $75.9K) was planted in one draft:

```
August 2026: 12 of 100 lines flagged (ai: AI assistant)

[PASS] 4200 Fee and commission income: $43.4K (7.1%)
       Fee and commission income was $43.4K (7.1%) over budget, favourable. Foreign exchange and wire volumes were higher over the summer travel season.
[FAIL] 5200 Technology and software: $75.9K (15.6%)
       Technology and software was $79.5K (15.6%) over budget, unfavourable. Two core banking upgrade contractor invoices ($41K and $22K) landed in August instead of September, so this is timing only.
       ! does not state the dollar variance
       ! '$79.5K' does not match any source figure

11 of 12 drafts pass.
```

The assistant rewrites the failing line and runs the check again. Fixed, all 12 pass and the review workbook is written.

### Run the investment committee on one company

Three prompts, in order. Paste each skill's `SKILL.md` first if your assistant doesn't load skills.

| Step | Skill | Prompt | You get |
|---|---|---|---|
| 1 | buy-side-equity-analyst | `Run a full buy-side workup on Costco.` | Thesis, moat rating, bear case, bull, base and bear scenarios, a confidence score out of ten and a position suitability call |
| 2 | chief-risk-officer | `Stress test this thesis. Where does it break?` plus the analyst's write-up | Three failure scenarios, a worst case with a drawdown estimate, a risk rating and an action from approve to reject |
| 3 | portfolio-manager | `Here's the thesis, the risk review, and my book. Size it.` plus your holdings | A position size as a percentage, the portfolio impact, the opportunity cost and a verdict from add to exit |

The output depends on your model and the data you give it, so none is shown here. Give step 1 filings or financials rather than letting it work from memory.

### Review your coding-agent sessions

From the project you want reviewed:

```
Run /self-improve-suggestions on this project.
```

You get up to 10 numbered recommendations. Each carries the date, the session title, a quote of what you said and the exact edit to make. Reply `apply 1, 3, 5` to apply those. The digest step can also run on its own:

```bash
python scripts/digest.py --days 30
```

### Clean up machine-sounding prose

Illustrative: both versions were written to show the rules, not captured from a model run.

| Before | After, with human-voice loaded |
|---|---|
| I've successfully refactored the parser to enhance maintainability and deliver a more robust, seamless experience. Additionally, this change serves as a crucial step toward future scalability. Let me know if you'd like me to delve deeper! | Moved the parser out of `main.py` into `parser.py` and added tests for empty input and bad dates. |

The rules cut the praise, the "serves as" framing and the closing offer, and say what changed.

## Install

| Where you run it | How |
|---|---|
| An agent that reads skills folders (Claude Code, OpenAI Codex, Gemini CLI, GitHub Copilot, Cursor and the others at [agentskills.io](https://agentskills.io)) | Copy the skill folders you want into the agent's skills folder |
| A chat assistant without skills (ChatGPT, Gemini, Claude.ai, a local model) | Paste a skill's `SKILL.md`, below the `---` header, into custom instructions, a project or the first message |

With Claude Code as the example:

```bash
git clone https://github.com/Vidwaansinghania/AI-Skills.git
cp -r AI-Skills/skills/human-voice ~/.claude/skills/     # one skill
cp -r AI-Skills/skills/* ~/.claude/skills/               # all seven
```

Swap `~/.claude/skills/` for your agent's skills folder. The two skills with scripts list their Python requirements in their own README.

## Layout

```
skills/
├── human-voice/                 SKILL.md, MIT licence
├── self-improve-suggestions/    SKILL.md, scripts/digest.py, tests/
├── reconciliation-assistant/    SKILL.md, scripts/, requirements.txt
├── buy-side-equity-analyst/     SKILL.md
├── chief-risk-officer/          SKILL.md
├── macro-analyst/               SKILL.md
└── portfolio-manager/           SKILL.md
```

Every folder is named for the skill inside it, so it can be copied as is. Each has its own README with usage examples.

These skills used to live in separate repos (Self-Improver-Loop, I-Hate-AI-Writing, Reconciliation-Assistant and Finance-Skills). Those are archived and point here.

## More

| Repo | What it is |
|---|---|
| [Productivity-Tools](https://github.com/Vidwaansinghania/Productivity-Tools) | Skills for everyday jobs: timetable to calendar, lecture notes, video questions, job applications |
| [Vault-Build-and-Maintenance](https://github.com/Vidwaansinghania/Vault-Build-and-Maintenance) | A starter Obsidian vault for working with an AI agent, and the skills that keep it tidy |
| [Multi-Agent-Equity-Research](https://github.com/Vidwaansinghania/Multi-Agent-Equity-Research) | Ten agents in eight stages that research a company and make a logged BUY, HOLD or SELL call |
| [The-House-Always-Wins](https://github.com/Vidwaansinghania/The-House-Always-Wins) | A tracker for stock trades disclosed by members of the US Congress |

## Licence

Apache-2.0, see [LICENSE](LICENSE). Anyone who uses or builds on this work must keep the [NOTICE](NOTICE) file and credit Vidwaan Singhania. `human-voice` is MIT, with its own licence in its folder.

The finance skills are prompts, not an investment adviser. Their output can be wrong or out of date, and none of it is investment advice.

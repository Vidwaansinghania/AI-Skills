# AI Skills

![Terminal demo of reconciliation-assistant: the script flags 12 of 100 budget lines, fails a draft with a wrong figure, then passes all 12 once it is fixed](assets/demo.gif)

<sub>One of the seven, [reconciliation-assistant](skills/reconciliation-assistant), on its synthetic sample data. The wrong figure was planted to show the check; output is trimmed to two of the 12 lines.</sub>

Seven AI skills for finance, writing and getting better results from a coding agent. Each one is a plain Markdown prompt (`SKILL.md`) in the open [Agent Skills](https://agentskills.io) format, some with a small Python script, so they work with Claude, Codex, Gemini, Copilot, Cursor or any model that can load a prompt.

[Skills](#skills) · [Investment committee](#investment-committee) · [Install](#install) · [Layout](#layout) · [Licence](#licence)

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

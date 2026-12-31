# qa-skills

Senior-level QA automation skills for AI agents.

Plugin for Claude Code, Codex and Antigravity, built on the Agent Skills standard.

## Structure

```
├── skills/                       # All skills
├── plugin.json                   # Codex + Antigravity
├── .claude-plugin/               # Claude Code
├── .agents/plugins/              # Codex marketplace
├── automation/                   # Reference Playwright framework example
└── docs/                         # Extra notes
```

## Install

Pick one channel per agent. Installing twice can list each skill twice.

```bash
# Claude Code (inside a session)
/plugin marketplace add 2tsoftwareapp/qa-skills
/plugin install qa-skills@qa-skills

# Codex
codex plugin marketplace add 2tsoftwareapp/qa-skills
codex plugin add qa-skills@qa-skills

# Antigravity
agy plugin install https://github.com/2tsoftwareapp/qa-skills
```

Manual fallback, from a clone of this repo:

```bash
mkdir -p ~/.agents/skills && cp -r skills/* ~/.agents/skills/   # Codex, Antigravity
mkdir -p ~/.claude/skills && cp -r skills/* ~/.claude/skills/   # Claude Code
```

Start with the **`qa-automation`** skill.

## Skills

| Skill | What it does |
|-------|----------------|
| `qa-automation` | Main framework: principles, pyramid, workflow, structure |
| `pom-framework` | Clean Page Object Model |
| `api-sql-testing` | API + SQL verification + bundled scripts |
| `test-pyramid` | Coverage strategy and decision matrix |
| `daily-qa-tasks` | Senior daily workflow |
| `parameterized-queries` | Safe SQL patterns |
| `injection-prevention` | SQL and NoSQL injection defense |
| `tool-stack` | Language and tool selection |
| `90-day-roadmap` | 90-day learning path |

## Reference Example

See `automation/` for a clean Playwright project structure that follows the skills.

## Principles

- API + SQL first
- Thin UI layer
- Independent test data
- No hard sleeps
- Parameterized queries only
- Parallel-safe tests

Built from real senior automation practices.

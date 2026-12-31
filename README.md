# qa-skills

Senior-level QA automation skills for AI agents.

Plugin for Claude Code, Codex and Antigravity, built on the Agent Skills standard.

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

## Use

Open any project and ask your agent: "set up QA for this project" (`qa-setup-project`). Then put a spec in the feature's `1-input/` folder and ask for test cases.

| Skill | Daily task |
|---|---|
| `qa-setup-project` | Scan the project, create the `qa/` folders |
| `qa-write-test-cases` | Analyze a spec, write cases, choose manual or automated |
| `qa-test-api-database` | Test APIs, verify data with SQL, prepare test data |
| `qa-automate-ui-tests` | Turn cases into UI tests |
| `qa-explore-app` | Exploratory sessions |
| `qa-run-and-report-tests` | Run tests, classify failures, daily report |
| `qa-report-bug` | Investigate and write bug reports |
| `qa-learn-automation` | Move from manual testing to automation |

## Workspace in your project

```text
qa/
├── profile.md
├── shared/{data,sql,reports}/
└── features/<feature>/
    ├── 1-input/     # spec, ticket, screenshots
    ├── 2-process/   # analysis.md, testcases.md, data/, sql/, sessions/
    └── 3-output/    # reports/, bugs/, evidence/
```

## Develop

```bash
python3 evals/check.py
```

`evals/triggers.json` lists prompts and the skill each one should activate.

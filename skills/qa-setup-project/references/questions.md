<!-- qa-skills questions 2.10.0 -->
# Setup questions

Ask with the question tool of the harness when it has one; otherwise ask in chat with numbered options and wait. The tester only picks answers, never types commands.

Rules:
- Put the option detection points to first, mark it recommended and say why in a few words. No evidence, no recommendation.
- Always allow another answer and "not sure" (recorded as `unknown`).
- A question tool takes at most 4 questions of 4 options each: send one group per call and allow several answers where the group says so.
- Skip a question whose answer is certain; show it in the preview instead.

## 1. Application (several answers)

| Question | Options | Evidence |
|---|---|---|
| Kind of application | web, API or backend, mobile, desktop | `app_hints`, manifests, API definitions |

## 2. Test types (several answers)

| Question | Options |
|---|---|
| Functional work | smoke or sanity, functional and retest, regression, exploratory or acceptance |
| Technical | API, database and SQL, UI automation, manual only |
| Non-functional | performance, basic security, compatibility and i18n, accessibility |

## 3. Environment and tools

| Question | Options | Evidence |
|---|---|---|
| Test automation today | the detected tool, another tool, none yet, not sure | `test_tools` |
| Test environment | staging, local, none yet (then ask for the URL) | `env_names` |
| Database access | read-only account exists, ask a developer, no database | `databases` |
| Where bugs go | Redmine, Jira, files only | `trackers` |

Redmine or Jira chosen: ask the project key and the names of the variables for URL and token. Never ask for the token itself.

## 4. Documents and first feature

| Question | Options | Evidence |
|---|---|---|
| Own templates | use the built-in ones, we have test case files, we have a bug report format, later | `case_files` |
| First feature | names taken from the spec or routes, later | repository |
| Language of documents | the language of the chat, English, another | the chat |
| Extra writing skill | none (built-in style), humanizer, stop-slop, avoid-ai-writing | mostly English documents; recommend none otherwise |

## 5. Preview

Show every value and the files that will be written. Options: create, change an item, cancel.

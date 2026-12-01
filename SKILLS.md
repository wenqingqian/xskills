# xskills Skill Registry

Single source of truth for classifying every skill in this plugin into one of
two strict categories:

| Type | Invocation | description format | desc budget |
| --- | --- | --- | --- |
| passive | Agent auto-triggers by judging the description | `x-<name>`: plain functional description | <= 1024 chars |
| active | User explicitly invokes by name or keyword; never auto-triggered | `x-<name>`: description starts with the explicit-only prefix template | <= 256 chars |

An active description is a routing label, not a manual: the prefix template alone
costs 119 chars, so 256 leaves room for roughly one keyword example plus one
sentence. Parameters, thresholds and guardrails belong in `SKILL.md`, not here.

Active-only prefix template (must prefix the description of every active skill):

```
Explicit-only: invoked ONLY when the user explicitly requests this skill by name
or its keywords; never auto-triggered.
```

## Skills

| name | type | description | usage |
| --- | --- | --- | --- |
| x-better-commit | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "better commit"); never auto-triggered. Draft or rewrite a commit title+body from the staged diff or a commit, then commit or amend. | `x-better-commit`; `x-better-commit --amend`; `x-better-commit <rev>` |
| x-code-clean | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "comments"); never auto-triggered. Scan a scope (default: uncommitted) for comment residue, secrets, inner imports, unused Python defs; report first. | `x-code-clean [scope in natural language]`; no flags — scope defaults to uncommitted changes |
| x-code-review | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "review"); never auto-triggered. Five-axis review (correctness, readability, architecture, security, performance) of a diff; apply approved fixes. | `x-code-review`; `x-code-review --range <start>..HEAD` |
| x-grilling | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "grill me"); never auto-triggered. Interview the user relentlessly about a plan, decision or idea until shared understanding is reached. | `x-grilling <topic>` |
| x-humanize-zh | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "humanize"); never auto-triggered. Rewrite Chinese text to be human-written: scan, adjudicate, restructure, verify; jargon out, facts & certainty kept. | `x-humanize-zh [pasted text or files]`; `x-humanize-zh --report` for the replacement report |
| x-skills | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "show skills"); never auto-triggered. List this plugin's skills with a one-line description each; --usage <name> shows one skill. | `x-skills`; `x-skills --usage <name>` |
| x-subagent-orchestration | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "use subagents"); never auto-triggered. Default-to-delegate Agent rules: subagents absorb bulk reading, search, test logs; built-in agents only. | `x-subagent-orchestration` |

## Adding a Skill

1. Create `skills/<x-name>/SKILL.md` with frontmatter `name` + `description`.
2. Every skill name starts with the `x-` prefix.
3. Classify it here (one row): passive if the agent may auto-trigger it via the
   description; active if it must only run on explicit user invocation — active
   descriptions carry the explicit-only prefix template above. Keep the
   description within its budget (256 active / 1024 passive); anything longer
   belongs in `SKILL.md`.
4. Register the row in this file before release; `verify-release.sh` checks that
   the registry and the `skills/` directory stay in sync, that the type matches
   the prefix contract, and that the description fits the budget.

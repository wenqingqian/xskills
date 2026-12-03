# xskills Skill Registry

Single source of truth for classifying every skill in this plugin into one of
three strict categories:

| Type | Invocation | description format | desc budget |
| --- | --- | --- | --- |
| passive | Agent auto-triggers by judging the description | `x-<name>`: plain functional description | <= 1024 chars |
| active | User explicitly invokes by name; never auto-triggered | `x-<name>`: the one unified active stub below, byte-identical for every active skill | n/a (fixed string) |
| deprecated | Never invoked, never auto-triggered | `x-<name>`: description starts with a `DEPRECATED` label and states the status | <= 256 chars |

Active skills route by name, so per-skill description text is context cost with
no routing value. Every active skill carries the same description, and its
purpose, keywords and invocation parameters live in the skill body.

```
Active-invocation skill. Never auto-triggered, invoked only when the user names
it. The skill body carries purpose and keywords.
```

A deprecated skill keeps its directory and body as an archive. Its frontmatter
description is replaced by a short `DEPRECATED` label, and the former routing
description is preserved verbatim in the body, so the classification can be
restored without rewriting it. Deprecated skills are never presented as
available.

## Skills

| name | type | description | usage |
| --- | --- | --- | --- |
| x-better-commit | active | Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords. | `x-better-commit`; `x-better-commit --amend`; `x-better-commit <rev>` |
| x-code-clean | active | Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords. | `x-code-clean [scope in natural language]`; no flags — scope defaults to uncommitted changes |
| x-code-review | deprecated | DEPRECATED: do not use or invoke. Retired skill, kept as an archive only. The former five-axis review description is preserved in the body. | none (deprecated) |
| x-grilling | active | Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords. | `x-grilling <topic>` |
| x-humanize-zh | active | Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords. | `x-humanize-zh [pasted text or files]`; `x-humanize-zh --report` for the replacement report |
| x-skills | active | Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords. | `x-skills`; `x-skills --usage <name>` |
| x-subagent-orchestration | active | Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords. | `x-subagent-orchestration` |

## Adding a Skill

1. Create `skills/<x-name>/SKILL.md` with frontmatter `name` + `description`.
2. Every skill name starts with the `x-` prefix.
3. Classify it here (one row): passive if the agent may auto-trigger it via the
   description, active if it must only run on explicit user invocation, or
   deprecated if it is retired and kept as an archive. An active skill's
   description is the unified stub above, byte-identical to every other active
   skill, and its purpose and keywords go in the body. A deprecated skill
   carries the `DEPRECATED` label and moves its former description into the
   body. Keep a passive description within 1024 chars and a deprecated one
   within 256.
4. Register the row in this file before release; `verify-release.sh` checks that
   the registry and the `skills/` directory stay in sync, that the description
   matches the type's label contract, and that the budget holds.

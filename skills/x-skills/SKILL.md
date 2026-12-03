---
name: x-skills
description: Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords.
---

# x-skills Workbench

List the skills belonging to this plugin (xskills): name, type and how each
one is invoked, so the user can see what is available. Active skills all carry
the same routing stub, so their purpose and keywords come from the skill body,
not from the registry row.

## When to invoke

This is an **active** skill: it runs only when the user explicitly asks for
it (by name or by keywords such as "list skills" / "show my skills"). Never
auto-trigger it based on the conversation content alone.

## Invocation parameters

| Invocation | Shows |
| --- | --- |
| `x-skills` | all skills: name / type / description / usage |
| `x-skills --usage <name>` | the usage column of one skill (its invocation parameters) |

## Steps

1. Read `SKILLS.md` at the plugin root (the registry — single source of
   truth for the skill list, classification, and usage).
2. With `--usage <name>`: show that skill's row (name, type, description,
   usage) only; if the name is not in the registry, say so and list the
   registered names.
3. Without parameters, present the skills in a table:

   | name | type | description | usage |
   | --- | --- | --- | --- |

   Every active skill carries the same routing stub, so print `see SKILL.md` in
   its description cell instead of repeating the stub six times. For each row
   from the registry, explain briefly:
   - `passive`: the agent auto-triggers it when the description matches the
     user's request — no need to name the skill.
   - `active`: the user must invoke it by name (or by the keyword its body
     lists); it is never auto-triggered. The usage column shows how.
   - `deprecated`: retired and never invoked. List it as deprecated and do not
     offer it as an option. Its directory stays as an archive.
4. If the registry mentions a skill whose `skills/` directory is missing (or
   vice versa), report the drift — do not silently present a stale list.

## Notes

- Answer in the user's language.
- The registry file lives at the plugin root (`SKILLS.md`), not inside the
  skill directory; read it from the plugin's installed location.

## Former description (moved out of the frontmatter)

> Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "show skills"); never auto-triggered. List this plugin's skills with a one-line description each; --usage <name> shows one skill.

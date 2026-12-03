---
name: x-code-clean
description: Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords.
---

# Code Cleanup

An **active** skill, run only on explicit invocation (by name or keywords such
as "clean up comments" / "trim comments" / "dead code" / "secrets"), never on
conversation content alone. Three check categories run every time:

1. **Comments & text** — four-tier classification (below) over every
   non-binary text file: comments, docstrings, help-style strings, doc
   prose. Dual review: extraction enumerates, subagents classify and sweep.
2. **Style** — registered style checkers (Python only for now).
3. **Code** — dead-code candidates (Python only for now).

Output a per-item report first, and edit only after the user confirms. **Read
`GUIDE.md` before classifying** — worked examples, the keep rule, the secrets
and semicolon rules, the spawn template, pitfalls.

## The core rule (the user's criterion)
It must NOT say **why the code is not written some other way** — past-Q&A
residue, noise for every future reader. A why-not with a concrete in-code
consequence is a design note → keep. A bare alternative-comparison deletes.

## Secrets (hard checker + soft pass)
Secret-shaped values — IPs, tokens, credentials — get a dual pass. The
`no-secrets` checker runs high-precision patterns, and loopback/doc-range hits
come back as flags, never hidden. The subagents sweep for unstructured ones
(internal hostnames, topology). A comment or doc-line hit → **delete the whole
line**, code and functional-string hits are report-only.

## Semicolons (hard checker + soft pass)
Prose in a comment, docstring, or descriptive string uses commas and periods.
A semicolon means two clauses were compressed onto one line, which is a
residue signal: either the second clause deserves its own sentence, or it
restates the code and goes. Replacements never introduce a semicolon.
`no-semicolon` enumerates every hit in comment text. Doc prose (md/rst) is
judged in the soft pass, report-only, and quoted code is flagged `code-sample`.

## Residue: citations, metadata, cross-refs (② by default)
Test-instance citations (models, hyper-params, parallel configs), date stamps,
skill/session references — git blame and the commit message are the permanent
database, comment copies rot → delete by default. Cross-refs are judged from
**this project's standpoint**: keep only vendored provenance, spec contracts,
and verified sync pointers. Asides and dangling refs delete (②). Exceptions
and worked cases: GUIDE.md.

## Examples: the two-condition keep rule
An example survives only as: ① a pitfall/warning whose hazard is intrinsic
to this code (a kernel that really materializes a huge intermediate) and
cannot be asserted, so it is a property of the code, not a memory. ② a
macro example — a mapping/algorithm/structure above one experiment's scope,
numbers as relative placeholders. Everything else deletes: results, measured
numbers, configs cited as facts (②). Assertable limits → `assert`.

## Four-tier classification
1. **① Delete** — feedback-driven "why not alternative X" explanations.
2. **② Delete** — restatements and residue: narration, signature mirrors,
   level duplicates (one canonical location), assert/raise preambles,
   experiment souvenirs, process/history narration, TOC docstrings,
   maintenance imperatives, secrets (whole-line delete), dead or background
   cross-refs.
3. **③ Trim** — public docstrings to a purpose line + non-obvious semantics.
   Design notes to constraint + consequence. Examples to one macro mapping.
4. **④ Keep / fine-tune** — non-obvious what/why, interface contracts,
   binding references, section dividers, one-line purpose docstrings,
   license headers (always keep). Fix only factual errors.

Docstrings follow the same tiers, but keep a one-line purpose statement on
public functions/classes. Descriptive strings (plain literals bound to a
whitelisted doc name, list in GUIDE.md) follow the same tiers. Functional
strings (raise/print/log, prompts, UI/i18n) are always ④ keep, and edits to
one are annotated "changes runtime output". Doc prose is **report-only**,
asked item by item even in "just fix it" mode.

## Scope (no invocation parameters)
The skill takes **no flags**, and the user states the scope in natural
language. "This commit / since commit X" → range mode: only added lines
reviewed, created files whole, and say so if the tree moved past the range
end. "The whole repo" → every non-binary text file, whole. Nothing said →
the uncommitted changes, and **state that scope at the top of the report**.

## Comment review fan-out (dual: extraction + subagents)
- Line sets and hard extraction: `changed_lines.py` gives added lines per
  modified file (created files whole, whole-repo mode skips it), then
  `extract_comments.py --lines-json -` enumerates comment/docstring/desc items.
- Partition the scope files 5–10 per `Explore` subagent by size (default 8,
  partition count may exceed the cap). Spawn **at most 5 at once**, in
  parallel, and queue the rest. Each gets the GUIDE.md spawn template
  (files + mode + extracted list + rules digest), classifies **every**
  listed item — the coverage floor, not the ceiling — and sweeps for what
  extraction cannot see (doc prose, unstructured secrets).
- The main agent grep-verifies every finding, applies the session-context
  pass, reports. Edits after confirmation are the main agent's.

## Checkers (all registered checkers always run)
`checks.py` has no checker selection — everything in `scripts/checks/` runs
every time. Checkers only *find*: report all findings, the user decides,
never drop one with a plausible excuse.

- `no-inner-import` (style, Python) — imports not at module top level.
  Legitimate patterns (six structural signals, GUIDE.md) downgrade to
  exemption candidates with a flag: reported, never hidden, no hoist.
- `dead-code` (code, Python) — module-level definitions never referenced in
  any repo `.py`. Exemption signals (`exported`, `decorated`, `entry-point`,
  `test-only`, `dynamic-ref`) reported as flags. Verify with your own grep.
- `no-secrets` (text, every non-binary file) — secret-shaped values.
  Exemption flags (`loopback`, `doc-range`) stay in the report, version-like
  noise is dropped at verification and accounted for in the summary.
- `no-semicolon` (text, comment languages) — semicolons in comment,
  docstring, and descriptive-string text, one finding per line with a hit
  count. `code-sample` flags mark quoted code (backtick span, fence, a code
  statement right after the hit). Markdown prose is the soft pass's job, so
  `.md` files are skipped.

## Workflow
### 1. Scope the files / run checkers
`python3 scripts/changed_lines.py [--range <start>..HEAD]` → `checks.py`
(same scope) → `extract_comments.py --files <scope files> [--lines-json -]`.

### 2. Verify and re-check
Grep-verify every finding against the real file (cite real file:line and
real text), then re-check session context: a function just added and
awaiting its caller is not dead code, so annotate, never delete.

### 3. Report (default, before any edit)
- State the scope first (range / whole repo / "uncommitted changes").
- **Changes** (tiers ①–③ and checker findings): `file:line` + original
  text (abridged) + tier/checker + replacement (verbatim for ③). Flagged
  findings are listed as exempted, secrets hits state "whole line deleted",
  and descriptive-string edits carry "changes runtime output".
- **Kept** (④): one compact line per file — line numbers + 3–6 word reason
  ("non-obvious why", "interface contract", "vendored provenance").

End with a summary count (delete N / trim N / keep N / violations M / exempted
K). Do not edit before the user confirms. "Just fix it" skips the report for
code comments and checker findings, never for doc prose.

### 4. Apply and verify
- Edit each accepted item (`Edit` tool, exact matches from the working tree).
- Syntax gate: `py_compile` / `bash -n` / `yaml.safe_load`. Say so when no toolchain exists.
- `git diff` self-check: only comments/strings/doc text changed, no behavior
  drift (descriptive-string edits are the expected exception).
- Commit only when asked, e.g. `Trim feedback-driven and redundant comments in <area>`.

## Former description (moved out of the frontmatter)

> Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "comments"); never auto-triggered. Scan a scope (default: uncommitted) for comment residue, semicolons, secrets, inner imports, dead Python defs.

# Changelog

## v0.13.0 (2026-12-03)

- New `no-semicolon` checker for `x-code-clean`
  (`scripts/checks/no_semicolon.py`, registered in the checker table):
  a semicolon in comment, docstring, or descriptive-string text is a
  finding, one per line with a hit count, ASCII or fullwidth. Rationale:
  prose in code needs only commas and periods, so a semicolon marks a line
  where two clauses were compressed, which is the exact shape the skill
  deletes. The remedy is a split into two sentences (③) or a delete of the
  weaker clause (②), and a replacement never introduces a semicolon.
- The checker stays on comment text on purpose. A semicolon in program code
  is a statement terminator (C/JS/Go) or a rare Python multi-statement line,
  and this skill never edits code. Markdown doc prose remains the soft
  pass's job, report-only. `code-sample` is the only exemption flag
  (backtick span, fenced block, or a code statement opening right after the
  hit), and it stays narrow by design: prose closes parentheticals with `)`
  before a semicolon constantly, so bracket shape is not evidence of code.
  A missed sample only means the agent judges the line, which is the safe
  direction.
- `SKILL.md` gains the semicolon rule section and the checker entry, and was
  rewritten to the 150-line ceiling with its own semicolons gone. `GUIDE.md`
  gains "Punctuation: the semicolon rule" (two verdicts with worked examples,
  exemption flags, report ordering) and the spawn-template digest bullet, and
  its prose is semicolon-free except the quoted defects.
- The plugin now follows the rule it enforces. Docstrings and comments in
  `scripts/*.py` (x-code-clean and x-humanize-zh) were swept, so running the
  checker over the plugin's own Python reports zero semicolon findings.
- Active descriptions collapse to one shared stub. All six active skills now
  carry the same frontmatter description ("Active-invocation skill. Never
  auto-triggered, invoked only when the user names it. The skill body carries
  purpose and keywords."), and each former per-skill description moved
  verbatim into the skill body under "Former description". Rationale: active
  skills route by name, so six distinct descriptions were permanent context
  cost with no routing value, since a skill's description loads with the skill
  list whether or not the skill runs. The former texts all restated what the
  body already says, so nothing is lost at invocation time.
- `verify-release.sh` [5] enforces that equality instead of a label prefix: an
  `active` row whose description differs from the stub fails the gate. The
  active description budget disappears with it (a fixed string cannot
  overrun), the passive 1024 budget stays, and a passive row must carry no
  active or deprecated label. `tests/t13` swaps its active-overrun case for an
  active-drift case.
- `x-code-review` is deprecated, not deleted. The frontmatter description is
  now a `DEPRECATED:` label, the body opens with a do-not-use banner, and the
  former routing description is preserved verbatim under "Former description"
  so the classification can be restored without rewriting it. The retired
  instructions and the archived `GUIDE.md` stay in place behind the banner.
- The registry gains a third classification. `SKILLS.md`, `README.md`, and
  `DEVELOPMENT.md` document `deprecated` (never invoked, `DEPRECATED:` label,
  former description in the body, 256-char budget), and `x-skills` reports such
  rows as deprecated instead of offering them. The gate checks the label in
  both directions: a `DEPRECATED:` label requires a `deprecated` row, and a
  `deprecated` row requires the label.
- New `tests/t14-no-semicolon.sh` asserts the exact hit set (prose hits,
  docstring, help string, fullwidth form, `.ini` marker skip, both
  `code-sample` shapes, and the no-flag control where prose closes a
  parenthetical). `tests/t04-verify-gate.sh` gains three mutations: a deprecated
  skill without its label, a `DEPRECATED:` label on an `active` row, and an
  active description that drifts from the stub. 14 scenarios green.

## v0.12.2 (2026-12-01)

- All seven active descriptions compressed under a new 256-char budget
  (3980 -> 1708 chars, -57%). Rationale: an active description is a routing
  label, not a manual - the `Explicit-only:` prefix template alone costs 119
  chars, so 256 holds one keyword example plus one sentence and nothing more.
  Thresholds (`<=50/72`), fan-out widths (5-10 files, at most 5 concurrent),
  pipeline phases and guardrails all stay in the SKILL.md bodies, where they
  were already the operative text; the only real loss is three of four
  keyword examples per skill, so invocation needs the remaining phrase or the
  skill name.
- `verify-release.sh` [5] gains the budget gate: an active description over
  256 chars or a passive one over 1024 chars fails the release. Length is
  counted in code points via python3 (already a gate dependency), not bytes,
  so a CJK passive description is not penalized for its encoding.
- New `tests/t13-desc-budget.sh`: pristine pass, active overrun, a 300-char
  description passing under the passive type (proves the allowance is
  type-driven, not length-driven), and the passive overrun.
- SKILLS.md and README.md descriptions are now byte-identical to the SKILL.md
  frontmatter; the three copies were drifting hand-written variants that no
  gate compared.

## v0.12.1 (2026-11-04)

- `x-humanize-zh` description slimmed (~1,150 -> ~430 chars) in SKILL.md
  frontmatter, SKILLS.md registry, and the README skills table. Rationale:
  an explicit-only skill's description only has to win name/keyword
  invocation and state one line of identity - the pipeline detail loads
  with SKILL.md on invocation, so carrying it in the permanent
  skill-list context is pure overhead (and risks host-side truncation).
  Behavior unchanged.

## v0.12.0 (2026-11-03)

- New active skill `x-humanize-zh`: a four-phase Chinese de-AI pipeline
  (scan -> adjudicate -> rewrite -> verify) over pasted text or files,
  fusing two MIT sources plus one new capability. Design decision: one
  skill with an internal phased pipeline rather than three separate
  skills or a workflow - same object, same trigger intent, same
  delivery, and the two sources' conflicting postures (conservative
  fidelity vs aggressive deletion) are resolved once under a single
  constraint hierarchy instead of by the user sequencing three skills.
- Fusion sources: Humanizer-zh (wenqingqian) contributes the
  fidelity-first constraint hierarchy, the 31 edit checkpoints with
  keep boundaries, file protection, and the delivery contract;
  stop-slop-zh (VincentOld) contributes the detection vocabulary (12
  phrase classes, 15 structural fingerprints), the rewrite moves, the
  five-dimension rubric (demoted to an internal pass/rewrite gate -
  scores are never shipped by default), and the genre caution list
  (operationalized as the genre matrix gating rule families per genre).
- New jargon capability (beyond both sources): candidate detection past
  any fixed list via three signals (uncommon, non-colloquial register,
  calqued/translationese) in Phase 1's semantic half, then context-rule
  adjudication in Phase 2 - R1 legit-term keep (term doing
  terminological work), R2 decoration replace (plain-word table),
  R3 empty-claim flag-or-delete (never fabricate specifics), R4 register
  match, R5 document-wide replacement consistency map, R6 protection
  zones; a translationese rewrite table (calque -> native phrasing).
- New `scripts/scan_zh.py` (ASCII source, stdlib only): loads the
  pattern data from `references/zh/patterns.json` (14 categories with
  replacement hints), masks fenced blocks and inline code before
  matching, and computes structure statistics in code (tricolon by
  clause shape, attributive chains, passive-marker density, monotone
  sentence/paragraph rhythm, heading echo). `--list` prints the decoded
  category table; JSON output with per-file hits and summary; exit 2
  only on usage/IO/data errors.
- Language policy exception (flagged for veto): verify-release [2] now
  exempts `skills/*/references/zh/` from the no-Chinese scan. Chinese
  working data (pattern tables, checkpoints, worked examples) is
  unmaintainable as escape sequences; instructions (SKILL.md, GUIDE.md)
  and scripts remain ASCII. Everything outside `references/zh/` still
  fails the gate; t04 asserts both sides of the boundary.
- SKILL.md at 126/150 lines; registry row, README layout + skills table
  updated; new t12 (scanner behavior + gate boundary + structure
  checks).

## v0.11.0 (2026-09-08)

- `x-code-clean` gains a restatement delete taxonomy (all ②, from the
  user's finalized list): code narration (the comment translates the
  next line; paraphrase counts, not just verbatim), signature
  restatement (Args/Returns mirroring names/types/returns — keep only
  non-obvious semantics), duplication across levels (one mechanism gets
  one canonical location — definition site by default, module docstring
  only for module-wide contracts, call sites use a name or one-line
  pointer), assert/raise preambles (the executable form is the better
  doc), experiment souvenirs (GPU count, rank, loss, shapes, memory,
  time, config values, "reported failure" — keep the generalized
  failure mechanism, never the observation), process/history narration
  (prototype, future implementation, added during review, dates,
  skill/session, plan/iteration/exp), table-of-contents docstrings
  (symbol table is the TOC), maintenance imperatives ("when adding a
  method later, forward it here" — real obligations become a stable
  invariant or an automated check, not prose), and dead or background
  cross-references. Bare alternative defenses stay under the existing
  core rule.
- Tier ③ gets explicit compress targets: public API docstrings to one
  purpose sentence plus non-obvious parameter semantics; design notes
  to constraint + consequence (backstory and repeated derivations
  delete); exactly one macro example per algorithm mapping; provenance
  only with a real sync obligation; and a post-delete pass enforcing
  the one-canonical-location principle on survivors.
- Boundary decisions made during integration (flagged for veto):
  named sync obligations between concrete artifacts (vendored
  provenance, verified in-repo sync pointers) stay ④ — the maintenance-
  imperative ban targets open-ended evolution rituals; and "most
  authoritative location" is operationalized as definition site first.
- GUIDE.md: new "delete taxonomy" and "compress rules" sections, dates
  section extended with the process-narration shapes, subagent spawn
  template digest and pitfalls updated. SKILL.md ② / ③ wording updated
  within the 150-line budget; registry description mentions the new
  categories and the 5-concurrent fan-out cap from v0.10.1.

## v0.10.1 (2026-09-08)

- `x-code-clean` comment fan-out is now concurrency-bounded: at most **5
  subagents run at once** (previously uncapped). Large scopes still
  partition 5–10 files per read-only `Explore` subagent, but partitions
  beyond five queue, and the next one spawns each time a running
  subagent finishes (its findings are collected and verified before
  moving on). Prevents unbounded subagent creation when the scope spans
  many files. SKILL.md/GUIDE.md updated; SKILL.md stays at 149 lines.

## v0.10.0 (2026-09-08)

- `x-code-clean` gains a secrets category for comments and text, built as a
  dual pass: the new `no-secrets` checker (high-precision patterns — IPv4/
  IPv6, AWS/GitHub/Slack/Google/OpenAI token shapes, private-key headers,
  bearer tokens, `password=/token:` assignments with literal values) runs
  over every non-binary text file, and the review subagents sweep for
  unstructured secrets (internal hostnames, topology, usernames) no regex
  catches. A hit in a comment/doc line deletes the whole line — no
  redact-and-keep; code/functional-string hits are report-only; loopback
  and RFC 5737/3849 doc-range addresses come back as exemption flags,
  never hidden. The report must state that deleting text does not scrub
  git history and that live credentials need rotation.
- Comment review returns to a dual hard/soft mechanism: the subagent
  fan-out of v0.9.0 is kept, and `extract_comments.py` is restored (from
  the v0.8.0 tree) as the hard coverage half. Its git plumbing is replaced
  by a `--lines-json` flag that consumes `changed_lines.py` output
  directly (stdin-friendly), so scope computation lives in one place and
  every comment/docstring/descriptive string in scope is enumerated
  before subagents classify them — the extraction list is the coverage
  floor (every item classified, none skipped), the subagent sweep the
  ceiling. `checks.py` likewise widens from `.py`-only to every
  non-binary text file (null-byte sniff), with Python-only checkers
  declaring `PYTHON_ONLY = True`.
- The assert-vs-example rule is rewritten as the two-condition keep rule:
  an example survives only as ① a pitfall/warning whose hazard is
  intrinsic to this code (an OOM note earns its place only on a
  kernel/function whose memory footprint really is a problem — a warning
  citing a past run, "TP=2 + 4b measured OOM", deletes outright) or ② a
  macro example above one experiment's scope with relative placeholder
  numbers. Absolute counter-examples, deleted by default: specific
  experiment results and experimental data (measured numbers, benchmark
  figures, configs cited as facts). The assert-first rule for real config
  restrictions is unchanged.
- Known checker noise is handled honestly: shape-only IP detection flags
  version-like numbers too ("2.6.32.5"); the verifier drops proven noise
  and accounts for the drop in the report summary.
- Tests: extraction tests restored from v0.8.0 (t02/t08/t09, renumbered),
  new t10 (extract + changed_lines composition, including the
  empty-payload-scopes-to-nothing contract) and t11 (no-secrets across
  file types, exemption flags, placeholder/version behavior); suite is
  now 11 scenarios.
- SKILLS.md/README registry descriptions updated; SKILL.md stays within
  the 150-line budget.

## v0.9.0 (2026-09-07)

- `x-code-clean` comment review re-architected from script extraction to a
  subagent fan-out. The old `extract_comments.py` (Python tokenize + 30+
  extension comment-marker heuristics) is deleted along with its tests
  (t01/t02/t08): subagents read whole files anyway, so best-effort
  extraction added maintenance without value. All non-binary text files
  are now in scope (code, configs, docs).
- Fan-out mechanism: the main agent partitions scope files 5–10 per
  read-only `Explore` subagent (sized by file, default 8, no count cap)
  and spawns them in parallel with a self-contained template (rules
  digest + GUIDE.md path + structured findings). Line scoping for
  range/uncommitted modes comes from the new `changed_lines.py` (diff
  hunk → added-line sets; created files reported whole; binary sniffing;
  git failures fail loudly) — new t01 covers both modes.
- Verification duties: every subagent finding is grep-verified against
  the real file:line by the main agent before it enters the report, and
  the session-context review stays with the main agent. Report format
  unchanged.
- Doc-prose policy: documentation files are fully reviewed, but their
  prose findings are report-only — each edit requires explicit itemized
  approval, even in "just fix it" mode.
- New residue rules (both ② delete by default, from real-world use):
  - Date stamps ("written 2026-09-05"): git blame is the database for
    when. Exceptions: license/copyright headers (always keep); dates
    bound to a live obligation ("compat shim removable after 2026-06").
  - Skill/session references ("modified per x-grilling"): process
    history lives in git blame + commit body. Strip-the-attribution
    rule: a cited comment with a real in-code reason keeps the reason,
    re-judged on its own merits.
- The v0.8.0 descriptive-strings whitelist survives without the script:
  subagents apply it by reading (help/description/doc/__doc__/epilog/
  usage/title/comment/note(s)/summary/about); functional strings
  (raise/print/log, prompts) stay untouchable; edits annotated as
  changing runtime output.
- SKILL.md rewritten within the 150-line budget (mechanism details
  pushed to GUIDE.md); GUIDE.md gains the spawn template, date/skill
  citation worked examples, and new pitfalls; SKILLS.md/README updated.

## v0.8.0 (2026-09-05)

- `x-code-clean` comment scope now covers Python descriptive strings: a
  plain string literal bound to a whitelisted documentation name
  (`help`, `description`, `doc`, `__doc__`, `epilog`, `usage`, `title`,
  `comment`, `note`/`notes`, `summary`, `about` — argparse `help=` being
  the motivating case) is extracted as kind `desc_string` and classified
  by the same four tiers as comments and docstrings.
- Two strings-specific guardrails: functional strings (raise/print/log
  messages, prompts, UI/i18n values) are always kept, even when they
  explain why — their audience is the running program's user, not the
  code reader; and every proposed desc_string edit is annotated
  "changes runtime output (CLI help / docs)", with the apply-step
  self-check treating desc_string text edits as the expected
  behavior-output exception.
- Non-Python languages keep heuristic comment extraction only (no string
  lexer); GUIDE.md lists the doc-bearing constructs to check in the read
  pass instead (cobra `Short:`/`Long:`, yargs `.describe()`, commander
  `.description()`), along with the whitelist and the known extractor
  limits (parenthesized/concatenated/prefixed literals, annotated
  assignments).
- Tests: new t08 covering the whitelist binding shapes (kwarg, attribute
  and constant assignment, triple-quoted constant) and the
  functional-string exclusions (error messages, f/b/r prefixes, dict
  values, non-whitelisted names, annotated assignments).

## v0.7.0 (2026-09-02)

- `x-code-clean` no-inner-import checker: legitimate inner imports are no
  longer hoist proposals. Structural exemption signals attach a flag and
  downgrade the finding to an exemption candidate — still reported, never
  hidden; the user decides (same contract as the dead-code flags).
  Signals, from real-world review feedback:
  - `optional-dep`: `try`/`except ImportError` with a silent fallback
    (probing for an optional dependency).
  - `lazy-activation`: `except ImportError` raising an actionable error,
    or a lazy-contract keyword in the module/enclosing docstring
    (heuristic; the agent verifies the contract).
  - `test-local`: test files (`tests/`, `test_*.py`, `conftest.py`) or an
    import alias used as an in-file patch target (mock.patch style).
  - `circular-guard`: hoisting would close an in-repo import cycle
    (module-level import graph, BFS from the target back to the current
    module; external targets are left to agent judgment per GUIDE.md).
  - `heavy-deferral`: heavy third-party family (torch/transformers/triton
    and friends, extendable constant) imported inside a CLI entry
    (`main`/`cli`, `__main__.py`, or the `__name__` guard).
  - `typing-only`: module-level `if TYPE_CHECKING:` blocks.
- Report workflow updated: flagged findings group as exempted (flag +
  reason, no hoist proposal); summary counts violations and exempted
  separately. GUIDE.md carries the six categories with worked examples
  and the agent-side verification duties; SKILL.md/SKILLS.md descriptions
  updated.
- Tests: new t07 covering all six flags, the never-hidden contract, and
  the single hoist proposal for an unflagged violation.

## v0.6.0 (2026-09-01)

- `x-better-commit` title rules hardened after real-world misses:
  - Zero-context reader principle: the title and body are written for
    someone who knows only the repository; session-local shorthand
    (review-finding IDs like "R1-R8", "review leftovers", "pre-surgery")
    is banned everywhere. Public issue numbers remain the only allowed
    outside reference and live in the body footer.
  - Type prefix unconditionally mandatory: the old "follow the repo's
    existing vocabulary" escape hatch let agents drop `feat:` in repos
    with non-conventional logs. Repo convention may now adjust only the
    type set and scope usage.
  - One outcome, judged by grammar position rather than symbol: no
    separator may join two verb-bearing clauses, and deliverable
    enumeration in the title is banned outright. Remediation order:
    umbrella rewrite first, dominant-change-plus-body second, and never
    splitting an already-made commit (split advice only while drafting).
  - Meta-narration banned: file counts ("7 files"), "part N/M", and
    "pre-/post-*" sequence markers no longer appear in titles.

## v0.5.0 (2026-09-01)

- x-code-clean rework — now three check categories over one scope: comment
  cleanup, style checks, and the new dead-code detection.
- Invocation parameters removed: the skill takes no flags; the user states
  the scope in natural language (files/directories or "since commit X") and
  the agent maps it onto `--files`/`--range`; default is the uncommitted
  changes, stated at the top of the report. `checks.py` dropped
  `--check`/`--all`/`--list` and always runs every registered checker.
- Comment cleanup gains a cross-file/cross-repo reference rule: keep only
  references that create a constraint or provenance this project needs
  (vendored-code provenance, external spec contracts, verified in-repo sync
  pointers); delete informational asides into other projects/repos;
  dangling in-repo references are always deleted. GUIDE.md carries the
  worked cases.
- New `dead-code` checker (Python only): module-level functions/classes/
  constants defined in scope files but never referenced in any repo `.py`;
  candidates from scope files, references searched repo-wide; exemption
  signals (`exported`, `decorated`, `entry-point`, `test-only`,
  `dynamic-ref`) are reported as flags, never hidden.
- New workflow step "session-context review": findings are re-checked
  against what this session just built (e.g. a function awaiting its caller
  is not dead code) before the report.
- verify-release.sh SKILL.md size budget raised from 120 to 150 lines;
  DEVELOPMENT.md synced.
- Tests: t03 rewritten for the flagless checks.py; new t06 covers the
  dead-code checker.

## v0.4.0 (2026-08-27)

- New active skill `x-better-commit`: draft or rewrite a git commit
  message — title and body — from the staged diff or an existing commit.
  Carries the title rules (type prefix, imperative mood, specific and
  diff-grounded, <=50/72 chars, one coherent purpose — tightly coupled
  changes may share a commit) and the body rules (optional by default:
  only non-obvious changes get a body; when written — why before what,
  wrapped at 72, behavior over narration, concrete numbers, footer
  refs), plus a final check that refuses to rewrite published history
  and a worked example.
- Three modes: `x-better-commit` commits staged work, `--amend` rewrites
  the last unpushed commit, `<rev>` prints an improved message without
  touching history.
- SKILLS.md registry and README (layout + skills table) updated for the
  new skill.

## v0.3.0 (2026-08-19)

- Kimi plugin support: new `kimi.plugin.json` manifest at the repo root
  (name / version / description / author / homepage / license / keywords /
  skills / interface) so the plugin can be installed via Kimi's `/plugins
  install` (zip or GitHub URL); Kimi publishes no marketplace listing, so no
  additional marketplace file.
- `new-version.sh` now syncs the version across all three manifests
  (`.zcode-plugin/plugin.json`, `kimi.plugin.json`, `marketplace.json`
  top-level and `plugins[0]`).
- `verify-release.sh` gained a Kimi manifest contract check: name must equal
  `xskills` and match `[a-z0-9][a-z0-9_-]{0,63}`, skills path must resolve to
  `skills`, required `interface` metadata must be present, and top-level keys
  must stay within the Kimi schema whitelist.
- Tests updated: t05 asserts the kimi marker sync after a `new-version.sh`
  bump; t04 adds a negative case for a Kimi contract violation.

## v0.2.0 (2026-08-13)

- Three new skills, localized from the local agent skills (all active,
  `Explicit-only:` descriptions, English-only content):
  - `x-code-review`: multi-axis code review (correctness/readability/
    architecture/security/performance) of uncommitted changes via the
    dedicated code-review subagent cluster (major + sub-N + merger +
    executor); full standards + report template in its GUIDE.md.
  - `x-grilling`: relentless one-question-at-a-time interview to stress-test
    a plan, decision, or idea until shared understanding.
  - `x-subagent-orchestration`: default-to-delegate rules for the Agent tool
    (bulk reading/search/tests/implementations to built-in Explore /
    general-purpose subagents).
- `x-skills` workbench enhanced: registry gained a `usage` column; the skill
  now lists name / type / description / usage per skill, and supports
  `x-skills --usage <name>` for one skill's invocation parameters.
- SKILLS.md registry and README updated for all five skills.

## v0.1.1 (2026-08-13)

- `x-code-clean` reclassified from passive to **active** (explicit invocation
  only): description now carries the `Explicit-only:` prefix; registry and
  README updated; t04 negative test now constructs a temporary passive skill
  in the sandbox to exercise the passive-with-prefix contract.

## v0.1.0 (2026-08-13)

- Initial release.
- Skill classification system: every skill strictly classified as passive
  (agent auto-triggers via description) or active (explicit invocation only),
  managed in a single registry file `SKILLS.md`; all skill names use the `x-`
  prefix; active skills carry the `Explicit-only:` description prefix template.
- `x-code-clean` (passive): review and clean up code comments (multi-language
  extraction via `extract_comments.py`) and code-style violations via the
  extensible checker registry (`checks.py` + `checks/`, first checker
  `no-inner-import`); report-then-confirm workflow.
- `x-skills` (active): workbench skill that lists the plugin's skills with a
  short description of each, read from the registry.
- Plugin + marketplace manifests (`.zcode-plugin/plugin.json`,
  `marketplace.json`), DEVELOPMENT.md contributor guide, verify-release gate
  and self-test regression suite.

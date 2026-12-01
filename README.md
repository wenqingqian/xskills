# xskills

A repository that manages personal [ZCode](https://z.ai) skills and packages them into a ZCode plugin for unified management. Every skill is strictly classified as **passive** (the agent auto-triggers it via the description) or **active** (explicit invocation only).

## Skill Classification

Every skill is registered in one file — [`SKILLS.md`](SKILLS.md) — with its name, type, and description:

| Type | Invocation | Description format | Desc budget |
| --- | --- | --- | --- |
| passive | Agent auto-triggers by judging the description | `x-<name>`: plain functional description | <= 1024 chars |
| active | User explicitly invokes by name or keyword; never auto-triggered | `x-<name>`: `Explicit-only:` prefix template + functional description | <= 256 chars |

`verify-release.sh` enforces both budgets: an active description is a routing
label (the prefix template alone costs 119 chars), a passive one is the text the
agent matches against, so only it gets the larger allowance.

All skill names start with the `x-` prefix.

## Directory Layout

```
xskills/
├── .zcode-plugin/
│   └── plugin.json       # Plugin manifest (name/description/version/author)
├── marketplace.json      # Marketplace manifest (version must match plugin.json)
├── kimi.plugin.json      # Kimi plugin manifest (name/version/skills/interface)
├── SKILLS.md             # Skill registry: one file classifying all skills (passive/active)
├── skills/
│   ├── x-better-commit/  # active — commit message title + body rules (draft / rewrite)
│   │   └── SKILL.md
│   ├── x-code-clean/     # active — comment/text cleanup (dual extraction + subagent fan-out, secrets included) + style + dead-code checkers (explicit invocation only)
│   │   ├── SKILL.md
│   │   ├── GUIDE.md
│   │   └── scripts/
│   │       ├── changed_lines.py
│   │       ├── checks.py
│   │       └── checks/   # checker registry (add a checker = 1 file + 1 registration line)
│   ├── x-code-review/    # active — multi-axis review via subagent cluster (SKILL.md + GUIDE.md)
│   ├── x-grilling/       # active — relentless plan/decision stress-test interview
│   ├── x-humanize-zh/    # active — Chinese de-AI pipeline: scan (fixed patterns + jargon hunt) → adjudicate (R1-R6) → rewrite → verify
│   │   ├── SKILL.md
│   │   ├── GUIDE.md
│   │   ├── scripts/      # scan_zh.py (fixed-pattern + structure stats; data in references/zh/)
│   │   └── references/zh/  # Chinese working data (pattern tables, checkpoints, examples) — the only CJK-exempt path
│   ├── x-skills/         # active — workbench: list this plugin's skills
│   │   └── SKILL.md
│   └── x-subagent-orchestration/  # active — default-to-delegate subagent rules
│       └── SKILL.md
├── DEVELOPMENT.md        # Contributor guide: classification / develop / verify / release
├── new-version.sh         # Dev tool: scaffold a version (bump markers + CHANGELOG skeleton)
├── verify-release.sh      # Dev tool: release gate [0]-[7]
├── self-test.sh           # Dev tool: regression suite runner
├── tests/                 # Regression scenarios (t01-t04, sandbox-isolated)
├── AGENTS.md             # Project working guide (AGENTSPACE entry notes)
├── CHANGELOG.md          # Release history per version
└── README.md
```

## Available Skills

| name | type | description | usage |
| --- | --- | --- | --- |
| x-better-commit | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "better commit"); never auto-triggered. Draft or rewrite a commit title+body from the staged diff or a commit, then commit or amend. | `x-better-commit`; `x-better-commit --amend`; `x-better-commit <rev>` |
| x-code-clean | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "comments"); never auto-triggered. Scan a scope (default: uncommitted) for comment residue, secrets, inner imports, unused Python defs; report first. | `x-code-clean [scope in natural language]` |
| x-code-review | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "review"); never auto-triggered. Five-axis review (correctness, readability, architecture, security, performance) of a diff; apply approved fixes. | `x-code-review`; `x-code-review --range <start>..HEAD` |
| x-grilling | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "grill me"); never auto-triggered. Interview the user relentlessly about a plan, decision or idea until shared understanding is reached. | `x-grilling <topic>` |
| x-humanize-zh | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "humanize"); never auto-triggered. Rewrite Chinese text to be human-written: scan, adjudicate, restructure, verify; jargon out, facts & certainty kept. | `x-humanize-zh [pasted text or files]` |
| x-skills | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "show skills"); never auto-triggered. List this plugin's skills with a one-line description each; --usage <name> shows one skill. | `x-skills`; `x-skills --usage <name>` |
| x-subagent-orchestration | active | Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "use subagents"); never auto-triggered. Default-to-delegate Agent rules: subagents absorb bulk reading, search, test logs; built-in agents only. | `x-subagent-orchestration` |

## Development Process

See [DEVELOPMENT.md](DEVELOPMENT.md) for the full process: skill classification
(passive/active), how to develop skills (structure, frontmatter, language policy),
how to verify (`verify-release.sh` gate + `self-test.sh` regression suite), and how
to release (version discipline, changelog, commit style).

## How to Register as a Plugin

### ZCode

1. Push this repository to its remote (`origin`).
2. Add the repository as a plugin marketplace in ZCode (the manifest lives at
   `marketplace.json`; the plugin itself is served from `./`).
3. Install the `xskills` plugin from that marketplace. Once registered, all skills
   under `skills/` can be invoked in sessions:
   - passive skills auto-trigger via their descriptions;
   - active skills (e.g. `x-skills`) run only when explicitly invoked.

### Kimi

Kimi publishes no marketplace listing; the plugin installs directly from the
manifest at the repo root (`kimi.plugin.json`). Install it locally via Kimi's
`/plugins` with a zip of this repository or its GitHub URL, then the skills
under `skills/` become invocable the same way (passive auto-trigger / active
explicit-only).

## Release History

| Version | Date | What changed |
| --- | --- | --- |
| v0.12.2 | 2026-12-01 | New description budget enforced by verify-release [5]: active <= 256 chars (routing label; the Explicit-only prefix template alone costs 119), passive <= 1024 (the auto-trigger match text), counted in code points not bytes; all seven active descs compressed 3980 -> 1708 chars (-57%), detail left in SKILL.md bodies; SKILLS.md and README.md descs made byte-identical to the frontmatter; new t13 |
| v0.12.1 | 2026-11-04 | x-humanize-zh description slimmed ~1,150 -> ~430 chars (SKILL.md frontmatter, SKILLS.md, README table): explicit-only skills need only invocation keywords + one identity line, pipeline detail loads with the skill; behavior unchanged |
| v0.12.0 | 2026-11-03 | New active skill x-humanize-zh: four-phase Chinese de-AI pipeline (scan -> adjudicate -> rewrite -> verify) fusing Humanizer-zh (fidelity-first hierarchy, 31 checkpoints, file protection) + stop-slop-zh (12 phrase classes, 15 structural fingerprints, rewrite moves, rubric as internal gate) + a new jargon capability (three-signal candidate hunt beyond fixed lists; R1-R6 context rules: legit-term keep / decoration replace / empty-claim flag never fabricate / register / consistency / protection; translationese rewrite table); new scan_zh.py (ASCII source, data-driven patterns, code masking, structure stats: tricolons, attributive chains, passive density, rhythm, heading echo); verify-release [2] gains a narrow CJK exemption for skills/*/references/zh/ (Chinese working data only - instructions and scripts stay ASCII), boundary asserted by t04; new t12 |
| v0.11.0 | 2026-09-08 | x-code-clean restatement delete taxonomy (②): code narration, signature restatement, level duplication (one canonical location per mechanism — definition site by default), assert/raise preambles, experiment souvenirs (keep the generalized failure mechanism, never the run's values), process/history narration (prototype/future/review/plan/iteration/exp), TOC docstrings, maintenance imperatives (real obligations become invariants or automated checks), dead/background cross-refs; tier ③ compress targets (public docstrings to purpose + non-obvious semantics, design notes to constraint + consequence, one macro example, provenance with real sync obligations only) |
| v0.10.1 | 2026-09-08 | x-code-clean fan-out concurrency cap: at most 5 subagents run at once (was uncapped); extra partitions queue and spawn as running ones finish — prevents unbounded subagent creation on large scopes |
| v0.10.0 | 2026-09-08 | x-code-clean secrets category (dual pass: new no-secrets checker with high-precision patterns over every non-binary text file + subagent sweep for unstructured secrets; comment/doc-line hits delete the whole line, code hits report-only, loopback/doc-range exemptions flagged not hidden, report must note git history is not scrubbed and live credentials need rotation); comment review returns to dual hard/soft — extract_comments.py restored as the coverage floor with a --lines-json flag consuming changed_lines.py output, subagent fan-out kept as the judgment half; checks.py widened from .py-only to all non-binary text files (PYTHON_ONLY per checker); assert-vs-example rule rewritten as the two-condition keep rule (pitfall note with hazard intrinsic to this code, or macro example above one experiment's scope; experiment results/data delete; assert-first unchanged); t02/t08/t09 restored + t10/t11 added (11 scenarios) |
| v0.9.0 | 2026-09-07 | x-code-clean comment review re-architected: script extraction (extract_comments.py, t01/t02/t08) replaced by parallel read-only subagent fan-out (5–10 text files each, self-contained template, all non-binary text files in scope incl. doc prose which is report-only); new changed_lines.py for range/working-tree line scoping (new t01); main-agent grep verification + session-context review; new ②-residue rules for date stamps (git blame is the database; license headers and live-obligation dates kept) and skill/session citations (strip attribution, keep real reasons) |
| v0.8.0 | 2026-09-05 | x-code-clean comment scope extended to Python descriptive strings: plain string literals bound to whitelisted doc names (help/description/doc/__doc__/epilog/usage/title/comment/note(s)/summary/about; e.g. argparse help=) are extracted as desc_string and classified by the same four tiers; functional strings (raise/print/log messages, prompts, UI values) always kept; every desc_string edit annotated "changes runtime output"; non-Python doc-bearing constructs checked in the read pass; t08 added |
| v0.7.0 | 2026-09-02 | x-code-clean no-inner-import exemption flags: legitimate inner imports (optional-dep try/except, lazy activation, test-local idioms, circular-import guards, heavy-deferral in CLI entries, TYPE_CHECKING) are downgraded to exemption candidates — reported with flags, never hidden, no hoist proposed; report groups violations vs exempted; GUIDE.md worked cases; t07 added |
| v0.6.0 | 2026-09-01 | x-better-commit hardening: zero-context reader principle, unconditionally mandatory type prefix (escape hatch removed), one-outcome titles with zero deliverable enumeration, no meta-narration, no post-hoc commit splitting |
| v0.5.0 | 2026-09-01 | x-code-clean rework: natural-language scope (invocation flags removed, default uncommitted changes), new comment rule for cross-file/cross-repo references (keep constraint/provenance, delete asides and dangling pointers), new Python-only dead-code checker with exemption flags, session-context review step; SKILL size budget raised to 150; t03 rewritten, t06 added |
| v0.4.0 | 2026-08-27 | New active skill x-better-commit: commit title rules + optional body rules with three modes (commit staged work, --amend last unpushed commit, improve any commit's message in place); registry and README updated |
| v0.3.0 | 2026-08-19 | Kimi plugin support: new kimi.plugin.json manifest (name/version/skills/interface); new-version.sh syncs all three manifests; verify gate gains the Kimi contract check; t05/t04 updated |
| v0.2.0 | 2026-08-13 | Three new active skills localized from local agent skills (x-code-review via subagent cluster, x-grilling, x-subagent-orchestration); x-skills workbench lists name/type/description/usage per skill with `--usage <name>` support; registry gained a usage column |
| v0.1.1 | 2026-08-13 | x-code-clean reclassified from passive to active (explicit invocation only, Explicit-only: description prefix); registry/README/t04 updated accordingly |
| v0.1.0 | 2026-08-13 | Initial release: skill classification system (passive/active, single registry file SKILLS.md), x-code-clean skill (comment cleanup + no-inner-import checker), x-skills workbench skill, plugin + marketplace manifests, verify-release gate + self-test suite |

## AGENTSPACE

Experiment and iteration state for this project is managed by `AGENTSPACE/` (NOT under git management; ignored by `.gitignore`). When the work involves experiments, code changes, project iterations, or status queries/changes, read `AGENTSPACE/AGENTS.md` first and follow its rules.

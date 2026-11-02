---
name: x-humanize-zh
description: Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords (e.g. "x-humanize-zh", "humanize the Chinese draft", "de-AI the text", "kill the AI flavor", "replace the jargon", "wash out the translationese"); never auto-triggered. Four-phase pipeline over pasted Chinese text or files: (1) mechanical scan - scripts/scan_zh.py matches fixed-pattern categories (opening boilerplate, eight-legged transitions, emphasis shells, internet-business jargon, degree fillers, vague quantifiers, nominalization, meta-commentary, golden-sentence endings, fake intimacy, value judgments, translationese, cliche metaphors) and computes structure stats (tricolons, attributive chains, passive density, monotone rhythm, heading echo), plus a semantic hunt for jargon candidates - uncommon, non-colloquial, or calqued words beyond the lists; (2) adjudication under a fidelity-first constraint hierarchy - facts, certainty, negation, scope, attribution preserved; genre gates for official/legal/academic writing; legitimate technical terms kept; decorative jargon replaced via context rules; empty claims flagged for the author, never fabricated; (3) rewrite - delete opening padding, concrete subjects, split tricolons, de-nominalize, cut golden endings, vary rhythm; (4) verify - fidelity checklist, residual rescan, internal quality gate. Delivers the final text by default; files are edited only after the user confirms the report.
---

# Humanize Chinese Text

This is an **active** skill: it runs only on explicit invocation; never
auto-trigger it. It rewrites Chinese text that reads machine-generated into
text that reads human-written - removing template flavor and jargon while
preserving exactly what the author claimed. It does NOT detect authorship,
does not guarantee passing AI detectors, and a passage with no problem
passes through unchanged.

## The constraint hierarchy (decides every conflict)

1. **Preserve information and certainty.** No new facts, numbers, names,
   dates, experiences, or sources; no lost independent information.
   Negation, comparison, scope, condition, time, completion state, and
   attribution survive verbatim in meaning. "Maybe" never becomes "sure";
   "planned" never becomes "done".
2. **Respect user scope and genre.** Polishing does not include
   summarizing, expanding, or re-arguing unless asked. Genre gates
   (GUIDE.md) restrict the rule set: official documents, legal text, and
   academic prose keep their formal register and structure; only lexical
   jargon and factual fidelity passes apply there.
3. **Match the author's voice.** With a sample, borrow sentence length,
   vocabulary, and punctuation habits - never the sample's facts or
   stances. Without one, keep the input's register.
4. **Only then, fix expression.** Patterns are clues, not verdicts. Every
   hit returns to its context: is it empty, repetitive, ambiguous, or
   off-register? No problem, no change.

## Inputs and delivery

- **Pasted text**: deliver the final rewrite directly; attach a short note
  only when something was flagged for the author. No hit lists, drafts, or
  self-scores unless the user asks for the report mode.
- **Files**: report first (file:line, original, category, replacement),
  edit only after the user confirms. Default edits prose only. Protected
  zones stay byte-identical: code blocks, inline code, commands, paths,
  URLs, link targets, explicit ids, YAML front matter, data. Headings,
  heading levels, and anchors are preserved by default; table data and
  list-item meaning and order are preserved.
- **Write-with-rules mode** (user asks to draft new Chinese text): the
  same rules apply as writing constraints instead of edit passes.
- Optional author sample adjusts voice only (hierarchy level 3).

## Phase 1 - Scan (mechanical, exhaustive)

Run the scanner; if python3 is unavailable, sweep the categories manually
from `references/zh/phrases.md` and say so in the report.

```
python3 scripts/scan_zh.py --files a.md b.txt     # or: --stdin
python3 scripts/scan_zh.py --list                 # decoded category table
```

- Fixed-pattern hits are the coverage **floor**: every hit is adjudicated,
  none skipped. Output is JSON: {file, line, category, match, context}.
- Structure stats (tricolon, attributive chain, passive density, monotone
  sentence/paragraph rhythm, heading echo) come back as threshold flags -
  values, not verdicts.
- Then the semantic **ceiling**: hunt jargon candidates beyond the lists
  by three signals (GUIDE.md): uncommon in daily speech, non-colloquial
  register, calqued from a foreign language. Record every candidate with
  its sentence.

## Phase 2 - Adjudicate (read GUIDE.md first)

Every hit gets one of four outcomes: **keep** (legitimate term, real
emphasis, genre-required), **replace** (word-level swap by context
rules), **delete** (padding with no independent information), **flag**
(claim is empty without specifics only the author has - mark it, never
invent filler). Jargon context rules digest:

- R1 legit-term test: used in its precise technical sense with real
  referents (a control-loop doc saying closed-loop; an ML paper saying
  alignment) -> keep.
- R2 decoration test: a plain word carries the same claim -> replace with
  the plain word (replacement table: references/zh/patterns.json and
  jargon.md).
- R3 empty-claim test: strip the jargon and nothing concrete remains ->
  flag for the author or delete as padding; never word-swap to disguise
  emptiness.
- R4 register match: the replacement fits the genre (colloquial for
  blogs; neutral for docs; formal registers keep formal equivalents).
- R5 consistency: one term, one replacement, document-wide (keep a
  session replacement map).
- R6 protection: jargon inside quotes, code, product names, and proper
  nouns is untouchable.

## Phase 3 - Rewrite (ordered structural moves)

1. Delete opening background padding ("era of X" openers).
2. Replace abstract subjects (era/technology/industry as actor) with the
   concrete actor the text supports - do not invent one (R3).
3. Split tricolon padding; merge fragmented echo sentences.
4. De-nominalize ("conduct optimization of" -> "optimize").
5. Cut golden-sentence endings and meta-commentary previews.
6. Break monotone rhythm only where it reads mechanical.

Genre-restricted sets per GUIDE.md; a move that would violate hierarchy
level 1 or 2 is not made.

## Phase 4 - Verify

- Fidelity checklist (GUIDE.md): every new concrete detail traceable to
  source; certainty, negation, scope, attribution intact; connectors
  still carry their original relation.
- Rescan the draft: fixed-list hits should be zero or individually
  justified keeps.
- Internal quality gate (five dimensions, GUIDE.md) decides whether
  another pass is needed - scores are working state, not deliverables.

## References (Chinese data, load per phase)

- `references/zh/patterns.json` - scanner data: categories, patterns,
  replacement hints.
- `references/zh/phrases.md` - the phrase blacklist, 12 classes.
- `references/zh/structures.md` - 15 structural fingerprints.
- `references/zh/checkpoints.md` - 31 edit checkpoints with keep
  boundaries; read before Phase 2 for a genre you have not handled.
- `references/zh/jargon.md` - jargon signals, context rules, replacement
  table, worked examples (the R1-R6 detail).
- `references/zh/scenarios.md` - before/after rewrites per genre.

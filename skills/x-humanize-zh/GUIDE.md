# x-humanize-zh Operating Guide

The judgment half of the skill. SKILL.md carries the pipeline and the
constraint hierarchy; this file carries how to decide. The Chinese source
material (pattern tables, checkpoints, worked examples) lives in
`references/zh/` - this guide stays English, the data stays Chinese, by
the repo's language policy.

Sources fused into this skill (both MIT):

- Humanizer-zh (wenqingqian) - the fidelity-first editor: constraint
  hierarchy, 31 checkpoints with keep boundaries, file protection,
  delivery contract. Its conservatism is the constitution here.
- stop-slop-zh (VincentOld) - the detection vocabulary: 12 phrase
  classes, 15 structural fingerprints, rewrite moves, quality rubric,
  genre caution list. Its aggressiveness is bounded by the constitution.
- New in this integration: the jargon pass - candidate detection beyond
  any fixed list, plus context-gated replacement (R1-R6 below).

The two sources disagree by design (one says "keep unless proven empty",
the other "delete unless proven load-bearing"). The hierarchy resolves
it: detection is cheap and exhaustive, deletion is earned per item.

## Genre matrix (Phase 0)

Determine the genre before scanning; it gates rule families:

| Genre | Lexical jargon + fidelity | Nominalization / padding | Structure moves (tricolons, endings, rhythm) |
| --- | --- | --- | --- |
| Blog / essay / comment / product copy | full | full | full |
| Tech docs / README / release notes | full | full | conservative (keep lists, steps, order) |
| Official documents / reports (gongwen style) | full | lexical only | off (structure is a format requirement) |
| Legal / contracts | lexical only, report-mostly | off | off (precision outranks style) |
| Academic abstracts / papers | full | lexical only | off (passive voice and abstraction are conventions) |
| Social-platform copy (xiaohongshu-style) | full | full | keep platform idioms; strip only the AI imitation layer |

"Lexpass only" means: replace decorative jargon and translationese,
preserve facts and certainty, do not restructure sentences or paragraphs.
When the genre is mixed, apply the stricter row to the formal part and
say so in the report.

## Jargon candidate detection (the semantic half of Phase 1)

The fixed lists (patterns.json, phrases.md) catch the known vocabulary.
The user-facing point of this skill is that AI jargon outruns any list,
so hunt candidates the scanner cannot know. A word or short phrase is a
candidate when any of these signals fires:

- **Uncommon**: absent from daily spoken Chinese - the word appears in
  decks and press releases, not in conversation. Test: would you say it
  out loud to a friend explaining the same thing?
- **Non-colloquial register**: bureaucratic or managerial frosting -
  sounds official while adding no information ("carry out", "grant",
  "regarding ... carry out"). Test: delete it; if the sentence keeps its
  meaning and its audience, it was frosting.
- **Calqued (translationese)**: a construction translated literally from
  English - "is designed to", "in the context of", "it is worth noting
  that", "so ... that", "has sparked heated discussion". Test: would a
  native writer unprompted produce this shape, or does it smell of a
  translated sentence?

Record every candidate with its sentence - candidates are questions for
Phase 2, not findings. Do not mass-flag common words; a candidate without
a reason is noise.

## Jargon adjudication (R1-R6, Phase 2 detail)

Adjudicate in this order; the first matching rule decides.

- **R1 legit-term test - keep.** The term is used in its precise
  technical sense and has real referents in this text: a control-theory
  doc saying closed-loop; an ML paper saying alignment; a data product
  doc saying granularity about actual data granularity. Ask: is the term
  doing terminological work, or wearing a suit? A term that survives R1
  in one paragraph can still fail R2 in another - context is per-use.
- **R2 decoration test - replace.** A plain word carries the same claim.
  Pick the shortest plain replacement that preserves the claim's scope
  and certainty, from the replacement table (references/zh/jargon.md;
  hints also ride in patterns.json). The table is defaults, context
  wins; prefer the author's own vocabulary elsewhere in the text.
- **R3 empty-claim test - flag or delete.** Strip the jargon and no
  concrete actor, action, or number remains ("empowers the team's
  growth"). Two legal exits: flag it for the author to fill with real
  specifics, or delete it as padding when the surrounding text carries
  the load. NEVER fabricate specifics to make the sentence feel
  concrete - that violates hierarchy level 1.
- **R4 register match.** The replacement must fit the genre: colloquial
  for blogs, neutral for docs, and formal registers get formal plain
  words, not slang. A replacement that jars is a wrong replacement.
- **R5 consistency map.** Keep a per-document replacement map (term ->
  replacement); one term, one replacement, everywhere. Apply the same
  map in verify's residual scan.
- **R6 protection zones.** Jargon inside direct quotes, code, commands,
  URLs, product names, established proper nouns, and the file
  protection zones from SKILL.md is untouchable. Report-only.

## Adjudicating the fixed categories (quick keep boundaries)

- Transitions ("first/second/third", "in summary"): delete only when
  they carry no ordering or summary load; a "first" that marks real
  sequence stays.
- Degree fillers and vague quantifiers: delete when meaning is
  unchanged; a "quite" that honestly scales a claim stays.
- Value judgments ("crucial", "significant"): keep only when followed by
  the concrete reason in the text; otherwise cut the judgment or flag
  for the author's specifics (R3).
- Golden endings and meta-commentary: near-always delete; keep only in
  genre-required closings (official documents) or actual quoted
  aphorisms.
- Cliche metaphors: replace with the direct statement; keep a metaphor
  only when it is doing real explanatory work this text needs.
- Fake intimacy: delete outside its home genre (community posts where
  the greeting is platform convention keep it - genre matrix).
- Tricolons: keep when each limb carries independent information (then
  usually vary the phrasing, not the content); split or cut when limbs
  dilute one point three ways.

When torn between replace and delete: if the underlying claim is real,
replace; if the claim is vapor, delete or flag. When torn between keep
and change: re-read hierarchy level 1-3; if they are silent, prefer the
author's existing text (change is earned, not default).

## Verify checklist (Phase 4)

- Every added concrete detail (number, name, date, scene) traceable to
  the source text or user material - otherwise withdraw it.
- Certainty, negation, scope, condition, time, completion, attribution
  unchanged; "may/alleged/exceeds/only/planned" carried in meaning.
- Lists and parallels: no lost items, no invented items, order preserved
  unless restructured with cause.
- Connectors still express the original sequence, causation,
  simultaneity, or contrast.
- Protected zones byte-identical; anchors and heading text intact.
- Rescan output: every remaining fixed-list hit is an itemized justified
  keep (R1 or genre requirement) - not an oversight.

## Internal quality gate

Five dimensions, 1-10 each (the rubric's definitions and anchors:
references/zh/scenarios.md and phrases.md's usage notes): directness
(no filler density), concreteness (names/numbers/actions/scenes),
rhythm variance, structure freedom (no eight-legged scaffold), and a
present human voice. Gate: below 35/50 triggers another rewrite pass;
35-42 a patch pass; 43+ ship. Score strictly; when unsure, score low.
The score is working state for pass-count decisions only - the delivery
contract (SKILL.md) forbids shipping scores or hit lists unless the user
asked for report mode.

## Pitfalls

- Over-deletion: the constitution outranks the blacklist. A clean,
  load-bearing sentence that happens to match a pattern is a keep, and
  the report says so.
- Fabrication by polish: rewriting "significantly improved" into "from
  4.2s to 0.8s" invents numbers. Flag for the author instead (R3).
- Register collapse: flattening a formal document to chat-speak, or
  slang-ing a paper. R4, always.
- Consistency drift: same jargon term replaced three ways in one file.
  R5.
- Score theater: rewriting to move a self-score while breaking fidelity.
  The checklist outranks the gate.
- Long inputs: over ~10k characters, process in sections sequentially
  (each section through all four phases with the same genre frame and
  replacement map) rather than one giant pass.

## Fallback when the scanner cannot run

Sweep manually by category from references/zh/phrases.md (search each
category's head terms), check the 15 structures from structures.md by
reading, and compute nothing - report that the mechanical floor was a
manual pass, so the user knows the coverage basis changed.

#!/usr/bin/env python3
"""scan_zh.py -- mechanical detection pass for x-humanize-zh (Phase 1).

Matches the fixed-pattern categories and computes structure statistics
over Chinese text. All pattern data (the Chinese vocabulary) lives in
../references/zh/patterns.json. This source file stays ASCII by the
repo language policy.

Usage:
  python3 scan_zh.py --files a.md b.txt
  python3 scan_zh.py --stdin
  python3 scan_zh.py --list            # print the decoded category table

Output: one JSON document on stdout:
  {"files": [{"file", "hits": [...], "structure": [...]}],
   "summary": {"total_hits", "by_category", "structure_flags"}}

Report tool only: exit 0 whether or not anything was found. Non-zero
(exit 2) only on usage/IO/data errors -- fail loudly, never silently
empty. Hits inside fenced code blocks or inline code spans are masked
out before matching (protection zones are never findings).
"""
import argparse
import json
import re
import sys
from pathlib import Path

PATTERNS_PATH = Path(__file__).resolve().parent.parent / "references" / "zh" / "patterns.json"

# CJK constants as escapes: source stays ASCII. The gate scans for literal
# CJK codepoints only. DE = "de5" (attributive particle), BEI = "bei4"
# (passive marker). Sentence/clause terminators are CJK punctuation.
DE = "\u7684"
BEI = "\u88ab"
SENT_END = "\u3002\uff01\uff1f!?;"
CLAUSE_SEP = "\uff0c\u3001,"
DE_CHAIN_RE = re.compile(r"(?:[\u4e00-\u9fff]{1,6}\u7684){3,}")
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
INLINE_CODE_RE = re.compile(r"`[^`]*`")


def fail(msg):
    print("scan_zh: error: %s" % msg, file=sys.stderr)
    sys.exit(2)


def load_patterns():
    try:
        raw = json.loads(PATTERNS_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail("pattern data not found: %s" % PATTERNS_PATH)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        fail("pattern data unreadable: %s (%s)" % (PATTERNS_PATH, exc))
    categories = []
    for cat in raw.get("categories", []):
        compiled = []
        for pat in cat.get("patterns", []):
            try:
                compiled.append(re.compile(pat))
            except re.error as exc:
                fail("bad regex in category %r: %s (%s)" % (cat.get("id"), pat, exc))
        categories.append({
            "id": cat.get("id", "?"),
            "severity": cat.get("severity", "med"),
            "recall": cat.get("recall", "recall"),
            "hint": cat.get("hint", ""),
            "patterns": compiled,
        })
    return categories, raw.get("structure", {})


def mask_line(line):
    """Blank out inline code spans so hits inside them are impossible."""
    return INLINE_CODE_RE.sub(lambda m: "\x00" * len(m.group(0)), line)


def mask_text(text):
    """Return (masked_lines, original_lines). Fenced code blocks blanked."""
    out, orig, in_fence = [], text.splitlines(), False
    for line in orig:
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            out.append("\x00" * len(line))
            continue
        out.append(("\x00" * len(line)) if in_fence else mask_line(line))
    return out, orig


def match_patterns(masked, orig, categories):
    hits = []
    for lineno, (mline, oline) in enumerate(zip(masked, orig), 1):
        if not CJK_RE.search(mline):
            continue
        for cat in categories:
            for rx in cat["patterns"]:
                for m in rx.finditer(mline):
                    col = m.start() + 1
                    ctx = oline[max(0, m.start() - 12):m.end() + 12]
                    hits.append({
                        "line": lineno, "col": col,
                        "category": cat["id"], "severity": cat["severity"],
                        "recall": cat["recall"], "hint": cat["hint"],
                        "match": oline[m.start():m.end()], "context": ctx,
                    })
    hits.sort(key=lambda h: (h["line"], h["col"]))
    return hits


def sentences_of(masked_lines):
    """Split masked text into (lineno, sentence) on sentence terminators."""
    sentences, buf, start = [], [], 1
    for lineno, line in enumerate(masked_lines, 1):
        for ch in line:
            if ch in SENT_END:
                text = "".join(buf).strip("\x00 \t")
                if CJK_RE.search(text):
                    sentences.append((start, text))
                buf, start = [], lineno
            else:
                if not buf:
                    start = lineno
                buf.append(ch)
    tail = "".join(buf).strip("\x00 \t")
    if CJK_RE.search(tail):
        sentences.append((start, tail))
    return [s for s in sentences if len(s[1]) >= 4]


def cv(values):
    if len(values) < 2:
        return None
    mean = sum(values) / len(values)
    if mean == 0:
        return None
    var = sum((v - mean) ** 2 for v in values) / (len(values) - 1)
    return (var ** 0.5) / mean


def structure_stats(masked, orig, cfg):
    flags = []
    # -- tricolon by clause shape (template regexes are normal categories) --
    for lineno, sent in sentences_of(masked):
        clauses = [c for c in re.split("[" + CLAUSE_SEP + "]", sent) if len(c) >= 2]
        if len(clauses) < 3:
            continue
        tails = {}
        heads = {}
        for c in clauses:
            tails[c[-2:]] = tails.get(c[-2:], 0) + 1
            heads[c[:2]] = heads.get(c[:2], 0) + 1
        if max(tails.values()) >= 3 or max(heads.values()) >= 3:
            flags.append({"check": "tricolon-shape", "line": lineno,
                          "match": sent[:40], "threshold": ">=3 same head/tail"})
    # -- long attributive chains --
    for lineno, mline in enumerate(masked, 1):
        for m in DE_CHAIN_RE.finditer(mline):
            if m.group(0).count(DE) >= int(cfg.get("de_chain_min", 3)):
                flags.append({"check": "de-chain", "line": lineno,
                              "match": m.group(0)[:40],
                              "threshold": cfg.get("de_chain_min", 3)})
    # -- passive marker density --
    prose = "".join(masked)
    cjk_len = sum(1 for ch in prose if "\u4e00" <= ch <= "\u9fff")
    if cjk_len >= 200:
        density = 1000.0 * prose.count(BEI) / cjk_len
        if density > float(cfg.get("bei_density_per_1000", 8.0)):
            flags.append({"check": "passive-density", "value": round(density, 1),
                          "threshold": cfg.get("bei_density_per_1000", 8.0)})
    # -- monotone sentence rhythm --
    sents = sentences_of(masked)
    if len(sents) >= int(cfg.get("min_sentences", 5)):
        stat = cv([len(s) for _, s in sents])
        if stat is not None and stat < float(cfg.get("sentence_monotony_cv", 0.35)):
            flags.append({"check": "sentence-monotone", "value": round(stat, 2),
                          "threshold": cfg.get("sentence_monotony_cv", 0.35),
                          "detail": "%d sentences" % len(sents)})
    # -- monotone paragraph lengths --
    paras = [p for p in re.split(r"\n\s*\n", "\n".join(masked)) if CJK_RE.search(p)]
    if len(paras) >= int(cfg.get("min_paragraphs", 4)):
        stat = cv([len(re.sub(r"\s", "", p)) for p in paras])
        if stat is not None and stat < float(cfg.get("paragraph_monotony_cv", 0.4)):
            flags.append({"check": "paragraph-monotone", "value": round(stat, 2),
                          "threshold": cfg.get("paragraph_monotony_cv", 0.4),
                          "detail": "%d paragraphs" % len(paras)})
    # -- first sentence repeats the heading --
    for lineno, line in enumerate(orig):
        if not line.lstrip().startswith("#"):
            continue
        title = line.lstrip("#").strip()
        norm_title = normalize(title)
        if len(norm_title) < 4:
            continue
        body = next_nonheading(orig, lineno + 1)
        if body is None:
            continue
        first = re.split("[" + SENT_END + "]", body)[0]
        if norm_title in normalize(first):
            flags.append({"check": "heading-echo", "line": lineno + 1,
                          "match": first[:40]})
    return flags


def normalize(s):
    return "".join(c for c in s if "\u4e00" <= c <= "\u9fff" or c.isalnum())


def next_nonheading(lines, start):
    for line in lines[start:]:
        st = line.strip()
        if not st or st.startswith("```"):
            continue
        if st.startswith("#"):
            return None
        return st
    return None


def scan_text(name, text, categories, cfg):
    masked, orig = mask_text(text)
    hits = match_patterns(masked, orig, categories)
    flags = structure_stats(masked, orig, cfg)
    return {"file": name, "hits": hits, "structure": flags}


def main():
    ap = argparse.ArgumentParser(add_help=True)
    ap.add_argument("--files", nargs="+")
    ap.add_argument("--stdin", action="store_true")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()

    categories, cfg = load_patterns()

    if args.list:
        for cat in categories:
            print("[%s] severity=%s recall=%s" % (cat["id"], cat["severity"], cat["recall"]))
            print("  hint: %s" % cat["hint"])
            for pat in cat["patterns"]:
                print("  %s" % pat.pattern)
        return

    texts = []
    if args.files:
        for path in args.files:
            try:
                texts.append((path, Path(path).read_text(encoding="utf-8")))
            except (OSError, UnicodeDecodeError) as exc:
                fail("cannot read %s: %s" % (path, exc))
    elif args.stdin:
        texts.append(("-", sys.stdin.read()))
    else:
        fail("nothing to scan: pass --files PATH... or --stdin (or --list)")

    results = [scan_text(name, text, categories, cfg) for name, text in texts]
    by_cat = {}
    for res in results:
        for h in res["hits"]:
            by_cat[h["category"]] = by_cat.get(h["category"], 0) + 1
    summary = {
        "files": len(results),
        "total_hits": sum(len(r["hits"]) for r in results),
        "by_category": dict(sorted(by_cat.items(), key=lambda kv: -kv[1])),
        "structure_flags": sum(len(r["structure"]) for r in results),
    }
    print(json.dumps({"files": results, "summary": summary}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()

#!/usr/bin/env bash
# t12: x-humanize-zh scanner -- pattern hits, code masking, structure flags,
# error contract. The Chinese sample text is generated via \u escapes so this
# test file itself stays ASCII (gate [2] scans tests/ too).
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
. ./lib.sh

SKILL="$REPO/skills/x-humanize-zh"
SCAN="$SKILL/scripts/scan_zh.py"
[ -f "$SCAN" ] || fail "scanner missing: $SCAN"

SB="$(build_sandbox t12)" || exit 1

# --- sample: opening boilerplate + nominalization + tricolon + de-chain,
# a fenced block whose only translationese lives inside it, and a heading
# echoed by the first sentence after it.
python3 - "$SB/sample.md" <<'EOF'
import sys
lines = [
    "\u5728\u5f53\u4eca\u4eba\u5de5\u667a\u80fd\u7684\u65f6\u4ee3\uff0c\u6211\u4eec\u5bf9\u7cfb\u7edf\u8fdb\u884c\u4e86\u4f18\u5316\u3002",
    "",
    "\u5199\u4f5c\u662f\u4e00\u79cd\u601d\u8003\uff0c\u662f\u4e00\u79cd\u8868\u8fbe\uff0c\u66f4\u662f\u4e00\u79cd\u4fee\u884c\u3002",
    "",
    "\u5341\u4ebf\u53c2\u6570\u7684\u5f00\u6e90\u5c0f\u6a21\u578b\u7684\u5fae\u8c03\u7684\u5b8c\u6574\u65b9\u6848\u662f\u53ef\u884c\u7684\u3002",
    "",
    "```",
    "\u88ab\u8bbe\u8ba1\u7528\u6765",
    "```",
    "",
    "# \u5bfc\u51fa\u9650\u5236",
    "",
    "\u672c\u8282\u4ecb\u7ecd\u5bfc\u51fa\u9650\u5236\u3002\u5355\u4e2a\u6587\u4ef6\u6700\u5927\u4e3a 10 MB\u3002",
]
open(sys.argv[1], "w", encoding="utf-8").write("\n".join(lines) + "\n")
EOF

# --- --list: exits 0, prints the decoded category table ---------------------
OUT="$(python3 "$SCAN" --list)" || fail "--list failed"
assert_output_contains "$OUT" "opening-boilerplate"
assert_output_contains "$OUT" "jargon-verb"
assert_output_contains "$OUT" "tricolon-template"

# --- scan the sample: expected categories hit, fenced text masked -----------
OUT="$(python3 "$SCAN" --files "$SB/sample.md")" || fail "scan failed"
python3 - "$OUT" <<'EOF'
import json, sys
doc = json.loads(sys.argv[1])
by_cat = doc["summary"]["by_category"]
for expect in ("opening-boilerplate", "nominalization", "tricolon-template"):
    assert expect in by_cat, "expected category hit: %s (got %s)" % (expect, by_cat)
# the only translationese shape lives inside the fenced block -> masked out
assert "translationese" not in by_cat, "fenced code leaked into hits: %s" % by_cat
checks = [f["check"] for f in doc["files"][0]["structure"]]
assert "de-chain" in checks, "expected de-chain flag (got %s)" % checks
assert "heading-echo" in checks, "expected heading-echo flag (got %s)" % checks
EOF

# --- clean text scans to zero hits -------------------------------------------
python3 - "$SB/clean.md" <<'EOF'
import sys
open(sys.argv[1], "w", encoding="utf-8").write(
    "\u5148\u4fdd\u5b58\u6587\u4ef6\uff0c\u518d\u5173\u95ed\u7a97\u53e3\u3002\u672a\u4fdd\u5b58\u7684\u4fee\u6539\u4f1a\u4e22\u5931\u3002\n")
EOF
OUT="$(python3 "$SCAN" --files "$SB/clean.md")" || fail "clean scan failed"
assert_output_not_contains "$OUT" '"category"'

# --- error contract: usage and IO errors exit 2 (fail loudly) ----------------
python3 "$SCAN" >/dev/null 2>&1 && fail "no args should exit non-zero"
python3 "$SCAN" --files "$SB/nope.md" >/dev/null 2>&1 && fail "missing file should exit non-zero"

rm -rf "$SB"
echo "PASS: t12"

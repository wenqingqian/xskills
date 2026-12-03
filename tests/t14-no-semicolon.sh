#!/usr/bin/env bash
# t14: no-semicolon checker — a semicolon in comment, docstring, or
#      descriptive-string text is a finding (rewrite signal); program-code
#      semicolons and functional strings stay silent; quoted code samples carry
#      the code-sample flag; the .ini comment marker is not a hit; markdown doc
#      prose is left to the soft pass (no findings).
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
. ./lib.sh

SB="$(build_sandbox t14)" || exit 1

cat > "$SB/code.py" <<'EOF'
"""Module; with a semicolon."""

import argparse

# First clause; second clause.
parser = argparse.ArgumentParser(description="run it")
parser.add_argument("--x", help="batch size; not dynamic")
print("runtime; not prose")
a = 1; b = 2
# run `foo(); bar()` here
# call foo(); bar() bare
# see notes (abridged); then stop.
EOF
cat > "$SB/notes.c" <<'EOF'
int x = 1;  // step one; then two
EOF
printf '; a marker; and prose\n' > "$SB/app.ini"
printf 'Body prose; with a semicolon.\n\n```\ncode();\n```\n' > "$SB/doc.md"
# fullwidth semicolon, generated from an escape so this file stays ASCII
python3 -c "open('$SB/wide.py', 'w', encoding='utf-8').write('# clause \uff1b next\n')"

OUT="$(python3 "$REPO/skills/x-code-clean/scripts/checks.py" \
  --files "$SB/code.py" "$SB/notes.c" "$SB/app.ini" "$SB/doc.md" "$SB/wide.py")" \
  || fail "checks.py exited nonzero"

assert_output_contains "$OUT" '"checker": "no-semicolon"'
assert_output_contains "$OUT" 'never keep the semicolon'

# Exact hit set: which lines carry a semicolon finding, how many hits, and
# whether the quoted-code flag fired. Anything extra (a code semicolon, the
# functional print string, the .md prose) fails the test. Line 12 is the
# narrow-flag control: a closing paren before a prose semicolon is not code.
python3 - "$OUT" <<'EOF' || fail "no-semicolon findings mismatch"
import json, sys

findings = json.loads(sys.argv[1])
got = sorted(
    (f["file"].rsplit("/", 1)[-1], f["line"], f["hits"], tuple(f["flags"]))
    for f in findings if f["checker"] == "no-semicolon"
)
want = [
    ("app.ini", 1, 1, ()),
    ("code.py", 1, 1, ()),
    ("code.py", 5, 1, ()),
    ("code.py", 7, 1, ()),
    ("code.py", 10, 1, ("code-sample",)),
    ("code.py", 11, 1, ("code-sample",)),
    ("code.py", 12, 1, ()),
    ("notes.c", 1, 1, ()),
    ("wide.py", 1, 1, ()),
]
if got != want:
    print("got:", got, file=sys.stderr)
    print("want:", want, file=sys.stderr)
    sys.exit(1)
EOF

rm -rf "$SB"
echo "PASS: t14"

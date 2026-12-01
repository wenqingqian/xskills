#!/usr/bin/env bash
# t13: description budget gate — an active desc (routing label, prefix template
#      eats ~half the room) must fit 256 chars; a passive desc (the text the
#      agent matches against) may use up to 1024.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
. ./lib.sh

SB="$(build_sandbox t13)" || exit 1
mkdir -p "$SB/repo"
(cd "$REPO" && tar -cf - \
  --exclude=.git --exclude=AGENTSPACE --exclude=__pycache__ --exclude='*.pyc' .) \
  | (cd "$SB/repo" && tar -xf -)

gate() { bash "$SB/repo/verify-release.sh" 2>&1; }

# set_desc <SKILL.md> <description>: rewrite the single-line frontmatter field
set_desc() {
  python3 - "$1" "$2" <<'EOF'
import re, sys
p, d = sys.argv[1], sys.argv[2]
txt = open(p, encoding="utf-8").read()
txt, n = re.subn(r'^description:.*$', lambda _: 'description: ' + d, txt, count=1, flags=re.M)
assert n == 1, "no description line in " + p
open(p, "w", encoding="utf-8").write(txt)
EOF
}

# --- positive: every shipped desc already fits its budget --------------------
OUT="$(gate)" || fail "pristine copy should pass:
$OUT"
assert_output_contains "$OUT" "[pass] release-ready"

PREFIX='Explicit-only: invoked ONLY when the user explicitly requests this skill by name or its keywords; never auto-triggered.'

# --- negative 1: an active desc over 256 chars fails -------------------------
set_desc "$SB/repo/skills/x-skills/SKILL.md" "$PREFIX $(python3 -c 'print("x"*200)')"
OUT="$(gate)" || true
assert_output_contains "$OUT" "[fail]"
assert_output_contains "$OUT" "x-skills: description"
assert_output_contains "$OUT" "> 256 (active budget)"
cp "$REPO/skills/x-skills/SKILL.md" "$SB/repo/skills/x-skills/SKILL.md"

# --- negative 2: the same 300-char desc passes when the type is passive ------
# no real passive skill exists in the plugin; build one in the sandbox copy and
# prove the larger allowance is type-driven, not length-driven.
DESC300="$(python3 -c 'print("p"*300)')"
mkdir -p "$SB/repo/skills/x-tmp-passive"
printf '%s\n' '---' 'name: x-tmp-passive' "description: $DESC300" '---' '' '# Tmp' \
  > "$SB/repo/skills/x-tmp-passive/SKILL.md"
printf '| x-tmp-passive | passive | %s |\n' "$DESC300" >> "$SB/repo/SKILLS.md"
OUT="$(gate)" || fail "passive desc of 300 chars should pass:
$OUT"
assert_output_contains "$OUT" "[pass] release-ready"

# --- negative 3: a passive desc over 1024 chars fails ------------------------
DESC1100="$(python3 -c 'print("p"*1100)')"
set_desc "$SB/repo/skills/x-tmp-passive/SKILL.md" "$DESC1100"
OUT="$(gate)" || true
assert_output_contains "$OUT" "[fail]"
assert_output_contains "$OUT" "x-tmp-passive: description"
assert_output_contains "$OUT" "> 1024 (passive budget)"

rm -rf "$SB"
echo "PASS: t13"

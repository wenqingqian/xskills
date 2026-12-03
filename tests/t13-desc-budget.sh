#!/usr/bin/env bash
# t13: description contract — active skills must carry the one unified stub
#      (byte-identical, no per-skill text), a passive desc (the text the agent
#      matches against) may use up to 1024 chars.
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

# --- positive: the shipped descriptors satisfy the contract ------------------
OUT="$(gate)" || fail "pristine copy should pass:
$OUT"
assert_output_contains "$OUT" "[pass] release-ready"

STUB='Active-invocation skill. Never auto-triggered, invoked only when the user names it. The skill body carries purpose and keywords.'

# --- negative 1: an active desc that drifts from the stub fails --------------
# the stub is one string for every active skill, so even appending a sentence is
# an issue (and a per-skill desc is exactly what the contract removes)
set_desc "$SB/repo/skills/x-skills/SKILL.md" "$STUB Extra routing text."
OUT="$(gate)" || true
assert_output_contains "$OUT" "[fail]"
assert_output_contains "$OUT" "x-skills: active skill description must be the unified active stub"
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

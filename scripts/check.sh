#!/usr/bin/env bash
# Pre-commit check for Swap's AI World. Run before every commit:  bash scripts/check.sh
# Checks every file git would commit (tracked + untracked, minus .gitignore):
#   1. no SVG files and no inline <svg> markup (raster only)
#   2. no absolute machine paths (/workspace, /home/<user>, /Users/<user>, C:\Users)
#   3. secret scan: sk_ keys, api_key / token literals, voice-id style UUIDs
#   4. no renders, VO or chunks (mp4/mov/wav/mp3, chunks/), nothing over 10 MB, repo payload under 40 MB
# Exit 1 on any FAIL. Prints file:line, never the secret itself.
set -uo pipefail
cd "$(dirname "$0")/.."
SELF="scripts/check.sh"
fail=0
mapfile -t FILES < <(git ls-files -co --exclude-standard | grep -v -x "$SELF" | while read -r f; do [ -f "$f" ] && echo "$f"; done)
TEXT=(); for f in "${FILES[@]}"; do grep -Iq . "$f" 2>/dev/null && TEXT+=("$f"); done
say() { printf '%-6s %s\n' "$1" "$2"; }
mask() { sed -E 's/(sk_[A-Za-z0-9]{3})[A-Za-z0-9_-]+/\1****/g; s/([0-9a-f]{8})-[0-9a-f-]{27}/\1-****/g' ; }

# 1. SVG
svgf=$(printf '%s\n' "${FILES[@]}" | grep -iE '\.svgz?$' || true)
svgi=$( [ ${#TEXT[@]} -gt 0 ] && grep -nI -i '<svg' "${TEXT[@]}" || true)
if [ -n "$svgf$svgi" ]; then say FAIL "SVG found (raster only):"; printf '%s\n%s\n' "$svgf" "$svgi" | sed '/^$/d;s/^/    /'; fail=1; else say PASS "no SVG files or inline <svg>"; fi

# 2. absolute paths
abs=$( [ ${#TEXT[@]} -gt 0 ] && grep -nIE '/workspace/|/home/[a-z]|/Users/[A-Za-z]|[A-Z]:\\Users' "${TEXT[@]}" || true)
if [ -n "$abs" ]; then say FAIL "absolute machine paths:"; echo "$abs" | cut -c1-160 | sed 's/^/    /'; fail=1; else say PASS "no absolute /workspace or home paths"; fi

# 3. secrets
sec=$( [ ${#TEXT[@]} -gt 0 ] && grep -nIE 'sk_[A-Za-z0-9_-]{12,}|(api[_-]?key|apikey|secret|token|password)["'"'"']?[[:space:]]*[:=][[:space:]]*["'"'"'][A-Za-z0-9_./+-]{12,}' "${TEXT[@]}" || true)
uuid=$( [ ${#TEXT[@]} -gt 0 ] && grep -nIE '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}' "${TEXT[@]}" || true)
if [ -n "$sec" ]; then say FAIL "possible secrets (masked):"; echo "$sec" | mask | cut -c1-160 | sed 's/^/    /'; fail=1; else say PASS "no sk_ / api_key / token literals"; fi
if [ -n "$uuid" ]; then say FAIL "UUIDs found (a Cartesia voice id must come from CARTESIA_VOICE_ID, never the repo):"; echo "$uuid" | mask | cut -c1-160 | sed 's/^/    /'; fail=1; else say PASS "no voice-id style UUIDs"; fi

# 4. heavy / forbidden files
heavy=$(printf '%s\n' "${FILES[@]}" | grep -iE '\.(mp4|mov|webm|wav|mp3|m4a|aac|flac)$|(^|/)chunks/|(^|/)vo/' || true)
if [ -n "$heavy" ]; then say FAIL "renders / VO / chunks must not be committed:"; echo "$heavy" | sed 's/^/    /'; fail=1; else say PASS "no MP4 / WAV / chunks / vo"; fi
big=$(for f in "${FILES[@]}"; do s=$(stat -c%s "$f"); [ "$s" -gt 10485760 ] && echo "$f $((s/1048576)) MB"; done)
if [ -n "$big" ]; then say FAIL "files over 10 MB:"; echo "$big" | sed 's/^/    /'; fail=1; else say PASS "no file over 10 MB"; fi
tot=0; for f in "${FILES[@]}"; do tot=$((tot + $(stat -c%s "$f"))); done
mb=$(awk "BEGIN{printf \"%.1f\", $tot/1048576}")
if [ "$tot" -gt 41943040 ]; then say FAIL "repo payload ${mb} MB (keep under 40 MB)"; fail=1; else say PASS "repo payload ${mb} MB in ${#FILES[@]} files (limit 40 MB)"; fi

[ $fail -eq 0 ] && echo "check.sh: ALL PASS" || echo "check.sh: FAIL"
exit $fail

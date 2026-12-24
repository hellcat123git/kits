#!/usr/bin/env bash
# Tests for scripts/kits: install, idempotency, local-edit detection, sync (update / keep-local /
# conflict), managed blocks, hook merge, uninstall. Runs offline in temp dirs.
# shellcheck disable=SC2034  # rc/out are read inside check() eval strings
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
pass=0 fail=0
ok()   { pass=$((pass+1)); echo "  ok   $1"; }
bad()  { fail=$((fail+1)); echo "  FAIL $1"; }
check(){ if eval "$2"; then ok "$1"; else bad "$1"; fi; }

# Work on a throwaway copy of the kits repo so we can simulate upstream changes.
W=$(mktemp -d); trap 'rm -rf "$W"' EXIT
cp -R "$ROOT" "$W/kits"; rm -rf "$W/kits/.git"
K="$W/kits/scripts/kits"
(cd "$W/kits" && git init -q && git add -A && git -c user.email=t@t -c user.name=t commit -qm base)
P="$W/proj"; mkdir -p "$P"; (cd "$P" && git init -q)
export KITS_CACHE="$W/cache" KITS_NO_CHECK=1

echo "install"
"$K" plan research --target "$P" > "$W/plan.txt"
check "plan writes nothing" '[ ! -e "$P/kits.lock" ] && [ ! -e "$P/.claude" ]'
check "plan lists skill files" 'grep -q "create .*\.claude/skills/tech-research/SKILL.md" "$W/plan.txt"'
"$K" install research --target "$P" --yes > /dev/null
check "lock written" '[ -f "$P/kits.lock" ]'
check "skill installed" '[ -f "$P/.claude/skills/tech-research/SKILL.md" ]'
check "scripts executable" '[ -x "$P/.claude/skills/github-scout/scripts/gh-scout.sh" ]'
check "agent installed" '[ -f "$P/.claude/agents/research-scout.md" ]'
check "AGENTS.md block" 'grep -q "kits:begin kit:research" "$P/AGENTS.md"'
check "CLAUDE.md imports AGENTS.md" 'grep -qx "@AGENTS.md" "$P/CLAUDE.md"'
check "hook merged" 'jq -e ".hooks.SessionStart[0].hooks[0].command | contains(\"check-update.sh\")" "$P/.claude/settings.json" >/dev/null'
check "gitignore line" 'grep -qx "research/cache/" "$P/.gitignore"'
check "no MCP without flag" '[ ! -e "$P/.mcp.json" ]'
check "status clean" '[ -z "$("$K" status --target "$P" | grep -E "modified|missing")" ]'

echo "idempotent re-install"
cp "$P/AGENTS.md" "$W/agents.before"
"$K" install research --target "$P" --yes > /dev/null
check "AGENTS.md unchanged" 'cmp -s "$P/AGENTS.md" "$W/agents.before"'
check "one hook only" '[ "$(jq "[.hooks.SessionStart[].hooks[]] | length" "$P/.claude/settings.json")" = 1 ]'

echo "existing user files are respected"
P2="$W/proj2"; mkdir -p "$P2/.claude/agents"; echo "# my CLAUDE" > "$P2/CLAUDE.md"
echo "mine" > "$P2/.claude/agents/research-scout.md"
echo '{"permissions":{"allow":["Bash(ls)"]}}' > "$P2/.claude/settings.json"
"$K" install research --target "$P2" --yes --with-mcp > "$W/p2.txt"
check "user agent file kept" '[ "$(cat "$P2/.claude/agents/research-scout.md")" = mine ]'
check "skip reported" 'grep -q "skip-exists" "$W/p2.txt"'
check "user CLAUDE.md kept + import added" 'grep -q "# my CLAUDE" "$P2/CLAUDE.md" && grep -qx "@AGENTS.md" "$P2/CLAUDE.md"'
check "settings permissions kept" 'jq -e ".permissions.allow[0]==\"Bash(ls)\"" "$P2/.claude/settings.json" >/dev/null'
check "mcp servers written" 'jq -e ".mcpServers.deepwiki.type==\"http\"" "$P2/.mcp.json" >/dev/null'

echo "local edit detection"
echo "local note" >> "$P/.claude/skills/github-scout/SKILL.md"
check "status shows modified" '"$K" status --target "$P" | grep -q "modified  .claude/skills/github-scout/SKILL.md"'

echo "sync after upstream change"
echo "upstream change" >> "$W/kits/kits/research/skills/tech-research/SKILL.md"       # user did not edit -> update
echo "upstream change" >> "$W/kits/kits/research/skills/github-scout/SKILL.md"        # user edited -> conflict
echo "new file" > "$W/kits/kits/research/skills/tech-research/references/new.md"     # -> create
echo 2026.12.1 > "$W/kits/VERSION"
(cd "$W/kits" && git add -A && git -c user.email=t@t -c user.name=t commit -qm up)
"$K" sync --target "$P" --dry-run > "$W/dry.txt"
check "dry-run lists update" 'grep -q "update .*tech-research/SKILL.md" "$W/dry.txt"'
check "dry-run lists conflict" 'grep -q "conflict .*github-scout/SKILL.md" "$W/dry.txt"'
check "dry-run lists create" 'grep -q "create .*references/new.md" "$W/dry.txt"'
check "dry-run changed nothing" '! grep -q "upstream change" "$P/.claude/skills/tech-research/SKILL.md"'
"$K" check --target "$P" --offline > /dev/null; rc=$?
check "check reports update (exit 10)" '[ $rc = 10 ]'
"$K" sync --target "$P" --yes > /dev/null
check "unedited file updated" 'grep -q "upstream change" "$P/.claude/skills/tech-research/SKILL.md"'
check "edited file kept" 'grep -q "local note" "$P/.claude/skills/github-scout/SKILL.md" && ! grep -q "upstream change" "$P/.claude/skills/github-scout/SKILL.md"'
check "new version beside it" 'grep -q "upstream change" "$P/.claude/skills/github-scout/SKILL.md.kits-new"'
check "new file created" '[ -f "$P/.claude/skills/tech-research/references/new.md" ]'
check "lock version bumped" 'jq -e ".source_version==\"2026.12.1\"" "$P/kits.lock" >/dev/null'
"$K" check --target "$P" --offline > /dev/null; rc=$?
check "check up to date (exit 0)" '[ $rc = 0 ]'

echo "sync with --merge (3-way)"
P3="$W/proj3"; mkdir -p "$P3"
"$K" install research --target "$P3" --yes --no-hook > /dev/null
sed -i '1a local-line' "$P3/.claude/agents/research-verifier.md"
echo "upstream-line" >> "$W/kits/kits/research/agents/research-verifier.md"; echo 2026.12.2 > "$W/kits/VERSION"
(cd "$W/kits" && git add -A && git -c user.email=t@t -c user.name=t commit -qm up2)
"$K" sync --target "$P3" --yes --merge > /dev/null
check "3-way merge keeps both edits" 'grep -q local-line "$P3/.claude/agents/research-verifier.md" && grep -q upstream-line "$P3/.claude/agents/research-verifier.md"'

echo "codex harness"
P4="$W/proj4"; mkdir -p "$P4"
"$K" install research --target "$P4" --harness codex --yes > /dev/null
check "codex skills dir" '[ -f "$P4/.agents/skills/tech-research/SKILL.md" ]'
check "no claude files for codex" '[ ! -e "$P4/.claude" ] && [ ! -e "$P4/CLAUDE.md" ]'

echo "uninstall"
"$K" uninstall research --target "$P" --yes > /dev/null
check "unedited files removed" '[ ! -e "$P/.claude/skills/tech-research/SKILL.md" ]'
check "edited file kept" '[ -f "$P/.claude/skills/github-scout/SKILL.md" ]'
check "block removed" '! grep -q "kits:begin kit:research" "$P/AGENTS.md"'
check "hook removed" '! grep -q check-update "$P/.claude/settings.json"'
check "lock removed" '[ ! -e "$P/kits.lock" ]'
"$K" uninstall research --target "$P2" --yes > /dev/null
check "mcp entries removed" '! jq -e ".mcpServers.deepwiki" "$P2/.mcp.json" >/dev/null 2>&1'
check "user agent survives uninstall" '[ "$(cat "$P2/.claude/agents/research-scout.md")" = mine ]'

echo "check-update hook"
P5="$W/proj5"; mkdir -p "$P5"
"$K" install research --target "$P5" --yes > /dev/null
out=$(cd "$P5" && KITS_NO_CHECK=1 CLAUDE_PROJECT_DIR="$P5" bash .kits/check-update.sh)
check "hook silent when disabled" '[ -z "$out" ]'
mkdir -p "$P5/.kits"; printf '2099.1.0' > "$P5/.kits/.last-check"
out=$(cd "$P5" && KITS_NO_CHECK=0 CLAUDE_PROJECT_DIR="$P5" bash .kits/check-update.sh)
check "hook announces newer release" 'echo "$out" | grep -q "update available"'

echo "learning kit"
P6="$W/proj6"; mkdir -p "$P6"; (cd "$P6" && git init -q)
"$K" install learning --target "$P6" --yes > /dev/null
check "tutor skill installed" '[ -f "$P6/.claude/skills/tutor/SKILL.md" ] && [ -x "$P6/.claude/skills/tutor/scripts/review.sh" ]'
check "output style installed" '[ -f "$P6/.claude/output-styles/tutor.md" ]'
check "quiz-maker agent installed" '[ -f "$P6/.claude/agents/quiz-maker.md" ]'
check "learner data gitignored" 'grep -qx "learning/" "$P6/.gitignore"'
check "AGENTS.md learning block" 'grep -q "kits:begin kit:learning" "$P6/AGENTS.md"'
mkdir -p "$P6/learning/cards"
printf 'a::b\nc:::d\n\nmulti\n?\nline answer\n' > "$P6/learning/cards/t.md"
out=$(cd "$P6" && LEARN_NO_FSRS=1 .claude/skills/tutor/scripts/review.sh sync)
check "review sync finds 4 cards" 'echo "$out" | jq -e ".added == 4" >/dev/null'
id=$(cd "$P6" && LEARN_NO_FSRS=1 .claude/skills/tutor/scripts/review.sh due | jq -r ".[0].id")
out=$(cd "$P6" && LEARN_NO_FSRS=1 .claude/skills/tutor/scripts/review.sh rate "$id" good)
check "rating schedules the card later" 'echo "$out" | jq -e ".next_due > \"$(date -u +%Y-%m-%dT%H)\"" >/dev/null'
out=$(cd "$P6" && LEARN_NO_FSRS=1 .claude/skills/tutor/scripts/review.sh stats)
check "stats: 3 due after one rating" 'echo "$out" | jq -e ".due_now == 3" >/dev/null'
(cd "$P6" && LEARN_NO_FSRS=1 .claude/skills/tutor/scripts/review.sh export-anki >/dev/null)
printf 'What is `xs[::2]`?::every other item\n' > "$P6/learning/cards/code.md"
out=$(cd "$P6" && LEARN_NO_FSRS=1 .claude/skills/tutor/scripts/review.sh due --limit 50)
check "'::' inside backticks is not a separator" 'echo "$out" | jq -e "map(select(.back == \"every other item\")) | length == 1" >/dev/null'
rm "$P6/learning/cards/code.md"
check "anki export has headers + 4 rows" '[ "$(grep -c . "$P6/learning/anki-export.tsv")" = 8 ]'
mkdir -p "$W/proj7"; (cd "$W/proj7" && git init -q)
"$K" install learning --target "$W/proj7" --harness codex --yes > /dev/null
check "codex harness: skill in .agents/skills, no output style" '[ -f "$W/proj7/.agents/skills/tutor/SKILL.md" ] && [ ! -e "$W/proj7/.claude/output-styles/tutor.md" ]'

echo "content kit"
P8="$W/proj8"; mkdir -p "$P8"; (cd "$P8" && git init -q)
"$K" install learning --target "$P8" --yes > /dev/null
"$K" install content --target "$P8" --yes > /dev/null
check "content skills installed" '[ -f "$P8/.claude/skills/write/SKILL.md" ] && [ -f "$P8/.claude/skills/voice/scripts/voice_stats.py" ] && [ -f "$P8/.claude/skills/humanizer/LICENSE.txt" ]'
check "content agents installed next to learning agents" '[ -f "$P8/.claude/agents/editor.md" ] && [ -f "$P8/.claude/agents/claim-checker.md" ] && [ -f "$P8/.claude/agents/fact-checker.md" ]'
check "both AGENTS.md blocks present" 'grep -q "kits:begin kit:content" "$P8/AGENTS.md" && grep -q "kits:begin kit:learning" "$P8/AGENTS.md"'
check "writing samples gitignored" 'grep -qx "content/samples/" "$P8/.gitignore"'
printf "one\n---\n%0300d\n" 0 > "$W/thread.md"
out=$(python3 "$P8/.claude/skills/write/scripts/count.py" "$W/thread.md" --channel x); rc=$?
check "count.py flags an over-limit X post" '[ $rc = 1 ] && echo "$out" | grep -q "OVER"'
mkdir -p "$W/vs"; for i in 1 2 3; do printf "Short one. Then a longer sentence that explains the idea in more words.\n\nI think so. You too?\n" > "$W/vs/s$i.md"; done
out=$(cd "$W" && python3 "$P8/.claude/skills/voice/scripts/voice_stats.py" profile vs/s1.md vs/s2.md vs/s3.md --out vs/p.json)
check "voice profile marks low confidence" 'echo "$out" | jq -e ".confidence | startswith(\"low\")" >/dev/null'

echo "shorts kit"
P9="$W/proj9"; mkdir -p "$P9"; (cd "$P9" && git init -q)
"$K" install shorts --target "$P9" --yes > /dev/null
S9="$P9/.claude/skills/shorts-director"
check "shorts skill + runtime installed" '[ -f "$S9/SKILL.md" ] && [ -f "$S9/runtime/director.js" ] && [ -f "$S9/styles/night-vector.json" ]'
check "shorts agents installed" '[ -f "$P9/.claude/agents/shorts-critic.md" ] && [ -f "$P9/.claude/agents/shorts-fact-checker.md" ]'
check "shorts secrets gitignored" 'grep -qx ".shorts-secrets/" "$P9/.gitignore"'
check "shorts scripts executable" '[ -x "$S9/scripts/new.sh" ] && [ -x "$S9/scripts/snap.sh" ]'
(cd "$P9" && bash "$S9/scripts/new.sh" demo --no-install > /dev/null)
check "new.sh scaffolds a project" '[ -f "$P9/shorts/demo/index.html" ] && [ -f "$P9/shorts/demo/runtime/director.js" ] && grep -q "\"hyperframes\": \"0.10.68\"" "$P9/shorts/demo/package.json"'
check "sfx + beds generated (stereo)" '[ -f "$P9/shorts/demo/audio/sfx/dive.wav" ] && [ -f "$P9/shorts/demo/audio/sfx/amb-wind.wav" ] && [ "$(python3 -c "import wave,sys;print(wave.open(sys.argv[1]).getnchannels())" "$P9/shorts/demo/audio/sfx/whoosh.wav")" = 2 ]'
cp "$S9/examples/cold-battery/storyboard.json" "$W/sb.json"
check "example storyboard lints clean" 'python3 "$S9/scripts/storyboard_lint.py" "$W/sb.json" > /dev/null'
python3 - "$W/sb.json" <<'PY'
import json,sys; p=sys.argv[1]; d=json.load(open(p))
for b in d["beats"]: b["persists"]=[]; b["state_before"]=b["state_after"]="card-%d" % b["n"]
json.dump(d,open(p,"w"))
PY
check "slideshow storyboard (new stage every beat) fails lint" '! python3 "$S9/scripts/storyboard_lint.py" "$W/sb.json" > /dev/null 2>&1'

echo; echo "kits CLI: $pass passed, $fail failed"
[ "$fail" = 0 ]

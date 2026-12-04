#!/bin/sh
# One trading cycle (audit finding 1). Run from cron under `flock -n` (see
# crontab.txt). Codex gets an explicit workspace-write sandbox with network
# off for the model's own commands and only memory/ writable. The Telegram
# summary is sent from here, after Codex has exited, so the model never needs
# network access.
# The flags below match Codex CLI docs at the time of writing; check them
# against `codex exec --help` for your version (not verified here).
set -u
cd "$(dirname "$0")/.."
SUMMARY=memory/cycle-summary.txt
rm -f "$SUMMARY"
# -C memory: the model's workspace (its only writable folder) is memory/.
codex exec --model gpt-6-astra \
  -C "$(pwd)/memory" \
  --sandbox workspace-write \
  -c sandbox_workspace_write.network_access=false \
  "$(cat prompts/cycle.md)"
status=$?
if [ -s "$SUMMARY" ]; then
  node scripts/telegram-alert.js "$(head -c 3500 "$SUMMARY")"
else
  node scripts/telegram-alert.js "Trading cycle ended (codex exit $status) without writing $SUMMARY."
fi
exit "$status"

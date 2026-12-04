#!/bin/sh
# Starts the risk gate with settings the model can't edit (audit finding 1).
#
# Install this folder somewhere the Codex user can't write (e.g. /opt/risk-gate,
# owned by root) and launch it as the dedicated gate user, e.g. from Codex's
# MCP config:  command = "sudo", args = ["-n", "-u", "riskgate", "/opt/risk-gate/bin/start-gate.sh"]
#
# Reads two files (paths fixed here on purpose, not taken from the environment):
#   /etc/risk-gate/gate.env         root-owned, 0644: RISK_GATE_HALT_FILE,
#                                   RISK_GATE_AUDIT_LOG, RISK_GATE_LOCK_FILE, BYBIT_TESTNET
#   /etc/risk-gate/credentials.env  owned by the gate user, 0400: BYBIT_API_KEY, BYBIT_API_SECRET
# Both are plain KEY=value lines (no spaces around "=", no quotes needed).
set -eu
GATE_DIR=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
set -a
. /etc/risk-gate/gate.env
. /etc/risk-gate/credentials.env
set +a
exec node "$GATE_DIR/dist/index.js"

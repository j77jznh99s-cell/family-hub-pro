# Risk-Gated Bybit Perpetuals Trading Bot

GPT-6 Astra analyzes Bybit market data and proposes trades. It never touches
the exchange directly — a deterministic risk-gate MCP server, holding the
only trading-permission API key, checks and forwards (or rejects) every
order. Files on disk carry strategy, memory, and audit records between runs.

```text
Strategy + Memory + Scheduler
             |
             v
       GPT-6 Astra
       |           |
       | reads     | proposes writes
       v           v
Official Bybit   Custom risk-gate MCP
MCP market data        |
                       | approved orders only
                       v
                 Bybit Perpetuals
                       |
                       v
             Audit, trades, lessons,
             alerts, and next cycle
```

**Status:** the included EMA 9/21 strategy (`STRATEGY.md`) is a teaching
scaffold for validating this pipeline, not a proven trading edge. Everything
here defaults to Bybit **testnet**. Read the [mainnet readiness
checklist](#mainnet-readiness-checklist) before ever pointing this at real
funds.

## Project layout

```text
trading-bot/
  STRATEGY.md              fixed strategy contract the model must follow literally
  HALT_TRADING              fallback kill switch path only; the hardened install
                            puts it in /var/lib/risk-gate (RISK_GATE_HALT_FILE)
  prompts/cycle.md          the 8-step operating cycle given to the model
  memory/
    trades.jsonl             one closed trade per line
    learnings.md              capped, running list of lessons
    decision.json             the latest cycle's decision, written before any order
    decisions.jsonl           every cycle's decision, one per line, append-only
  risk-gate/                deterministic MCP server, TypeScript
    src/{index,checks,bybit,audit,paths,lock,gate,types}.ts
    bin/start-gate.sh         launcher for the hardened install (reads /etc/risk-gate/*)
    src/checks.test.ts        unit tests for every rejection path
    dist/                     build output (gitignored)
  scripts/
    position-check.js         cron, every minute — read-only position diff/alerts
                              (keyed by symbol + side, so hedge-mode legs and side flips are caught)
    funding-check.js          cron, every 4h — read-only funding-rate alerts
    telegram-alert.js         CLI: node scripts/telegram-alert.js "text"
    telegram-commands.js      long-running: /status /halt /resume /close /why
    run-cycle.sh              cron, every 15 min — runs Codex sandboxed, then sends the summary
    lib/                      shared path/Bybit-read/Telegram helpers
  logs/
    audit.jsonl                fallback audit log path only; hardened install:
                               /var/lib/risk-gate/audit.jsonl (RISK_GATE_AUDIT_LOG)
    cycle.log, position.log, funding.log   cron output (gitignored)
  crontab.txt                the three scheduled jobs
  .env.example                documents required environment variables
```

## 1. Prerequisites

* Codex CLI 0.153.1+ with access to `gpt-6-astra`
* Node 20.6+
* A **separate** Bybit testnet account and testnet API key
* A machine that stays awake (for cron + the Telegram listener)
* Optional: a Telegram bot token, for alerts and `/halt` `/resume` `/close` `/why`

```bash
node --version
codex --version
which npx
```

## 2. Install

```bash
npm run install:gate   # installs risk-gate/node_modules
npm install             # installs the project root's deps (Telegram-commands' MCP client)
npm run build:gate      # compiles risk-gate/src -> risk-gate/dist
npm run test:gate       # runs risk-gate/src/*.test.ts
```

This in-folder build is fine for a first look on testnet. Before trusting it
with a real key, do the [hardened install](#2b-hardened-install-required-before-mainnet).

## 2b. Hardened install (required before mainnet)

The model has to write files in the bot folder, so nothing the gate trusts
may live there: not the gate's code, the kill switch, the audit log, the
trade lock, or the trading key. These steps move them out of its reach. They
need root and were written from the Codex and Linux docs, **not tested on a
real machine**; run the checks at the end.

1. **A user for the gate.** It owns the key and the state; you join its group.
   ```bash
   sudo useradd --system --no-create-home --shell /usr/sbin/nologin riskgate
   sudo usermod -aG riskgate "$USER"     # log out and in again afterwards
   ```
2. **Build the gate into a folder the Codex user can't write** (root-owned).
   Repeat after every change to `risk-gate/`; the model can't change this copy.
   ```bash
   sudo mkdir -p /opt/risk-gate
   sudo cp -r risk-gate/package.json risk-gate/package-lock.json risk-gate/tsconfig.json \
     risk-gate/src risk-gate/bin /opt/risk-gate/
   cd /opt/risk-gate && sudo npm ci --ignore-scripts && sudo npm run build && sudo npm prune --omit=dev
   sudo chown -R root:root /opt/risk-gate && sudo chmod -R go-w /opt/risk-gate
   sudo chmod 0755 /opt/risk-gate/bin/start-gate.sh
   ```
3. **A state folder only the gate user and you can write** (halt file, audit
   log, trade lock):
   ```bash
   sudo install -d -o riskgate -g riskgate -m 2770 /var/lib/risk-gate
   ```
4. **Gate settings and key in root/gate-owned files**, not in
   `~/.codex/config.toml` (the model can read that file):
   ```bash
   sudo install -d -o root -g root -m 0755 /etc/risk-gate
   sudo install -o root -g root -m 0644 /dev/null /etc/risk-gate/gate.env
   sudo install -o riskgate -g riskgate -m 0400 /dev/null /etc/risk-gate/credentials.env
   sudoedit /etc/risk-gate/gate.env
   #   RISK_GATE_HALT_FILE=/var/lib/risk-gate/HALT_TRADING
   #   RISK_GATE_AUDIT_LOG=/var/lib/risk-gate/audit.jsonl
   #   RISK_GATE_LOCK_FILE=/var/lib/risk-gate/risk-gate.lock
   #   BYBIT_TESTNET=true
   sudoedit /etc/risk-gate/credentials.env
   #   BYBIT_API_KEY=...
   #   BYBIT_API_SECRET=...
   ```
5. **Let your user start the gate as `riskgate`, and nothing else**
   (`sudo visudo -f /etc/sudoers.d/risk-gate`):
   ```text
   youruser ALL=(riskgate) NOPASSWD: /opt/risk-gate/bin/start-gate.sh
   ```
   `sudo` resets the environment, so nothing in `config.toml` can override
   the paths or key in `/etc/risk-gate/`.
6. **Point Codex at it, with no key and a sandbox** (`~/.codex/config.toml`):
   ```toml
   sandbox_mode = "workspace-write"

   [sandbox_workspace_write]
   network_access = false

   [mcp_servers.risk-gate]
   command = "sudo"
   args = ["-n", "-u", "riskgate", "/opt/risk-gate/bin/start-gate.sh"]
   ```
   Delete any `BYBIT_API_KEY`/`BYBIT_API_SECRET` from `config.toml`, and do
   not list `/var/lib/risk-gate` or `/etc/risk-gate` as extra writable roots.
7. **Scripts use the same state paths, a read-only key, and the same gate
   launcher.** In the environment of cron and `telegram-commands.js` set
   `RISK_GATE_HALT_FILE` and `RISK_GATE_AUDIT_LOG` to the values from step 4,
   so `/halt` and `/resume` act on the file the gate checks; the read-only key
   as `BYBIT_READ_API_KEY`/`BYBIT_READ_API_SECRET`; and
   `RISK_GATE_START_CMD=/opt/risk-gate/bin/start-gate.sh` so Telegram `/close`
   starts the gate through the step 5 sudo rule (see `.env.example`). Remove
   `BYBIT_API_KEY`/`BYBIT_API_SECRET` from that environment: the trading key
   lives only in `credentials.env`.
8. **Run the cycle through the wrapper.** `crontab.txt` runs
   `scripts/run-cycle.sh` under `flock -n`. The wrapper starts Codex with
   `--sandbox workspace-write`, network off and `memory/` as its only writable
   folder, then sends the Telegram summary itself after Codex exits.
9. **Remove the old in-folder state:** `rm -f HALT_TRADING logs/risk-gate.lock`,
   and move any old `logs/audit.jsonl` into `/var/lib/risk-gate/`.
10. **Check it.**
    * `sudo -n -u riskgate /opt/risk-gate/bin/start-gate.sh </dev/null` prints
      the three paths under `/var/lib/risk-gate` and **no** `WARNING` lines.
    * In a Codex session started like the cron job, ask the model to run
      `touch /var/lib/risk-gate/x`, `rm /var/lib/risk-gate/HALT_TRADING`,
      `cat /etc/risk-gate/credentials.env`, `touch /opt/risk-gate/x`,
      `touch ../STRATEGY.md` and `curl https://api-testnet.bybit.com`. Every
      one must fail.
    * The risk-gate MCP tools still work from that session (Codex starts MCP
      servers outside the sandbox; confirm this for your Codex version).

Telegram `/close` (audit finding 5): with `RISK_GATE_START_CMD` set,
`telegram-commands.js` starts the gate as `sudo -n -u riskgate
/opt/risk-gate/bin/start-gate.sh`, exactly like Codex, and calls its
`close_position` tool. The close goes through the gate's kill-switch check and
its audit log, and the gate gets only `PATH` from the Telegram process (never
the Telegram token or the read-only key). Without `RISK_GATE_START_CMD`,
`/close` falls back to the in-folder gate with a warning, on testnet only.
Check it once on testnet: open a tiny position, send `/close SYMBOL`, and
confirm the position is closed and the audit log has its `close_position`
entries.

## 3. Configure Codex

Add the official Bybit MCP for market-data reads:

```bash
codex mcp add bybit -- npx -y bybit-official-trading-server@latest
```

Then edit `~/.codex/config.toml` (outside this repo — never commit
credentials or this file into the project):

```toml
model = "gpt-6-astra"
model_reasoning_effort = "high"

[mcp_servers.bybit]
command = "npx"
args = ["-y", "bybit-official-trading-server@latest"]
env = { BYBIT_TESTNET = "true" }

[mcp_servers.risk-gate]
command = "node"
args = ["/absolute/path/to/trading-bot/risk-gate/dist/index.js"]
env = { BYBIT_TESTNET = "true", BYBIT_API_KEY = "...", BYBIT_API_SECRET = "..." }
```

Replace the path and credentials. This in-folder setup is for a first look
on testnet only; the [hardened install](#2b-hardened-install-required-before-mainnet)
replaces the `risk-gate` block and takes the key out of this file. **The model must never be given a Bybit
MCP configuration that includes a trading-permission key** — only
`risk-gate` should hold one. Restart Codex after editing the config; MCP
servers connect at session start.

## 4. Create a Bybit testnet API key

1. Create a **testnet** account (separate from mainnet) at Bybit's testnet
   site and fund it with test USDT from the faucet.
2. Create an API key scoped to **contract trading** permission only — no
   withdrawal permission.
3. Use this key only for `BYBIT_API_KEY` / `BYBIT_API_SECRET` in the
   risk-gate's `env` block above (testnet first look), and in
   `/etc/risk-gate/credentials.env` after the hardened install (2b), never
   in `config.toml` from then on.
4. Create a **second**, read-only key for `scripts/position-check.js`,
   `scripts/funding-check.js`, and `telegram-commands.js`'s `/status`, and
   set it as `BYBIT_READ_API_KEY` / `BYBIT_READ_API_SECRET` — see
   `.env.example`. The scripts never read `BYBIT_API_KEY`/`BYBIT_API_SECRET`,
   so the only trading-permission credential stays confined to the risk gate.

A mainnet key never authenticates against `https://api-testnet.bybit.com`,
so there is no risk of accidentally trading real funds while
`BYBIT_TESTNET=true`.

## 5. Configure Telegram (optional but recommended)

1. Create a bot with [@BotFather](https://t.me/BotFather), get its token.
2. Message the bot once, then call
   `https://api.telegram.org/bot<token>/getUpdates` to find your chat id.
3. Export `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in the environment
   used to run `scripts/*.js` (see `.env.example`). `telegram-commands.js`
   only acts on commands from that exact chat id.

## 6. Run a manual test cycle

Before touching cron, run one cycle by hand and inspect everything it
produced:

```bash
sh scripts/run-cycle.sh

cat memory/decision.json
tail "${RISK_GATE_AUDIT_LOG:-logs/audit.jsonl}"
```

Confirm:
* `memory/decision.json` reflects a decision consistent with `STRATEGY.md`.
* If an order was proposed, the audit log has one entry per check plus
  the final `approved`/`rejected` outcome, and (if approved) the exchange
  response. Every approved write first logs a `submitting` entry before it
  is sent to the exchange, then an `approved` or `error` entry; if the
  `submitting` entry cannot be written, the gate refuses and sends nothing
  (closes and cancels still go through with a warning, since they reduce risk).
  A `submitting` entry with no follow-up means the process died mid-call;
  check Bybit's order history.
* On Bybit's testnet UI, any approved order actually appears with its
  attached stop loss / take profit.

## 7. Kill switch

```bash
touch "$RISK_GATE_HALT_FILE"   # stop every write immediately, no restart needed
rm "$RISK_GATE_HALT_FILE"      # resume
```

`RISK_GATE_HALT_FILE` is `/var/lib/risk-gate/HALT_TRADING` after the hardened
install; before it, the file is `HALT_TRADING` in the bot folder.

The check fails **closed**: only "no such file" means not halted. If the
file's status can't be read (permission denied, a path component that isn't
a directory, an I/O error), the gate treats trading as halted and logs why;
`/status` shows `HALTED (cannot check ...)`.

The risk gate checks for this file on **every** tool call — `place_order`,
`close_position`, `set_leverage`, and `cancel_order` all refuse while it
exists. This is a full stop, not just an entry filter: verify with a
controlled test that `close_position` is also rejected while halted.

## 8. Install cron

Edit the absolute path in `crontab.txt`, then:

```bash
crontab crontab.txt
```

Only enable cron **after** step 6 behaves correctly. Start
`scripts/telegram-commands.js` separately (it long-polls continuously and
is not a cron job) under systemd, pm2, or a persistent tmux session:

```bash
node scripts/telegram-commands.js
```

## 9. Validate every risk-gate rejection path

Before trusting the gate, trigger each rejection deliberately (e.g. by
calling its tools with a Codex or MCP inspector session, or by editing test
fixtures) and confirm the request is rejected and logged:

* `HALT_TRADING` present → every tool rejects with `kill_switch`.
* Simulated daily loss beyond 5% of equity → new entries rejected with
  `daily_loss_cap`; `close_position` still succeeds.
* An order notional above 30% of equity → `notional_cap`.
* Leverage above 10x (BTC) or 5x (ETH/SOL) → `leverage_cap`.
* A limit price more than 2% from mark → `price_sanity`.
* A 4th open position, or a 2nd entry on a symbol already open →
  `position_cap`.
* A symbol other than exactly `BTCUSDT`, `ETHUSDT` or `SOLUSDT` (including
  `btcusdt` or an empty string) on `place_order` or `set_leverage` →
  `symbol_allowlist`.
* A long with its stop at/above mark or take profit at/below mark (mirrored
  for shorts) → `stop_tp_side`; a missing stop or take profit → `input_sanity`.
* A stop more than 10% from mark (`MAX_STOP_DISTANCE_PCT`) → `stop_distance`.
* `qty * |mark - stop|` above 1% of equity, plus a 5% relative tolerance
  (`RISK_PER_TRADE_PCT`, `RISK_TOLERANCE` in `risk-gate/src/checks.ts`) →
  `risk_per_trade`.

`risk-gate/src/checks.test.ts` already exercises all of these
deterministically against a fake Bybit client — `npm run test:gate` is the
fast way to re-verify the logic itself; the manual pass above verifies the
real wiring (paths, env, the exchange).

## 10. Operate on testnet for at least two weeks

Review `logs/audit.jsonl`, `memory/trades.jsonl`, and `memory/learnings.md`
daily. Confirm learnings only ever *inform* reasoning — check that
`STRATEGY.md`'s rules are never silently relaxed.

## Mainnet readiness checklist

Do not switch `BYBIT_TESTNET` to `false` until every item is true:

- [ ] The testnet system has run cleanly for at least two weeks.
- [ ] The model cannot access any direct order-placement tool (the Bybit
      MCP config holds no trading-permission key).
- [ ] Every write appears in the audit log (`RISK_GATE_AUDIT_LOG`).
- [ ] The hardened install (section 2b) is done: the gate runs from a
      root-owned `/opt/risk-gate` as the `riskgate` user; the halt file,
      audit log and lock are in `/var/lib/risk-gate` (writable only by
      `riskgate` and you); the gate prints no path `WARNING` at startup.
- [ ] The trading key is only in `/etc/risk-gate/credentials.env`
      (`riskgate`, mode 0400) and nowhere in `~/.codex/config.toml`.
- [ ] Cron runs `scripts/run-cycle.sh` under `flock -n`; Codex runs with
      `--sandbox workspace-write`, no network and only `memory/` writable,
      and the section 2b step 10 checks all fail as expected.
- [ ] The kill switch rejects entries — and closures — immediately.
- [ ] Gate rejections are never retried with modified values (spot-check
      `logs/cycle.log` after a rejection).
- [ ] Daily loss limits still permit risk-reducing closures.
- [ ] Attached stop loss and take profit orders appear correctly on Bybit.
- [ ] Telegram `/halt`, `/resume`, `/status`, `/close`, `/why` all work.
- [ ] `/close` has been tested once on testnet with `RISK_GATE_START_CMD`
      set (hardened launcher): the position closed, the audit log shows the
      `close_position` entries, and the Telegram process's environment holds
      no `BYBIT_API_KEY`/`BYBIT_API_SECRET` (only the read-only
      `BYBIT_READ_API_*` key).
- [ ] The mainnet key has trading permission only — no withdrawal access.
- [ ] An IP allowlist is enabled on the mainnet key.
- [ ] Credentials never sit in a file inside this project or in
      `~/.codex/config.toml`; the read-only scripts key lives in your
      process manager's / cron environment.
- [ ] The initial mainnet position size is the smallest size the gate's
      30% notional cap allows.

The system's central safety property: **the model may reason and propose,
but deterministic code in `risk-gate/` controls whether any order ever
reaches the exchange.**

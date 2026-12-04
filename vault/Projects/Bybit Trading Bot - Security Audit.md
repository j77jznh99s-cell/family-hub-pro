---
tags: [project, trading, security, audit]
updated: 2026-12-04
---
# Bybit Trading Bot: Security Audit (2026-12-04)

Back to [[Bybit Trading Bot]].

**What was reviewed:** branch `claude/bybit-trading-bot-risk-gate-r7apfr` at `3531d09` (clean checkout `wt-bybit/`):
`risk-gate/src/*.ts`, `scripts/*.js`, `scripts/lib/*.js`, `prompts/cycle.md`, `README.md`, `STRATEGY.md`, `crontab.txt`,
`.env.example`, both `package.json` and lockfiles. One reviewer, source-first, plus local unit tests and two small
local proof-of-concept tests against a fake exchange client. No exchange or Telegram calls were made, no `.env` was read,
and nothing in the checkout was changed. **This is a single-pass, partial review, not a complete audit.**

**Overall:** the gate's own logic is careful: it fails closed on bad data, writes the audit entry before sending, and only
calls allow-listed endpoints. The serious risks are **around** the gate. The model can reach the gate's files, the kill
switch and possibly a second Bybit tool set. Inside the gate, the checks have a race condition and they don't validate
the stop loss.

## Findings (ranked)

### 1. HIGH: The model can edit the gate, delete the kill switch and rewrite the audit log
- **Where:** `crontab.txt:7` (`cd /path/to/trading-bot && codex exec ...`), `prompts/cycle.md:12-16,28-30`
  (the model must write `memory/` and run `node scripts/...`), `risk-gate/src/paths.ts:14-16` (`HALT_TRADING` and `logs/` live in
  the bot folder), `README.md:107-109` (Codex launches `risk-gate/dist/index.js` from inside that folder).
- **Problem:** the cycle only works if Codex has write access to its working folder, the bot folder. That folder also holds
  the kill switch (`HALT_TRADING`), the gate's compiled code (`risk-gate/dist/`, git-ignored, so changes don't show in
  `git status`), `logs/audit.jsonl` and `STRATEGY.md`. Codex's workspace sandbox normally lets the model read the whole
  disk, including `~/.codex/config.toml`, where the README tells you to put the **trading** key.
- **Failure scenario:** a cycle goes wrong (a hallucination, a bad "lesson", or text injected through tool data). The
  model runs `rm HALT_TRADING`, or edits `risk-gate/dist/checks.js` to raise `NOTIONAL_CAP_PCT`. Codex starts a fresh
  gate process every session, so the next cycle runs the edited code. Every check the gate makes is then advisory. If
  the sandbox also allows network access (step 8 needs it to reach Telegram), the model can read the trading key from
  `config.toml` and call Bybit directly.
- **Fix:** move everything the gate trusts out of the model's reach:
  1. Install the gate from a folder the Codex user can't write (for example, owned by root or another user, such as `/opt/risk-gate`).
  2. Put the halt file and the audit log in a folder that only the gate's user and the owner can write. Pass their paths in the gate's env block, not as paths relative to the bot folder.
  3. Keep the trading key in a file only the gate's user can read, not in `~/.codex/config.toml`.
  4. Start Codex with an explicit `--sandbox workspace-write` and no network. Let only `memory/` be writable, and send the Telegram summary from a wrapper script after Codex exits.
- **Status:** confirmed from source that these files sit inside the folder Codex must write to. The real sandbox and
  network settings are in the owner's `~/.codex/config.toml`, which isn't in the repo, so the read and network parts
  are **not verified**.

### 2. HIGH (depends on configuration): A second, unpinned "trading server" MCP is given to the model
- **Where:** `README.md:88-104` (`npx -y bybit-official-trading-server@latest`, no key in its env),
  `prompts/cycle.md:5-8` (the cycle calls `getPositionInfo` and `getWalletBalance`, which are private account endpoints
  that need an API key), `README.md:121-128` (the only key you're told to create is the trading key; a read-only key is
  "optional").
- **Problem:** as documented, step 2 of the cycle can't work without a key on the `bybit` MCP. The quickest fix an owner
  would reach for is to paste in the key they already have, which is the trading key. A server with "trading" in its
  name very likely also offers order tools. Nothing in the repo stops the model from calling them, which would skip the
  gate completely. Separately, `@latest` with `-y` downloads and runs whatever version is newest at the start of
  **every** session (every 15 minutes), with any key it has been given and next to the model's files. The package
  name, and whether it really comes from Bybit, are unverified.
- **Failure scenario:** the owner adds the trading key so `getWalletBalance` works. The model, or a bad release of the
  package, then places or changes orders directly. No gate check runs and nothing is written to `audit.jsonl`.
- **Fix (pick one):**
  - (a) Preferred: add read-only tools to the **risk gate** (`get_positions`, `get_wallet_balance`; the endpoints are
    already allow-listed). Change `cycle.md` to use them, and give the `bybit` MCP no key, or remove it.
  - (b) If you keep it: pin an exact version that is installed locally and recorded in a lockfile (no `npx @latest`),
    give it a separate **read-only** key, and use Codex's per-server tool allow-list, if your Codex version has one,
    to expose only read tools.
  - Either way, make "the model has no order tool" a step on the mainnet checklist.
- **Status:** the contradiction between the docs and the prompt is confirmed from source. The package's tool list and
  where it comes from were **not checked** (no network).

### 3. MEDIUM: Two orders sent at the same time can both pass the position and notional caps
- **Where:** `risk-gate/src/gate.ts:272-323` (no lock between check and submit), `risk-gate/src/checks.ts:144-147`
  (`openPositions()` is read at check time). The MCP SDK handles requests concurrently: `protocol.js` `_onrequest`
  doesn't wait for one request to finish before starting the next.
- **Failure scenario:** the model makes two `place_order` calls in parallel, or two cycles overlap (a cycle that runs
  longer than 15 minutes starts a second gate process). Both calls read the same open positions, both pass, and both
  are sent. You end up with two entries on one symbol, or four positions instead of three, and notional exposure above
  the 30% single-entry design.
- **Evidence:** a local test (`/tmp/claude-0/s/421974511809/scratchpad/bybit-copy/risk-gate/poc/race.test.ts`, temporary, not committed) ran two
  concurrent `runGated(place_order)` calls against a fake client. Both were approved and `submitted === 2` for the same
  symbol.
- **Fix:** make check plus submit one step per account.
  - Wrap the `place_order` and `set_leverage` calls to `runGated` in an in-process async mutex.
  - Also take an exclusive cross-process lock file (`fs.openSync(lock, "wx")` with stale-lock handling, or `flock`)
    so separate gate processes can't interleave.
  - In `crontab.txt`, run the cycle through `flock -n` so cycles can't overlap.
  - Add a regression test like the one above.

### 4. MEDIUM: The model's order numbers are only checked for "positive"
- **Where:** `risk-gate/src/index.ts:35-39` (`symbol: z.string()`, `stop`/`take_profit` only `.positive()`),
  `risk-gate/src/checks.ts:63-161` (no stop or take-profit check, no symbol list), `STRATEGY.md:8-10,25,30-34`
  (only 3 pairs; stop at 1.5x ATR; 1% risk per trade).
- **Failure scenarios (all approved by `checkOrder` in a local test):**
  - A BTC long with `stop: 0.0001`. The position effectively has no stop loss, and the loss can grow up to the full
    notional (up to 30% of equity per position, 90% across three). The daily loss cap only blocks *new* entries.
  - A long with the stop above the mark price, or the take profit below it. The gate passes it, so it is up to Bybit
    to reject it (unverified).
  - `PEPEUSDT`, or any other linear symbol. The gate approves it with the default 5x cap, although the strategy only
    trades 3 pairs.
  - `btcusdt` while a `BTCUSDT` position is open. `alreadyOpenOnSymbol` compares case-sensitively and passes. If Bybit
    treats symbol case as equivalent (unverified), the one-position-per-symbol rule is bypassed.
  - `symbol: ""` is accepted, and `parseMarkPrice`/`parseLeverage` (`bybit.ts:168-189`) take `list[0]` without
    checking that the row's symbol matches.
- **Fix:** in the gate, not the prompt:
  - Use `symbol: z.enum(["BTCUSDT","ETHUSDT","SOLUSDT"])`, or an exact allow-list in `checkOrder`.
  - Require the stop below the mark for longs and above it for shorts, and the take profit on the opposite side.
  - Require `qty * |mark - stop| <= 0.01 * equity` (the strategy's 1% risk, with a small tolerance) and a maximum stop
    distance.
  - Check `row.symbol === symbol` in the parsers.
  - Add a test for each new rejection.

### 5. MEDIUM: Telegram `/close` needs the trading key inside the always-running Telegram process
- **Where:** `scripts/telegram-commands.js:37-42` (starts the gate with `env: process.env`), `scripts/lib/bybit.js:12-18`
  and `risk-gate/src/bybit.ts:19-29` (both read the **same** `BYBIT_API_KEY`/`BYBIT_API_SECRET` names),
  `.env.example:6-18`, `telegram-commands.js:6-10` (comment claims "only needs a read-only key").
- **Failure scenario:**
  - If you set it up as documented (read-only key in the scripts' environment), `/close` starts the gate with the
    read-only key and fails with a permission error just when you need it in an emergency.
  - If `/close` works, the trading key is sitting in a long-running, network-facing process. The gate subprocess also
    inherits the Telegram token and everything else in that environment. That breaks the promise that only the gate
    holds the trading key.
- **Fix:**
  - Give the two keys different variable names (for example `BYBIT_READ_API_KEY` for `scripts/`, and the gate reads
    its key from a file only the gate user can read).
  - Pass an explicit allow-listed `env` to `StdioClientTransport`, not `process.env`.
  - Test `/close` once on testnet.

### 6. LOW: Telegram commands are authorized by chat id only
- **Where:** `scripts/lib/telegram.js:49-53`, `scripts/telegram-commands.js:119-140`.
- **Failure scenarios:**
  - If `TELEGRAM_CHAT_ID` is ever a group, every member can `/resume` (lift the kill switch) or `/close`.
  - Commands carry no time check. Telegram keeps undelivered updates for about 24 hours, so a `/resume` sent while the
    listener was down runs when it restarts. That can undo a halt you set by hand on the server in the meantime.
- **Fix:**
  - Also require `update.message.from.id` to be on an allow-list of user ids, and reject anything that isn't a private
    chat (`chat.type !== "private"`).
  - Ignore commands whose `message.date` is older than about 2 minutes, and say so in the reply.

### 7. LOW / OWNER DECISION: In an emergency, closing a position means lifting the kill switch first
- **Where:** `risk-gate/src/checks.ts:166-180`, `scripts/telegram-commands.js:79-94`, `README.md:175-178`.
- **Problem:** `HALT_TRADING` blocks closes on purpose (a full stop). To flatten a position from your phone you must
  `/resume`, and that also lets the next 15-minute cron cycle open new trades. This is a reliability gap, not a bypass.
- **Option (owner's call; does not loosen any entry check):** add a separate entries-only halt. Or let `/close` set a
  one-shot, time-limited close-only allowance file that the gate honours only for `close_position`. Or pause the cron
  cycle first: `/halt` could also write a flag that a `flock` wrapper in `crontab.txt` checks.

### 8. LOW (needs validation): `cancel_order` is treated as risk-reducing but could remove a stop loss
- **Where:** `risk-gate/src/index.ts:125-149` (`riskReducing: true`, kill switch only, still goes ahead if the audit
  write fails).
- **Scenario:** if Bybit shows the attached stop loss as a cancellable conditional order with its own `orderId`, the
  model can cancel it and leave the position unprotected, and the gate treats that as safe.
- **Fix:** before cancelling, look up the order (`/v5/order/realtime` would need adding to the allow-list as GET) and
  refuse to cancel stop-loss or take-profit orders while the position is open. Or drop `riskReducing` for cancels.
- **To validate:** on testnet, place an entry with an attached stop loss, list open orders, and check whether the stop
  appears with an `orderId` that `/v5/order/cancel` accepts.

### 9. INFORMATIONAL: The kill switch fails open if the halt file can't be checked
- **Where:** `risk-gate/src/checks.ts:21-23`. `fs.existsSync` returns `false` on permission or other errors, which
  means "not halted".
- **Fix:** use `fs.statSync`. Treat `ENOENT` as not halted and **any other error as halted**.

## Checked and found fine
- **No path around the gate inside the gate's own code:** all four write tools go through `runGated`. `signedRequest`
  refuses anything not on `ALLOWED_ENDPOINTS` before it reads the credentials. Nothing under `/v5/asset/` is allowed
  (no withdrawals or transfers).
- **No order path in the scripts:** `scripts/lib/bybit.js` only does signed GETs, and `/close` goes through the gate.
- **Fails closed on bad data:** blank, missing or NaN exchange fields throw. The input checks reject 0, NaN and
  Infinity, and a failed check never reaches the exchange.
- **Audit log:** the "submitting" entry is written before every write, entries are linked by `attempt_id`, and
  "outcome unknown" is reported for timeouts. Entries contain request parameters and exchange responses only, never
  headers or keys.
- **Secrets:** no key is logged. Error messages carry the HTTP status, the response body and the exchange's error
  message, not the request headers. The Telegram token appears only in the request URL, which isn't logged.
  `.gitignore` covers `.env`/`.env.*`, and there is no `.env` file in the checkout (it wasn't opened).
- **Kill switch:** the gate and the scripts resolve the same `HALT_TRADING` path, it is checked on every write tool,
  and it is git-ignored so it can't be committed on or off.
- **Telegram:** commands from any chat other than the configured one are ignored, and the README's setup (message the
  bot once) gives a private chat.
- **Dependencies:** both lockfiles are present, every package resolves from `registry.npmjs.org` with an integrity hash,
  and `@modelcontextprotocol/sdk` is at 1.32.1 (past the advisory fixed earlier). `npm ci --ignore-scripts`
  installed cleanly.
- **Tests (Node 22, run in a scratch copy):** gate 99/99 and scripts 49/49 pass.

## Could not verify
- The owner's real Codex sandbox, approval and network settings, and what is in `~/.codex/config.toml` (findings 1 and 2).
- The `bybit-official-trading-server` package: who publishes it, which tools it offers, and whether it is really Bybit's.
- Bybit's handling of lowercase symbols, wrong-side stop loss or take profit, and cancelling attached stop losses
  (findings 4 and 8).
- Whether Codex actually sends parallel MCP tool calls. The gate's race is real either way, and overlapping cron
  cycles are a second trigger.
- `npm audit` (not run; it needs network access to the registry). Nothing has run against a real testnet account.

## Suggested next tasks
- [ ] **app-engineer:** findings 3 and 4 in `risk-gate/` (lock, symbol allow-list, stop/take-profit side and 1% risk check), with tests. These add checks and don't loosen any.
- [ ] **app-engineer:** add read-only tools to the gate and drop the model's need for a second Bybit key (finding 2a).
- [ ] **app-engineer:** separate env var names and an explicit subprocess env for `/close`; Telegram `from.id` and freshness checks (findings 5 and 6).
- [ ] **owner:** decide on the deployment layout for finding 1 (separate user or folder for the gate, halt file and audit log) and on a close-only option for finding 7.
- [ ] **owner:** confirm what is in `~/.codex/config.toml`: sandbox mode, network, and whether the `bybit` MCP has any key.

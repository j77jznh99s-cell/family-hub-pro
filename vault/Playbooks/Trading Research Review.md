---
tags: [playbook, automation, trading]
updated: 2026-12-13
---
# Trading Research Review (daily, its own section)

Owner's rule (2026-12-04): **daily reviews, and every strategy is backtested before it's shown to him.**
Runs every day at about **7:10 am Eastern** in its own worker session (see "Daily trading research review" in
the scheduled tasks), before the [[Hourly Workflow]] morning summary (7:45), which links to it.

**Research only.** Never place, change or close an order, never touch the [[Bybit Trading Bot]] risk gate,
its config, or any exchange key. Never change `STRATEGY.md`: a failing strategy is *reported*, the owner decides.

## Tools
- Skill `finance-research-stack` (`.claude/skills/finance-research-stack/`): the playbooks
  `technical-analysis`, `risk-assessment`, `thesis-review` in `references/tradingagents/skills/`.
- Backtester: `python3 .claude/skills/finance-research-stack/scripts/backtest.py run --all` (stdlib only,
  tests: `python3 -m unittest test_backtest` in that folder). Data: public Binance spot bars
  (`data-api.binance.vision`), because Bybit's API is geo-blocked from the cloud. The session must run in the
  environment **"family-hub-pro (market data)"**, which allows that host.

## Each daily run (keep it under ~15 minutes)
1. `git checkout main && git pull`. Read this note and the top entry of [[Trading Review]].
2. **Market check (BTC, ETH, SOL, 4h and 1d):** follow the `technical-analysis` playbook with the backtester's
   bars as data: trend (price vs 50/200 EMA), momentum (RSI), volatility (ATR %), key levels. Then a short
   `risk-assessment`: what would hurt the bot's current rules this week. Every figure sourced; inferences marked.
3. **Backtest gate (mandatory):** run `backtest.py run --all --days 730 --interval 4h --json`.
   - The bot's live rule (`ema_9_21`, from `STRATEGY.md`) is always tested and reported, pass or fail.
   - **Every run tests exactly one NEW idea** (owner, 2026-12-13): take the top unchecked item in "Idea backlog"
     below (or a better one you can justify), add it as a function in `STRATEGIES` with a unit test, run the tests,
     tick it in the backlog with its result. Skip only if the backtest itself can't run (say why).
     It is shown to the owner **only if it passes the gate**: ≥30 trades, avg ≥ +0.05R after fees and
     slippage, profit factor ≥ 1.1, max drawdown ≤ 15R, and not losing in the newest 30% of the data.
   - Ideas that fail go in one line under "Tested, not shown". Never tune parameters run after run until
     something passes (that's curve-fitting); one parameter set per idea, and say how many were tried.
4. **Write** today's entry at the top of `vault/Memory/Trading Review.md`:
   Market (3 lines) · Bot's rule backtest (one line + PASS/FAIL) · Ideas that passed (table) · Tested, not shown ·
   Caveats (spot data, no funding modelled, past ≠ future). Keep it phone-friendly, ~20 lines.
5. Push to `main` (`git pull --rebase` first). Notify **only** if the bot's live rule flips PASS↔FAIL or a new
   idea passes: one PushNotification under 200 characters. Otherwise stay quiet; the morning summary links it.

## Known limits (say them in every entry)
- Spot prices stand in for Bybit perps; funding and the bot's funding filter are not modelled.
- Fills at the next bar's open; a bar touching both stop and target counts as the stop.
- A backtest pass is evidence, not proof. Anything going live still needs testnet first and the owner's OK.

## Idea backlog (one per run, top first; tick with PASS/FAIL and date)
Original, simple, one parameter set each. Add new ideas at the bottom when you think of them.
- [ ] `trend_pullback`: price above 1d 200 EMA, 4h pulls back to the 21 EMA and closes back above it; 1.5 ATR stop, 2R target
- [ ] `squeeze_breakout`: 4h ATR at a 60-bar low, then a close outside the 20-bar range; 1.5 ATR stop, 3R target
- [ ] `ema_9_21_daily`: the bot's rule on 1d bars instead of 4h (same stops), to see if the timeframe is the problem
- [ ] `ema_9_21_no_short`: the bot's rule, longs only
- [ ] `donchian_55`: 55-bar breakout, 2 ATR stop, 20-bar opposite channel exit (classic slow trend follow)
- [ ] `rsi_revert_1h`: `rsi_revert` on 1h bars, for more trades (it had only 28 on 4h)
- [ ] `inside_bar_break`: 1d inside bar, enter on a break of its high/low in the 200 EMA's direction; stop the other side, 2R
- [ ] `weekly_open_bias`: long only when price is above the week's open and the 1d 50 EMA; 1 ATR stop, 2R, 3-day time stop

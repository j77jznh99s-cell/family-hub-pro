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
   - **Every run tests THREE new ideas** (owner, 2026-12-13: "more if possible"): take the top 3 unchecked items in "Idea backlog"
     below (or a better one you can justify), add it as a function in `STRATEGIES` with a unit test, run the tests,
     tick each in the backlog with its result. Skip only if the backtest itself can't run (say why).
   - **More tests = more lucky passes.** Keep a running count of ideas tried (in [[Trading Review]]). A new idea
     only counts as PASS if it also passes on the **1d** timeframe or on a second, earlier 2-year window
     (`backtest.py run --strategy <name> --days 730 --end-days-ago 730`); say which. When the backlog runs low, add 5 new original ideas.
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

## Idea backlog (three per run, top first; tick with PASS/FAIL and date)
Original, simple, one parameter set each. Add new ideas at the bottom when you think of them.
- [x] `trend_pullback` (FAIL 2026-12-14): price above 1d 200 EMA, 4h pulls back to the 21 EMA and closes back above it; 1.5 ATR stop, 2R target
- [x] `squeeze_breakout` (FAIL 2026-12-14): 4h ATR at a 60-bar low, then a close outside the 20-bar range; 1.5 ATR stop, 3R target
- [x] `ema_9_21_daily` (FAIL 2026-12-14): the bot's rule on 1d bars instead of 4h (same stops), to see if the timeframe is the problem
- [x] `ema_9_21_no_short` (FAIL 2026-12-15): the bot's rule, longs only
- [x] `donchian_55` (FAIL 2026-12-15): 55-bar breakout, 2 ATR stop, 20-bar opposite channel exit (classic slow trend follow)
- [x] `rsi_revert_1h` (FAIL 2026-12-15): `rsi_revert` on 1h bars, for more trades (it had only 28 on 4h)
- [x] `inside_bar_break` (FAIL 2026-12-16): 1d inside bar, enter on a break of its high/low in the 200 EMA's direction; stop the other side, 2R
- [x] `weekly_open_bias` (FAIL 2026-12-16): long only when price is above the week's open and the 1d 50 EMA; 1 ATR stop, 2R, 3-day time stop
- [x] `macd_zero_cross` (FAIL 2026-12-16): MACD(12,26,9) line crosses zero in the 200 EMA's direction; 2 ATR stop, 3R target
- [x] `three_bar_reversal` (FAIL 2026-12-17): three lower closes then a close above the prior bar's high, above the 200 EMA; stop under the low, 2R
- [x] `atr_channel_break` (FAIL 2026-12-17): close beyond 50 EMA ± 2 ATR (Keltner-style), trend follow; exit back inside the channel
- [ ] `volume_breakout` (needs a volume column in the bar data first; skipped 2026-12-17): 20-bar high close on 2x the 20-bar average volume; 1.5 ATR stop, 3R
- [x] `rsi_trend_hold` (FAIL 2026-12-17): long while RSI(14) > 55 and price above the 50 EMA; exit when RSI < 45; 2 ATR stop
- [ ] `btc_leads` (needs cross-symbol data in the backtester first; skipped 2026-12-18): trade ETH/SOL only in the direction of BTC's 4h 21 EMA slope, using the bot's 9/21 cross
- [ ] `gap_fill_1d` (crypto has almost no daily-open gaps; skipped 2026-12-18, consider replacing): daily open more than 1 ATR from the prior close, fade toward the prior close; 1 ATR stop
- [x] `ema_9_21_wider_stop` (FAIL 2026-12-18): the bot's rule with a 3 ATR stop and 2R target (tests whether its stops are too tight)
- [x] `ma_ribbon` (FAIL 2026-12-18): 10/20/50 EMAs stacked in order and price pulls back to the 20 EMA; 1.5 ATR stop, 2R
- [x] `weekend_filter` (FAIL 2026-12-19; run as `donchian_55` without weekend entries, the nearest miss so far): with no entries Friday 20:00 to Sunday 20:00 UTC
- [x] `range_fade` (FAIL 2026-12-18): price at the 20-bar range edge, ADX-style trend filter weak (50 EMA flat); fade to the range middle
- [ ] `momentum_rank`: each day go long only the strongest of BTC/ETH/SOL by 20-day return when above its 200 EMA; weekly rebalance
- [x] `bollinger_revert` (main PASS but NOT confirmed 2026-12-19; fails the earlier window and 1d): close under Bollinger(20,2) lower band above the 200 EMA, exit at the 20-bar mean; 1.5 ATR stop, 3R cap
- [x] `ema_50_200_cross` (main PASS but NOT confirmed 2026-12-19; earlier window fails the newest-30% test, 1d has 7 trades): 50/200 EMA cross, exit on cross back; 3 ATR stop
- [x] `rsi2_revert` (FAIL 2026-12-20): RSI(2) < 10 above the 200 EMA, exit when RSI(2) > 60 (Connors-style); 1.5 ATR stop
- [x] `chandelier_trend` (FAIL 2026-12-20): close at a 22-bar high, exit when the close falls under the 22-bar high minus 3 ATR; 3 ATR initial stop
- [x] `utc_open_range_break` (FAIL 2026-12-20): the first 4h bar of each UTC day sets a range; a later close beyond it the same day enters; stop at the other side, 2R
- [x] `fractal_break` (FAIL 2026-12-21): close beyond the last confirmed 5-bar swing high/low in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `rsi_revert_daily_filter` (FAIL 2026-12-21): `rsi_revert` entries only while 1d RSI(14) > 50 (long) or < 50 (short)
- [x] `range_thrust` (FAIL 2026-12-21): a bar with range over 2x the prior 20-bar average closing in its top (bottom) 20%, in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `inside_bar_break_4h` (FAIL 2026-12-22): `inside_bar_break` on 4h bars (it had only 87 trades on 1d)
- [x] `bollinger_squeeze_break` (FAIL 2026-12-22): Bollinger(20,2) width at a 60-bar low, then a close outside the band in the 200 EMA's direction; 1.5 ATR stop, 3R
- [x] `ema_slope_flip` (FAIL 2026-12-22): 21 EMA slope turns up (down) while price is above (below) the 200 EMA; 2 ATR stop, 2R
- [x] `daily_prior_high_break` (main PASS but NOT confirmed 2026-12-23; earlier window fails): 1d close above the prior day's high in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `stoch_cross` (FAIL 2026-12-23): Stochastic(14,3) %K crosses up through 20 (down through 80) in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `ema_9_21_daily_trend_filter` (FAIL 2026-12-23): the bot's rule, only when the 1d close agrees with the 1d 50 EMA (long above, short below); same stops
- [x] `higher_low_structure` (FAIL 2026-12-24): two rising 5-bar swing lows in a row, then a close above the last swing high; 1.5 ATR stop, 2R (mirror for short)
- [x] `atr_expansion_pullback` (FAIL 2026-12-24): ATR% above 1.5x its 50-bar average, then a pullback to the 21 EMA that closes back in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `donchian_20_1d` (main PASS but NOT confirmed; earlier window DD 18.3R 2026-12-24): `donchian_20` breakout on 1d bars instead of 4h
- [x] `macd_signal_cross` (FAIL 2026-12-25): MACD(12,26,9) line crosses its signal line below zero above the 200 EMA (mirror for short); 2 ATR stop, 2R
- [x] `wick_reversal` (FAIL 2026-12-25): a bar at a 20-bar low with a lower wick over 2x its body, closing above the 200 EMA; stop under the wick, 2R (mirror for short)
- [x] `donchian_20_trend_filter` (FAIL 2026-12-25): `donchian_20` (4h) only in the 200 EMA's direction
- [x] `outside_bar_trend` (FAIL 2026-12-26): a bar that engulfs the prior bar's range and closes in its top (bottom) quarter, in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `close_streak_momentum` (FAIL 2026-12-26): four higher closes in a row above the 200 EMA (mirror for short); 1.5 ATR stop, 2R
- [x] `ema_9_21_session` (FAIL 2026-12-26): the bot's rule with entries only 12:00-20:00 UTC
- [x] `ema_20_reclaim` (FAIL 2026-12-27): after 10 closes on the wrong side of the 20 EMA, a close back across it in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `nr7_break_1d` (FAIL 2026-12-27): 1d bar with the narrowest range of 7, then a close beyond it in the 200 EMA's direction; stop the other side, 2R
- [x] `rsi_50_reclaim` (FAIL 2026-12-27): RSI(14) crosses back above 50 after dipping under 40, above the 200 EMA (mirror for short); 2 ATR stop, 2R
- [x] `donchian_20_time_stop` (FAIL 2026-12-28): `donchian_20` with a 2R target and a 24-bar time stop
- [x] `ema_9_21_trail` (FAIL 2026-12-28): the bot's entries with an exit on a close across the 21 EMA instead of the 3R target
- [x] `ema_50_pullback` (FAIL 2026-12-28): after price holds above the 200 EMA, a dip to the 50 EMA that closes back above it (mirror for short); 2 ATR stop, 2R
- [x] `bollinger_breakout_1d` (PASS, confirmed on the earlier window 2026-12-29): 1d close outside Bollinger(20,2) in the 200 EMA's direction; 1.5 ATR stop, 3R
- [x] `two_bar_momentum` (FAIL 2026-12-29): two bars in a row each with range over 1.3x ATR closing the same way, in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `donchian_10_trend` (FAIL 2026-12-29): 10-bar breakout in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `prior_week_break` (FAIL 2026-12-30): close beyond the previous week's high (low), in the 200 EMA's direction; 2 ATR stop, 3R
- [x] `atr_breakout_1d` (PASS, confirmed; overlaps bollinger_breakout_1d 2026-12-30): 1d close more than 1 ATR above (below) the prior close in the 200 EMA's direction; 1.5 ATR stop, 3R
- [x] `keltner_breakout_1d` (PASS, confirmed; overlaps bollinger_breakout_1d 2026-12-30): 1d close outside 20 EMA ± 2 ATR in the 200 EMA's direction; 1.5 ATR stop, 3R
- [x] `new_high_20_hold_1d` (PASS, confirmed; same daily-breakout family 2026-12-31): 1d close at a 20-day high above the 200 EMA (mirror), exit on a close across the 10 EMA; 2 ATR stop
- [x] `inside_week_break` (FAIL 2026-12-31): a week inside the prior week, then a daily close beyond it; stop the other side, 2R
- [x] `ema_10_30_cross_1d` (FAIL 2026-12-31): 10/30 EMA cross on 1d in the 200 EMA's direction; 2 ATR stop, 3R
- [x] `funding_aware_breakout` (cost check done; bollinger_breakout_1d loses its confirmation 2026-12-31): `bollinger_breakout_1d` with a flat 0.03% per day holding cost, to see how much funding would take (a cost check, not a new signal)
- [x] `three_day_thrust_1d` (main PASS but NOT confirmed; earlier window newest 30% negative 2027-01-01): three 1d closes the same way totalling over 2 ATR, in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `rsi_2_pullback_1d` (FAIL 2027-01-01): 1d RSI(2) under 10 above the 200 EMA (over 90 below), exit on a close over the 5-day average; 2 ATR stop
- [x] `ema_20_bounce_1d` (FAIL 2027-01-01): 1d dip to the 20 EMA that closes back on the 200 EMA's side; 1.5 ATR stop, 2R
- [x] `three_bar_pullback_1d` (FAIL 2027-01-02): three 1d closes against the 200 EMA trend, then enter with the trend on the first close back; 2 ATR stop, 2R
- [x] `range_expansion_1d` (FAIL 2027-01-02): 1d range over 2x the 10-day average closing in its outer quarter, in the 200 EMA's direction; 1.5 ATR stop, 2R
- [x] `ema_50_cross_1d` (FAIL 2027-01-02): 1d close crossing the 50 EMA in the 200 EMA's direction, exit on the cross back; 2 ATR stop
- [ ] `monthly_open_break_1d`: 1d close crossing the month's opening price in the 200 EMA's direction; 2 ATR stop, 2R
- [ ] `low_vol_trend_1d`: when 14-day ATR% is in the lowest third of the last 100 days, a 10-day high (low) close in the 200 EMA's direction; 1.5 ATR stop, 3R
- [ ] `ema_slope_pullback_1d`: 200 EMA rising (falling) over 20 days and 1d RSI(14) back above 40 (below 60); 2 ATR stop, 2R
- [ ] `rsi_midline_trend_1d`: 1d RSI(14) crossing 50 in the 200 EMA's direction; 2 ATR stop, 2R
- [ ] `failed_break_reversal_1d`: 1d close back inside the prior 20-day range after closing outside it the day before; stop beyond that day's extreme, 2R
- [ ] `close_above_prior_month_high`: 1d close beyond the previous month's high (low) in the 200 EMA's direction; 2 ATR stop, 3R

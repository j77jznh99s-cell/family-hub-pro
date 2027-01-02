---
tags: [memory, trading]
updated: 2027-01-02
---
# Trading Review (daily, newest first)

> **2026-12-13 note (main session):** new second check run once by hand on the 2 years before the main window (`--end-days-ago 730`): `rsi_revert` **FAILS** there (-0.06R/trade, PF 0.90), so its strong recent numbers look like luck. The bot's `ema_9_21` was about break-even there (+0.04R, PF 1.06, DD 27R): still FAIL, but it only broke down in the last 2 years.

How it's made: [[Trading Research Review]]. Research only, past data, not a prediction.

## 2027-01-02
**Market (Binance spot, last close; inference marked):** the upside break failed: all three are back under the 4h 50 EMA, BTC and SOL under the 4h 200 EMA, ETH slipping below it (1,549). All under the 1d 200 EMA. 4h RSI 37-40, 1d RSI 40-47. 4h ATR 1.6-2.0%.
- BTC 47.2k (1d: 50EMA 53.8k, 200EMA 66.2k; daily Bollinger 43.6k-51.1k), 4h range 46.4k-51.7k.
- ETH 1,535 (1d: 50EMA 1,653, 200EMA 1,985; Bollinger 1,378-1,667), 4h range 1,514-1,660.
- SOL 57.7 (1d: 50EMA 66.2, 200EMA 81.1; Bollinger 54.7-62.8), 4h range 57.2-63.1.
- Risk (inference): price is near the 4h range lows after a failed break up; a cross rule that went long above the 200 EMA gets stopped here.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.09R, PF 0.86, max DD 52.9R, newest 30% -0.21R/trade.

**Ideas that passed (main AND confirmation): no new ones today.** `atr_breakout_1d`, `keltner_breakout_1d` and `new_high_20_hold_1d` still pass all three windows with the assumed funding charge; `bollinger_breakout_1d` passes without funding only.

**New ideas tested today: 3, all FAIL.** Running count: 60 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (68 pass).
**Tested, not shown:** `three_bar_pullback_1d` (55 trades, avg -0.02R, PF 0.96); `range_expansion_1d` (only 28 trades; avg +0.45R, PF 1.95); `ema_50_cross_1d` (46 trades, avg +0.04R, newest 30% -0.44R, though it passed the earlier window).
**Caveats:** Binance spot data, funding only estimated, fills at next open, past is not future, BTC/ETH/SOL move together. `STRATEGY.md` untouched; paper testing is still your call.

## 2027-01-01
**Market (Binance spot, last close; inference marked):** the upside break faded a little: BTC back just under the 4h 200 EMA (49.6k), ETH holding above it, SOL sitting on it. All under the 1d 200 EMA. 4h RSI 52-58, 1d RSI 49-56. 4h ATR 1.6-2.0%.
- BTC 49.5k (1d: 50EMA 54.2k, 200EMA 66.5k; daily Bollinger 43.6k-51.4k), 4h range 47.7k-51.7k.
- ETH 1,616 (1d: 50EMA 1,661, 200EMA 1,991; Bollinger 1,371-1,674), 4h range 1,524-1,660.
- SOL 60.8 (1d: 50EMA 66.6, 200EMA 81.4; Bollinger 54.7-63.0), 4h range 58.5-63.1.
- Risk (inference): BTC flipping around the 4h 200 EMA is whipsaw ground for the bot's cross rule; holiday liquidity may be thin.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.09R, PF 0.86, max DD 52.9R, newest 30% -0.21R/trade.

**Ideas that passed (main AND confirmation): no new ones today.** Daily trend rules from earlier, re-run: `atr_breakout_1d`, `keltner_breakout_1d` and `new_high_20_hold_1d` still pass all three windows, also with the assumed funding charge; `bollinger_breakout_1d` passes without funding, still not with it.
**Passed the main gate but NOT confirmed:** `three_day_thrust_1d` (41 trades, avg +0.29R, PF 1.55, DD 5.1R; earlier window newest 30% -0.12R: FAIL).

**New ideas tested today: 3.** Running count: 57 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (65 pass).
**Tested, not shown:** `rsi_2_pullback_1d` (71 trades, avg 0.00R, PF 1.01); `ema_20_bounce_1d` (46 trades, avg +0.09R, PF 1.17, newest 30% -0.08R).
**Caveats:** Binance spot data, funding only estimated, fills at next open, past is not future, BTC/ETH/SOL move together. `STRATEGY.md` untouched; paper testing is still your call.

## 2026-12-31
**Market (Binance spot, last close; inference marked):** broke up out of the coil: BTC and ETH above the 4h 50 and 200 EMA, SOL just under its 4h 200 EMA. Still under the 1d 200 EMA. 4h RSI 60-66, 1d RSI 50-58. 4h ATR 1.6-1.8%.
- BTC 51.0k (1d: 50EMA 54.4k, 200EMA 66.8k; daily Bollinger 43.5k-51.5k), 4h 20-bar high 51.7k.
- ETH 1,640 (1d: 50EMA 1,664, 200EMA 2,001; Bollinger 1,364-1,670), 4h high 1,660.
- SOL 61.5 (1d: 50EMA 66.9, 200EMA 81.8; Bollinger 54.5-63.0), 4h high 62.1.
- Risk (inference): the daily breakout rules will not buy here (price is under the 1d 200 EMA), so an upside run would be missed by them; the bot's 4h rule may now go long.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.09R, PF 0.86, max DD 52.9R, newest 30% -0.18R/trade.

**New pass: `new_high_20_hold_1d`** (confirmed): daily close at a 20-day closing high above the 200 EMA (low below it for shorts), exit on a close back across the 10 EMA, 2 ATR stop.
| Window | Trades | Avg R | PF | Max DD | Newest 30% |
| --- | --- | --- | --- | --- | --- |
| Latest | 53 | +0.42 | 2.29 | 5.9R | +0.94R |
| Earlier (confirmation) | 66 | +0.40 | 2.16 | 7.0R | +0.09R |
| Oldest (extra) | 62 | +0.45 | 2.56 | 4.1R | +0.03R |
Same family as the three daily breakouts (about half to two thirds of its entries fall near a Bollinger entry), and again shorts lost in the earlier window and longs in the latest.

**Funding cost check** (assumed flat 0.03% per day against every trade, a guess and likely harsh on shorts): avg R drops by about 0.04-0.05R. `new_high_20_hold_1d`, `atr_` and `keltner_breakout_1d` still pass all three windows. **`bollinger_breakout_1d` no longer confirms**: its earlier-window newest 30% goes to -0.001R (break-even).

**New ideas tested today: 3** (plus the cost check). Running count: 54 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (62 pass).
**Tested, not shown:** `inside_week_break` (45 trades, avg -0.13R, PF 0.75); `ema_10_30_cross_1d` (only 16 trades).
**Caveats:** Binance spot data, fills at next open, past is not future, BTC/ETH/SOL move together. `STRATEGY.md` untouched; paper testing is still your call.

## 2026-12-30
**Market (Binance spot, last close; inference marked):** still coiled: all three a little above the 4h 50 EMA; ETH above the 4h 200 EMA (1,553), BTC and SOL under theirs (50.2k, 61.7). All far under the 1d 200 EMA. 4h RSI 53-57, 1d RSI 47-53. 4h ATR 1.3-1.5%.
- BTC 48.8k (1d: 50EMA 54.5k, 200EMA 66.9k; daily Bollinger 43.7k-50.7k), 4h range 47.7k-50.4k.
- ETH 1,582 (1d: 50EMA 1,664, 200EMA 2,000; Bollinger 1,363-1,649), 4h range 1,522-1,618.
- SOL 60.5 (1d: 50EMA 67.1, 200EMA 82.0; Bollinger 54.4-62.6), 4h range 58.1-61.3.
- Risk (inference): a tight range this long tends to break hard; the daily breakout rules below would only act on a close outside their bands, and under the 1d 200 EMA only a downside break.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 320 trades, avg -0.08R, PF 0.87, max DD 52.9R, newest 30% -0.16R/trade.

**New passes: `atr_breakout_1d` and `keltner_breakout_1d`** (both confirmed on the earlier window). Both are daily breakouts in the 200 EMA's direction with a 1.5 ATR stop and 3R target. `atr`: day's close moves more than 1 ATR. `keltner`: close outside 20 EMA +/- 2 ATR.
| Rule (1d) | Latest 2y: trades, avg R, PF, DD | Earlier 2y (confirmation) | Oldest 2y (extra) |
| --- | --- | --- | --- |
| `atr_breakout_1d` | 55, +0.61, 2.25, 6.1R | 80, +0.48, 1.94, 8.0R (newest 30% +0.06) | 59, +0.65, 2.80, 11.3R |
| `keltner_breakout_1d` | 47, +0.32, 1.60, 10.1R | 57, +0.36, 1.59, 10.6R (newest 30% +0.13) | 44, +0.68, 2.62, 4.8R |
| `bollinger_breakout_1d` (re-run) | 45, +0.62, 2.25, 4.7R | 60, +0.60, 2.17, 9.6R | 46, +0.62, 2.36, 6.1R |

**Read these as ONE finding, not three:** they take many of the same trades (29-77% of the new rules' entries fall within 2 days of a Bollinger entry). The finding is "daily breakouts with the trend".
- In the latest window all three made their money from shorts (longs -0.23 to -0.05R); in the earlier window shorts lost (-0.45 to -0.51R). The side that works depends on the market.
- 51 ideas tried, so luck is still possible. Funding not modelled; the newest part of the earlier window was close to break-even for all three.
- Nothing changed in the bot. Paper testing is still your call.

**New ideas tested today: 3.** Running count: 51 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (59 pass).
**Tested, not shown:** `prior_week_break` (236 trades, avg -0.04R, PF 0.94, DD 34.8R).
**Caveats:** Binance spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-29
**Market (Binance spot, last close; inference marked):** flat and coiled at the 4h 50 EMA, under the 4h 200 EMA on all three, far under the 1d 200 EMA. 4h RSI 46-48, 1d RSI 44-49. 4h ATR 1.5-1.7%.
- BTC 48.3k (1d: 50EMA 54.7k, 200EMA 67.0k, RSI 45; 4h 200EMA 50.4k), 4h 20-bar range 47.7k-50.4k.
- ETH 1,550 (1d: 50EMA 1,668, 200EMA 2,004, RSI 49; 4h 200EMA 1,554), 4h range 1,522-1,618.
- SOL 59.5 (1d: 50EMA 67.4, 200EMA 82.2, RSI 44; 4h 200EMA 61.9), 4h range 58.1-61.3.
- Risk (inference): low-volatility chop around the trend-filter lines is where the bot's cross rule whipsaws.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.16R/trade.

**NEW PASS: `bollinger_breakout_1d`** (first idea to pass the main window AND the confirmation). Rule: daily close outside Bollinger(20,2) in the daily 200 EMA's direction, long or short; 1.5 ATR stop, 3R target, 20-day time stop.
| Window (2 years each, BTC+ETH+SOL, 1d) | Trades | Win | Avg R | PF | Max DD | Newest 30% |
| --- | --- | --- | --- | --- | --- | --- |
| Main (latest) | 45 | 51% | +0.68 | 2.43 | 4.7R | +0.59R: PASS |
| Earlier (the confirmation) | 60 | 48% | +0.60 | 2.17 | 9.6R | +0.05R: PASS (barely) |
| Oldest (extra check, not part of the gate) | 46 | 52% | +0.62 | 2.36 | 6.1R | not computed; the other limits met |

**Read it with care:** (1) it was about the 48th idea tried, so luck is a real possibility; (2) few trades, and BTC/ETH/SOL move together, so fewer independent bets than the count; (3) one side can lose for two years: shorts were -0.46R in the earlier window, longs only +0.10R in the latest; (4) trades last about 10 days and funding is NOT modelled; (5) the newest part of the earlier window was almost break-even. Next step if you want it (your call): paper/testnet it beside the bot. Nothing was changed.

**New ideas tested today: 3.** Running count: 48 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (57 pass).
**Tested, not shown:** `two_bar_momentum` (282 trades, avg -0.01R, PF 0.98, DD 23.4R); `donchian_10_trend` (634 trades, avg -0.03R, PF 0.96, DD 59.5R).
**Caveats:** Binance spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-28
**Market (Binance spot, last close; inference marked):** the 4h 200 EMA rejected the rally: all three are back under it, BTC sits on the 4h 50 EMA, ETH and SOL just below it. Still far under the 1d 200 EMA. 4h RSI 40-44, 1d RSI 42-48. 4h ATR 1.35-1.45%.
- BTC 48.2k (1d: 50EMA 55.0k, 200EMA 67.3k, RSI 45; 4h 200EMA 50.6k), 4h 20-bar range 47.7k-50.7k.
- ETH 1,533 (1d: 50EMA 1,671, 200EMA 2,009, RSI 48; 4h 200EMA 1,556), 4h range 1,522-1,626.
- SOL 58.6 (1d: 50EMA 67.7, 200EMA 82.4, RSI 42; 4h 200EMA 61.9), 4h range 58.1-62.7.
- Risk (inference): price is near the 4h range lows with low volatility; a break down would put the trend filter short again, and a fake break would stop it out.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.15R/trade.

**New ideas tested today: 3 (`donchian_20_time_stop`, `ema_9_21_trail`, `ema_50_pullback`), all FAIL.** Running count of ideas tried: 45 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (54 pass).
**Ideas that passed (main window AND confirmation): none.**
**Tested, not shown:** `donchian_20_time_stop` (582 trades, avg -0.06R, PF 0.89, DD 66.3R); `ema_9_21_trail` (bot entries, exit on close across the 21 EMA: 324 trades, avg +0.12R, PF 1.23, newest 30% +0.26R, but DD 30.9R over the 15R limit: better exits than the live rule, still a FAIL); `ema_50_pullback` (255 trades, avg +0.06R, PF 1.11, but DD 24.7R; "holds above" read as 20 closes).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-27
**Market (Binance spot, last close; inference marked):** quiet consolidation at the 4h 200 EMA: BTC just under it, ETH above, SOL between its 50 and 200 EMA. All still far under the 1d 200 EMA. 4h RSI 54-63, 1d RSI 47-54. 4h ATR 1.3-1.4%, the lowest in a while.
- BTC 50.0k (1d: 50EMA 55.3k, 200EMA 67.5k, RSI 50; 4h 200EMA 50.7k), 4h 20-bar range 47.8k-50.7k.
- ETH 1,600 (1d: 50EMA 1,678, 200EMA 2,018, RSI 54; 4h 200EMA 1,555), 4h range 1,526-1,626.
- SOL 60.6 (1d: 50EMA 68.1, 200EMA 82.7, RSI 47; 4h 200EMA 62.0), 4h range 59.4-62.7.
- Risk (inference): a tight squeeze at the trend-filter line; the next break may be fast, and crosses before it can whipsaw.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 322 trades, avg -0.08R, PF 0.88, max DD 52.9R, newest 30% -0.16R/trade.

**New ideas tested today: 3 (`ema_20_reclaim`, `nr7_break_1d`, `rsi_50_reclaim`), all FAIL.** Running count of ideas tried: 42 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (51 pass).
**Ideas that passed (main window AND confirmation): none.**
**Tested, not shown:** `ema_20_reclaim` (150 trades, avg -0.06R, PF 0.91, DD 27.4R); `nr7_break_1d` (78 trades, avg -0.29R, PF 0.62); `rsi_50_reclaim` (183 trades, avg -0.01R, PF 0.98, DD 26.4R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-26
**Market (Binance spot, last close; inference marked):** the rally stalled at the 4h 200 EMA: BTC slipped back under it, ETH holds just above, SOL sits on its 50 EMA. All still far under the 1d 200 EMA. 4h RSI 50-58, 1d RSI 45-52. 4h ATR 1.9-2.0%.
- BTC 49.3k (1d: 50EMA 55.5k, 200EMA 67.5k, RSI 48; 4h 200EMA 50.7k), 4h 20-bar range 46.1k-50.7k.
- ETH 1,575 (1d: 50EMA 1,681, 200EMA 2,018, RSI 52; 4h 200EMA 1,552), 4h range 1,483-1,626.
- SOL 60.0 (1d: 50EMA 68.4, 200EMA 82.8, RSI 45; 4h 200EMA 62.0), 4h range 58.0-62.7.
- Risk (inference): chop around the 4h 200 EMA flips the bot's trend filter back and forth; thin holiday trading can add false breaks.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.08R, PF 0.88, max DD 52.9R, newest 30% -0.17R/trade.

**New ideas tested today: 3 (`outside_bar_trend`, `close_streak_momentum`, `ema_9_21_session`), all FAIL.** Running count of ideas tried: 39 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (48 pass).
**Ideas that passed (main window AND confirmation): none.**
**Tested, not shown:** `outside_bar_trend` (330 trades, avg -0.02R, PF 0.96, DD 43.5R); `close_streak_momentum` (397 trades, avg +0.16R, PF 1.28, newest 30% +0.19R, but DD 25.2R over the 15R limit); `ema_9_21_session` (108 trades, avg -0.10R, PF 0.84, newest 30% -0.41R: session timing does not rescue the bot's rule).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-25
**Market (Binance spot, last close; inference marked):** the rally extended: all three above the 4h 50 EMA, ETH and SOL just over the 4h 200 EMA, BTC just under it (51.0k). Still well under the 1d 200 EMA. 4h RSI 65-69, 1d RSI 50-55. 4h ATR 1.7-1.9%.
- BTC 50.3k (1d: 50EMA 55.8k, 200EMA 67.6k, RSI 50), 4h 20-bar range 44.8k-50.7k.
- ETH 1,613 (1d: 50EMA 1,686, 200EMA 2,022, RSI 55), 4h range 1,448-1,626.
- SOL 62.4 (1d: 50EMA 68.8, 200EMA 83.0, RSI 51), 4h range 56.7-62.7.
- Risk (inference): 4h is stretched into the 4h 200 EMA and 20-bar highs; a new long cross here buys late, and a rejection would whipsaw. Holiday liquidity may be thin.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.08R, PF 0.88, max DD 52.9R, newest 30% -0.17R/trade.

**New ideas tested today: 3 (`macd_signal_cross`, `wick_reversal`, `donchian_20_trend_filter`), all FAIL.** Running count of ideas tried: 36 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (45 pass).
**Ideas that passed (main window AND confirmation): none.**
**Tested, not shown:** `macd_signal_cross` (173 trades, avg +0.02R, PF 1.03, DD 27.2R); `wick_reversal` (156 trades, avg +0.01R, PF 1.01, newest 30% -0.30R); `donchian_20_trend_filter` (328 trades, avg +0.17R, PF 1.26, newest 30% +0.23R, but DD 32.0R over the 15R limit; the filter helps `donchian_20` but not enough).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-24
**Market (Binance spot, last close; inference marked):** the bounce continues: all three above the 4h 50 EMA, ETH and SOL testing the 4h 200 EMA, BTC below it; all still well under the 1d averages. 4h RSI 60-63, 1d RSI 45-51. 4h ATR 2.0-2.2%.
- BTC 48.3k (1d: 50EMA 55.9k, 200EMA 67.6k, RSI 45; 4h 200EMA 51.3k), 4h 20-bar range 44.5k-49.6k.
- ETH 1,563 (1d: 50EMA 1,689, 200EMA 2,022, RSI 51; 4h 200EMA 1,560), 4h range 1,446-1,585.
- SOL 60.6 (1d: 50EMA 69.0, 200EMA 83.1, RSI 47; 4h 200EMA 62.8), 4h range 56.3-62.5.
- Risk (inference): price is at the 4h 200 EMA, where the bot's trend filter flips; expect whipsaw entries on both sides if it chops around that line.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.08R, PF 0.88, max DD 52.9R, newest 30% -0.17R/trade.

**New ideas tested today: 3 (`higher_low_structure`, `atr_expansion_pullback`, `donchian_20_1d`). Running count of ideas tried: 33 under the daily rule** (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (42 pass).
**Ideas that passed (main window AND confirmation): none.**
**Passed the main gate but NOT confirmed (not shown, no notification):** `donchian_20_1d`: main 60 trades, avg +0.34R, PF 1.57, DD 10.1R, newest 30% +0.98R; earlier 2-year window 77 trades, avg +0.21R, PF 1.30, newest 30% +0.03R, but DD 18.3R over the 15R limit: FAIL. It is the closest to confirmed so far (only drawdown failed), but 33 tries in, treat it as a lead and not a result.
**Tested, not shown:** `higher_low_structure` (520 trades, avg +0.05R, PF 1.08, DD 35.6R); `atr_expansion_pullback` (28 trades, under the 30 minimum; avg +0.11R; "recent expansion" read as within 10 bars).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-23
**Market (Binance spot, last close; inference marked):** a small bounce back above the 4h 50 EMA on all three, still below the 4h 200 EMA and far below the 1d averages. 4h RSI 54-58, 1d RSI 42-48. 4h ATR 2.2-2.5%.
- BTC 47.3k (1d: 50EMA 56.3k, 200EMA 68.0k, RSI 42; 4h RSI 58), 4h 20-bar range 44.5k-49.6k.
- ETH 1,523 (1d: 50EMA 1,694, 200EMA 2,034, RSI 48; 4h RSI 54), 4h range 1,446-1,585.
- SOL 59.2 (1d: 50EMA 69.3, 200EMA 83.5, RSI 43; 4h RSI 54), 4h range 56.3-62.5.
- Risk (inference): a bounce inside a downtrend; the 4h 200 EMA (BTC 51.9k, ETH 1,572, SOL 63.4) is the level where it would stall or flip, and a cross rule can buy late into it.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 324 trades, avg -0.08R, PF 0.88, max DD 52.9R, newest 30% -0.17R/trade.

**New ideas tested today: 3 (`daily_prior_high_break`, `stoch_cross`, `ema_9_21_daily_trend_filter`). Running count of ideas tried: 30 under the daily rule** (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (39 pass).
**Ideas that passed (main window AND confirmation): none.**
**Passed the main gate but NOT confirmed (not shown, no notification):** `daily_prior_high_break` (1d): main 161 trades, avg +0.09R, PF 1.18, DD 14.8R (just under 15R); earlier 2-year window 164 trades, avg +0.11R, PF 1.24, but DD 17.9R and newest 30% -0.07R: FAIL. It already runs on 1d, so only the earlier window is an independent check.
**Tested, not shown:** `stoch_cross` (323 trades, avg +0.07R, PF 1.12, but DD 19.8R); `ema_9_21_daily_trend_filter` (269 trades, avg -0.04R, PF 0.94, DD 44.6R: the daily filter does not rescue the bot's rule).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-22
**Market (Binance spot, last close; inference marked):** sideways just under the 4h 50 EMA and far below the 4h and 1d 200 EMA; 4h RSI 45-47, 1d RSI 35-43. 4h ATR 1.9-2.4%.
- BTC 45.4k (1d: 50EMA 56.5k, 200EMA 68.3k, RSI 35; 4h RSI 47), 4h 20-bar range 44.5k-47.5k.
- ETH 1,472 (1d: 50EMA 1,698, 200EMA 2,044, RSI 43; 4h RSI 46), 4h range 1,446-1,590.
- SOL 57.4 (1d: 50EMA 69.6, 200EMA 83.9, RSI 39; 4h RSI 45), 4h range 56.3-61.6.
- Risk (inference): tight chop under resistance; the bot's cross rule whipsaws here, and a break of the range lows would head for the 1d lows (BTC 40.8k, ETH 1,243, SOL 52.0).

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.15R/trade.

**New ideas tested today: 3 (`inside_bar_break_4h`, `bollinger_squeeze_break`, `ema_slope_flip`), all FAIL.** Running count of ideas tried: 27 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (36 pass).
**Ideas that passed (main window AND confirmation): none.** (`bollinger_revert` and `ema_50_200_cross` from 2026-12-19 remain unconfirmed.)
**Tested, not shown:** `inside_bar_break_4h` (578 trades, avg -0.06R, PF 0.91, DD 67.4R); `bollinger_squeeze_break` (120 trades, avg -0.14R, PF 0.82, DD 27.5R); `ema_slope_flip` (381 trades, avg +0.01R, PF 1.02, DD 36.7R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-21
**Market (Binance spot, last close; inference marked):** the bounce faded; price is back under the 4h 50 EMA (BTC, SOL) or on it (ETH), still far below the 4h and 1d 200 EMA. 4h RSI 41-47, 1d RSI 34-45. 4h ATR 1.6-2.1%.
- BTC 45.0k (1d: 50EMA 57.0k, 200EMA 68.3k, RSI 34; 4h RSI 41), 4h 20-bar range 43.8k-47.5k.
- ETH 1,491 (1d: 50EMA 1,708, 200EMA 2,044, RSI 45; 4h RSI 47), 4h range 1,420-1,590.
- SOL 57.8 (1d: 50EMA 70.1, 200EMA 84.2, RSI 40; 4h RSI 45), 4h range 54.7-61.6.
- Risk (inference): a lower high under the 4h 50 EMA favours the downtrend; the 1d lows (BTC 40.8k, ETH 1,243, SOL 52.0) stay the key levels for the bot's short side.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.15R/trade.

**New ideas tested today: 3 (`fractal_break`, `rsi_revert_daily_filter`, `range_thrust`), all FAIL.** Running count of ideas tried: 24 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (33 pass).
**Ideas that passed (main window AND confirmation): none.** (`bollinger_revert` and `ema_50_200_cross` from 2026-12-19 remain unconfirmed.)
**Tested, not shown:** `fractal_break` (550 trades, avg -0.03R, PF 0.95, DD 69.0R); `rsi_revert_daily_filter` (only 20 trades: avg +0.61R, PF 3.28, DD 2.2R, but the same few trades as `rsi_revert`, which failed the earlier window); `range_thrust` (284 trades, avg +0.01R, PF 1.01, DD 30.5R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-20
**Market (Binance spot, last close; inference marked):** relief bounce stalling around the 4h 50 EMA; still well below the 1d 50 and 200 EMA. 4h RSI 53-62, 1d RSI 37-49. 4h ATR 1.6-2.1%.
- BTC 46.4k (1d: 50EMA 57.5k, 200EMA 68.6k, RSI 37; 4h RSI 53), 4h 20-bar range 43.8k-47.5k.
- ETH 1,551 (1d: 50EMA 1,717, 200EMA 2,050, RSI 49; 4h RSI 62), 4h range 1,401-1,590.
- SOL 59.9 (1d: 50EMA 70.7, 200EMA 84.2, RSI 43; 4h RSI 62), 4h range 54.7-60.7.
- Risk (inference): the bounce has not reclaimed the 4h 200 EMA or any 1d average; a rejection here keeps the bot's short side active, a break up of the range highs would squeeze shorts.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.15R/trade.

**New ideas tested today: 3 (`rsi2_revert`, `chandelier_trend`, `utc_open_range_break`), all FAIL.** Running count of ideas tried: 21 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (30 pass).
**Ideas that passed (main window AND confirmation): none.** (The two ideas that passed the main gate on 2026-12-19, `bollinger_revert` and `ema_50_200_cross`, are still unconfirmed.)
**Tested, not shown:** `rsi2_revert` (650 trades, avg 0.00R, PF 1.01, DD 23.0R: no edge); `chandelier_trend` (188 trades, avg -0.02R, PF 0.96, DD 40.1R, though the newest 30% was +0.29R); `utc_open_range_break` (1,497 trades, avg -0.10R, PF 0.81, DD 155.9R: costs eat it).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed the main gate.

## 2026-12-19
**Market (Binance spot, last close; inference marked):** a relief rally: all three are back above the 4h 50 EMA, ETH and SOL near the 4h 20-bar highs, but still well below the 1d 50 and 200 EMA. 4h RSI 61-68, 1d RSI 38-50. 4h ATR 2.1-2.7%.
- BTC 47.2k (1d: 50EMA 57.9k, 200EMA 68.7k, RSI 38; 4h RSI 61), 4h 20-bar range 42.5k-47.5k.
- ETH 1,563 (1d: 50EMA 1,724, 200EMA 2,052, RSI 50; 4h RSI 68), 4h range 1,305-1,590.
- SOL 60.4 (1d: 50EMA 71.1, 200EMA 84.3, RSI 44; 4h RSI 68), 4h range 53.0-60.7.
- Risk (inference): a bounce inside a downtrend; the bot's rule is long-capable only above the 200 EMA, so it stays short-biased or flat and gets squeezed if the rally extends.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 323 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.16R/trade.

**New ideas tested today: 3 (`weekend_filter` = `donchian_55` without weekend entries, `bollinger_revert`, `ema_50_200_cross`). Running count of ideas tried: 18 under the daily rule** (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (27 pass). With this many tries, a couple of main-window passes are expected by luck, hence the confirmation check.
**Ideas that passed (main window AND confirmation): none.**
**Passed the main gate but NOT confirmed (not shown, no notification):**
| Idea | Main 4h 730d | Earlier 2y window (4h) | 1d |
| --- | --- | --- | --- |
| `bollinger_revert` | 230 trades, avg +0.24R, PF 1.56, DD 7.9R: PASS | avg -0.06R, PF 0.88, DD 19.3R: FAIL | 36 trades, avg +0.34R but newest 30% -0.11R: FAIL |
| `ema_50_200_cross` | 53 trades, avg +1.81R, PF 4.05, DD 11.8R: PASS | 55 trades, avg +0.71R, PF 1.99, DD 13.7R, but newest 30% -0.07R: FAIL | only 7 trades: FAIL |
`ema_50_200_cross` is worth watching but not trusting: few independent trades (BTC, ETH and SOL move together), a few big trends carry the result, and its newest-30% slice lost in the earlier window.
**Tested, not shown:** `weekend_filter` (181 trades, avg +0.19R, PF 1.29, newest 30% +1.00R, but DD 25.4R vs 15R limit; the filter helps `donchian_55` slightly, PF 1.22 to 1.29).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-18
**Market (Binance spot, last close; inference marked):** choppy under the 4h 50 EMA (ETH on it); all three far below the 4h and 1d 200 EMA. 1d RSI 30-39, 4h RSI 44-53. 4h ATR 2.3-2.7%.
- BTC 44.6k (1d: 50EMA 58.3k, 200EMA 68.9k, RSI 30; 4h RSI 44), 4h 20-bar range 42.5k-46.5k.
- ETH 1,439 (1d: 50EMA 1,727, 200EMA 2,060, RSI 39; 4h RSI 53), 4h range 1,305-1,509.
- SOL 55.3 (1d: 50EMA 71.4, 200EMA 84.8, RSI 32; 4h RSI 45), 4h range 53.0-58.7.
- Risk (inference): sideways inside a downtrend; the 1d lows (BTC 40.8k, ETH 1,243, SOL 52.0) are the levels that matter, and the bot's cross rule whipsaws in chop.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.15R/trade.

**New ideas tested today: 3 (`ema_9_21_wider_stop`, `ma_ribbon`, `range_fade`), all FAIL.** Running count of ideas tried: 15 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (24 pass). Skipped for now: `volume_breakout` (no volume data), `btc_leads` (needs cross-symbol data), `gap_fill_1d` (crypto trades 24/7, so daily-open gaps are about zero); notes added in the backlog.
**Ideas that passed:** none.
**Tested, not shown:** `ema_9_21_wider_stop` (300 trades, avg 0.00R, PF 1.00, DD 22.9R: wider stops remove the loss but add no edge); `ma_ribbon` (493 trades, avg -0.09R, PF 0.86, DD 57.4R); `range_fade` (382 trades, avg -0.04R, PF 0.92, DD 31.1R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed.

## 2026-12-17
**Market (Binance spot, last close; inference marked):** bounced off the lows to the 4h 50 EMA (ETH, SOL just under/at it, BTC below); all still far below the 4h and 1d 200 EMA. 4h RSI 51-55, 1d RSI 33-39. 4h ATR 2.3-2.5%.
- BTC 45.7k (1d: 50EMA 58.9k, 200EMA 68.9k, RSI 33; 4h RSI 51), 4h 20-bar range 42.5k-47.4k.
- ETH 1,437 (1d: 50EMA 1,739, 200EMA 2,052, RSI 39; 4h RSI 55), 4h range 1,305-1,490.
- SOL 57.1 (1d: 50EMA 72.1, 200EMA 84.6, RSI 36; 4h RSI 55), 4h range 53.0-58.2.
- Risk (inference): a relief bounce into the 4h 50 EMA; failing there keeps the downtrend, and a cross rule can fire a long that gets stopped.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 322 trades, avg -0.07R, PF 0.89, max DD 52.9R, newest 30% -0.16R/trade.

**New ideas tested today: 3 (`three_bar_reversal`, `atr_channel_break`, `rsi_trend_hold`), all FAIL.** Running count of ideas tried: 12 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (21 pass). `volume_breakout` was skipped for now because the bar data has no volume column yet; it stays in the backlog.
**Ideas that passed:** none.
**Tested, not shown:** `three_bar_reversal` (73 trades, avg +0.03R, PF 1.05, DD 9.0R, newest 30% -0.05R); `atr_channel_break` (692 trades, avg +0.03R, PF 1.10, DD 42.4R); `rsi_trend_hold` (280 trades, avg -0.01R, PF 0.98, DD 37.4R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed.

## 2026-12-16
**Market (Binance spot, last close; inference marked):** grinding lower; all three under the 4h 50 and 200 EMA and far below the 1d 200 EMA, with 1d RSI near 27-30. 4h ATR 2.3-2.6%.
- BTC 44.1k (1d: 50EMA 59.5k, 200EMA 69.3k, RSI 27; 4h RSI 35), 4h 20-bar range 43.4k-48.7k.
- ETH 1,374 (1d: 50EMA 1,752, 200EMA 2,066, RSI 30; 4h RSI 38), 4h range 1,351-1,493.
- SOL 55.3 (1d: 50EMA 72.8, 200EMA 85.2, RSI 30; 4h RSI 40), 4h range 54.6-58.3.
- Risk (inference): price sits near the 4h range lows with no sign of reversal; the next supports are the 1d lows (BTC 40.8k, ETH 1,243, SOL 52.0). Oversold bounces can still hit short entries.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 322 trades, avg -0.08R, PF 0.87, max DD 52.9R, newest 30% -0.18R/trade.

**New ideas tested today: 3 (`inside_bar_break` on 1d, `weekly_open_bias`, `macd_zero_cross`), all FAIL.** Running count of ideas tried: 9 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (18 pass).
**Ideas that passed:** none.
**Tested, not shown:** `inside_bar_break` (87 trades, avg -0.01R, PF 0.98, DD 12.1R: no edge); `weekly_open_bias` (204 trades, avg -0.11R, PF 0.85, DD 37.0R); `macd_zero_cross` (213 trades, avg -0.04R, PF 0.93, DD 33.8R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed.

## 2026-12-15
**Market (Binance spot, last close; inference marked):** broke below the quiet range and is now under the 4h range lows; far below the 200 EMA on 4h and 1d. 4h ATR rose to 1.8-2.1%.
- BTC 45.5k (1d: 50EMA 60.1k, 200EMA 69.6k, RSI 29; 4h RSI 40), 4h 20-bar range 43.7k-48.7k.
- ETH 1,391 (1d: 50EMA 1,768, 200EMA 2,069, RSI 32; 4h RSI 38), 4h range 1,351-1,498.
- SOL 55.9 (1d: 50EMA 73.5, 200EMA 85.5, RSI 30; 4h RSI 39), 4h range 54.6-58.7.
- Risk (inference): the squeeze resolved down; the 1d lows (BTC 40.8k, ETH 1,243, SOL 52.0) are the next levels, and the bot's rule is short-only while below the 200 EMA.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**New ideas tested today: 3 (`ema_9_21_no_short`, `donchian_55`, `rsi_revert_1h`), all FAIL.** Running count of ideas tried: 6 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added (15 pass).
**Ideas that passed:** none.
**Tested, not shown:** `ema_9_21_no_short` (139 trades, avg -0.22R, PF 0.69, so the shorts were not the problem); `donchian_55` (195 trades, avg +0.15R, PF 1.23, newest 30% +0.98R, but max DD 26.4R vs the 15R limit: fails only on drawdown); `rsi_revert_1h` (119 trades, avg -0.14R, PF 0.73).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check since none passed.

## 2026-12-14
**Market (Binance spot, last close; inference marked):** still capped under the 4h 50 EMA, drifting to the range lows; far below the 200 EMA on 4h and 1d. 4h ATR is 1.4%, very quiet.
- BTC 46.8k (1d: 50EMA 60.8k, 200EMA 69.7k, RSI 31; 4h RSI 42), 4h 20-bar range 45.6k-48.7k.
- ETH 1,450 (1d: 50EMA 1,786, 200EMA 2,072, RSI 35; 4h RSI 45), 4h range 1,412-1,498.
- SOL 57.1 (1d: 50EMA 74.3, 200EMA 85.7, RSI 31; 4h RSI 42), 4h range 56.0-58.7.
- Risk (inference): the squeeze is still on; a break lower would retest the 1d lows (BTC 40.8k, ETH 1,243, SOL 52.0).

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**New ideas tested today: 3 (`trend_pullback`, `squeeze_breakout`, `ema_9_21_daily`), all FAIL.** Running count of ideas tried: 3 under the daily rule (plus 2 hand-tested earlier). One parameter set each, no tuning. Unit tests added.
**Ideas that passed:** none.
**Tested, not shown:** `trend_pullback` (avg -0.10R, PF 0.86, DD 44.9R), `squeeze_breakout` (avg -0.28R, PF 0.67, DD 54.8R), `ema_9_21_daily` on 1d (24 trades, avg -0.01R, PF 0.98, so the timeframe is not the fix); `donchian_20` (PF 1.08, DD 42.6R); `rsi_revert` (28 trades).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched. No earlier-window check needed since none passed.

## 2026-12-13
**Market (Binance spot, last close; inference marked):** very tight range, price near the 4h 50 EMA; still far below the 200 EMA on 4h and 1d. 4h ATR is 1.4-1.6%, the lowest in this series.
- BTC 47.7k (1d: 50EMA 61.3k, 200EMA 69.9k, RSI 32; 4h RSI 50), 4h 20-bar range 45.6k-48.8k.
- ETH 1,474 (1d: 50EMA 1,799, 200EMA 2,079, RSI 36; 4h RSI 53), 4h range 1,412-1,498.
- SOL 57.6 (1d: 50EMA 75.0, 200EMA 85.9, RSI 32; 4h RSI 44), 4h range 56.0-60.9.
- Risk (inference): a volatility squeeze like this usually ends in a fast move; a cross rule whipsaws until it does, and stops sized to ATR are tight.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.055R, PF 1.08, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-12
**Market (Binance spot, last close; inference marked):** quiet range just under the 4h 50 EMA; far below the 200 EMA on 4h and 1d. 4h ATR is low at 1.7-1.9%.
- BTC 47.7k (1d: 50EMA 61.9k, 200EMA 70.2k, RSI 32; 4h RSI 50), 4h 20-bar range 45.6k-51.1k.
- ETH 1,465 (1d: 50EMA 1,813, 200EMA 2,089, RSI 35; 4h RSI 51), 4h range 1,412-1,542.
- SOL 58.0 (1d: 50EMA 75.8, 200EMA 86.5, RSI 32; 4h RSI 44), 4h range 56.0-63.3.
- Risk (inference): low volatility after a crash often precedes a sharp move either way; a cross rule gets whipsawed until one comes.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 319 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.05R, PF 1.07, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-11
**Market (Binance spot, last close; inference marked):** drifting lower inside the range; far below the 200 EMA on 4h and 1d. 4h ATR 2.5-2.7%.
- BTC 46.9k (1d: 50EMA 62.5k, 200EMA 70.2k, RSI 30; 4h RSI 44), 4h 20-bar range 46.2k-51.1k, near the range low.
- ETH 1,458 (1d: 50EMA 1,827, 200EMA 2,084, RSI 34; 4h RSI 49), 4h range 1,403-1,542.
- SOL 57.5 (1d: 50EMA 76.5, 200EMA 86.3, RSI 31; 4h RSI 39), 4h range 56.6-63.3.
- Risk (inference): BTC and SOL are testing range lows; a break reopens the sell-off (BTC 40.8k, SOL 52.0), while a bounce still meets the 4h 50 EMA as resistance.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 319 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.047R, PF 1.07, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-10
**Market (Binance spot, last close; inference marked):** still ranging under the 4h 50 EMA; far below the 200 EMA on 4h and 1d. 4h ATR 2.6%.
- BTC 48.2k (1d: 50EMA 63.2k, 200EMA 70.4k, RSI 32; 4h RSI 48), 4h 20-bar range 46.1k-51.1k.
- ETH 1,472 (1d: 50EMA 1,843, 200EMA 2,091, RSI 35; 4h RSI 51), 4h range 1,403-1,542.
- SOL 59.8 (1d: 50EMA 77.3, 200EMA 86.8, RSI 34; 4h RSI 45), 4h range 58.6-63.3.
- Risk (inference): chop favours whipsaws for a cross rule; a drop below the range lows would put the 1d lows (BTC 40.8k) back in play.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 321 trades, avg -0.09R, PF 0.86, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.047R, PF 1.07, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-09
**Market (Binance spot, last close; inference marked):** tight range below the 4h 50 EMA; all three still far under the 200 EMA on 4h and 1d. Volatility is low (4h ATR 2.2-2.3%).
- BTC 48.6k (1d: 50EMA 63.7k, 200EMA 70.5k, RSI 30; 4h RSI 53), 4h 20-bar range 43.7k-49.2k.
- ETH 1,443 (1d: 50EMA 1,856, 200EMA 2,093, RSI 30; 4h RSI 48), 4h range 1,388-1,518.
- SOL 60.7 (1d: 50EMA 78.0, 200EMA 86.9, RSI 33; 4h RSI 49), 4h range 58.6-63.0.
- Risk (inference): quiet chop after a crash; a cross rule whipsaws here, and a range break either way can be fast.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 320 trades, avg -0.09R, PF 0.87, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.045R, PF 1.06, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-08
**Market (Binance spot, last close; inference marked):** sideways bounce inside a downtrend; still below the 50 and 200 EMA on 4h and 1d. Volatility is cooling (4h ATR 2.4-2.7%).
- BTC 47.9k (1d: 50EMA 64.3k, 200EMA 70.7k, RSI 27; 4h RSI 48), low 40.8k, 4h 20-bar high 48.8k.
- ETH 1,457 (1d: 50EMA 1,874, 200EMA 2,099, RSI 30; 4h RSI 48), low 1,243.
- SOL 60.3 (1d: 50EMA 78.7, 200EMA 87.2, RSI 32; 4h RSI 45), low 52.0.
- Risk (inference): range-bound chop under the 4h 50 EMA is bad for a cross rule (whipsaws); a break below the lows would reopen the sell-off.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 319 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.045R, PF 1.06, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-07
**Market (Binance spot, last close; inference marked):** bouncing from the lows but still in a downtrend: below the 50 and 200 EMA on 4h and 1d.
- BTC 47.3k (1d: 50EMA 65.0k, 200EMA 70.9k, RSI 25; 4h RSI 44, ATR 3.8%), low 40.8k, 20-bar high 65.0k.
- ETH 1,472 (1d: 50EMA 1,892, 200EMA 2,106, RSI 32; 4h RSI 49), low 1,243.
- SOL 61.8 (1d: 50EMA 79.6, 200EMA 87.3, RSI 33; 4h RSI 48), low 52.0.
- Risk (inference): a relief bounce can fail at the 4h 50 EMA; the bot's trend filter keeps it short-only or flat until price reclaims the 200 EMA.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 319 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.24R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.045R, PF 1.06, DD 42.6R). `rsi_revert` FAIL (29 trades, just under 30; PF 2.44, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-06
**Market (Binance spot, last close; inference marked):** still a downtrend, with a small bounce off the lows; all three are well below the 50 and 200 EMA on 4h and 1d.
- BTC 45.1k (1d: 50EMA 65.7k, 200EMA 71.2k, RSI 18, ATR 8.6%), low 40.8k, 20-bar high 65.4k.
- ETH 1,407 (1d: 50EMA 1,908, 200EMA 2,119, RSI 25, ATR 8.2%), low 1,243.
- SOL 60.3 (1d: 50EMA 80.3, 200EMA 87.8, RSI 29, ATR 8.8%), low 52.0.
- Risk (inference): oversold bounces can be sharp and ATR is 5-9%, so stops are wide; the EMA rule stays against the main trend.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL** (unchanged). 319 trades, avg -0.10R, PF 0.85, max DD 52.9R, newest 30% -0.20R/trade.

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.045R, PF 1.06, DD 42.6R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. `STRATEGY.md` untouched.

## 2026-12-05
**Market (Binance spot, last close; inference marked):** all three are in a hard downtrend, far below the 50 and 200 EMA on 4h and 1d.
- BTC 42.9k (1d: 50EMA 66.5k, 200EMA 71.5k, RSI 11, ATR 8.9%), recent low 42.0k, 20-bar high 65.7k.
- ETH 1,367 (1d: 50EMA 1,930, 200EMA 2,123, RSI 16, ATR 7.7%), recent low 1,300.
- SOL 56.0 (1d: 50EMA 81.1, 200EMA 88.2, RSI 20, ATR 9.1%), recent low 52.0.
- Risk (inference): RSI is deeply oversold and ATR is 5-9%, so sharp bounces and wide stops are likely; the 200-EMA-filtered rules mostly stay out or only short.

**Bot's rule `ema_9_21` backtest (4h, 730d): FAIL.** 320 trades, avg -0.09R, PF 0.86, max DD 52.9R, newest 30% -0.20R/trade. Only SOL is slightly positive (+0.03R).

**Ideas that passed:** none. No new idea tried today (0 parameter sets).
**Tested, not shown:** `donchian_20` FAIL (avg +0.045R, PF 1.06, DD 42.6R; newest 30% +0.21R). `rsi_revert` FAIL (only 28 trades; PF 2.74, DD 2.2R).
**Caveats:** spot data, no funding modelled, fills at next open, past is not future. Nothing in `STRATEGY.md` changed.

## 2026-12-04 (first run, by hand)
**Backtest:** BTC/ETH/SOL, 4h, last 730 days, 0.055% fee + 0.02% slippage per side, Binance spot data.

| Strategy | Trades | Win | Avg R | Total R | PF | Max DD | Newest 30% | Gate |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `ema_9_21` (the bot's live rule) | 322 | 27% | −0.08 | −25.4 | 0.88 | 52.9R | −0.20R/trade | **FAIL** |
| `donchian_20` breakout | 422 | 32% | +0.04 | +16.2 | 1.05 | 42.6R | +0.18R/trade | FAIL (thin edge, deep drawdown) |
| `rsi_revert` with trend | 28 | 71% | +0.53 | +14.8 | 2.74 | 2.2R | +0.51R/trade | FAIL (only 28 trades) |

**Shown to owner:** nothing passed the gate today.
**Worth knowing:** the bot's own rule lost money over 2 years on these numbers, and worse lately. Funding filter not
modelled, so the real bot may differ. Owner's decision whether to change `STRATEGY.md`; nothing was changed.
`rsi_revert` looks good but has too few trades to trust; a longer history (more days) is the fair next test.

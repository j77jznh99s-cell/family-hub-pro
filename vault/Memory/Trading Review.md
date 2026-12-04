---
tags: [memory, trading]
updated: 2026-12-04
---
# Trading Review (daily, newest first)

How it's made: [[Trading Research Review]]. Research only, past data, not a prediction.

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

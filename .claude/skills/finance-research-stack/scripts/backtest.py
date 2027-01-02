#!/usr/bin/env python3
"""Free, stdlib-only backtester for the daily trading research review.

Research only: it reads public price bars and never places orders or touches any key.
Past results describe the past; they are not predictions.

  python3 backtest.py run --strategy ema_9_21 --symbols BTCUSDT,ETHUSDT,SOLUSDT --interval 4h --days 730
  python3 backtest.py run --all --json        # every strategy in STRATEGIES
  python3 backtest.py run --all --days 730 --end-days-ago 730   # the 2 years before that (second check)
  python3 backtest.py list

Data: data-api.binance.vision (public spot klines, no key). Bybit's API is geo-blocked from the cloud,
so spot prices stand in for Bybit perps (close but not identical; no funding costs modelled).
"""
import argparse, json, math, sys, time, urllib.request

FEE = 0.00055      # taker fee per side (Bybit linear taker 0.055%)
SLIP = 0.0002      # slippage per side
INTERVAL_MS = {"1h": 3600_000, "4h": 14_400_000, "1d": 86_400_000}

# Gate a strategy must pass before it is shown to the owner.
GATE = {"min_trades": 30, "min_avg_r": 0.05, "min_profit_factor": 1.1, "max_drawdown_r": 15.0,
        "oos_min_avg_r": 0.0}


# ---------- data ----------
def fetch_klines(symbol, interval, days, end_ms=None):
    """Return [(open_time_ms, o, h, l, c)] oldest first, only closed bars."""
    step = INTERVAL_MS[interval]
    end_ms = end_ms or int(time.time() * 1000)
    start = end_ms - days * 86_400_000
    out = []
    while start < end_ms:
        url = (f"https://data-api.binance.vision/api/v3/klines?symbol={symbol}&interval={interval}"
               f"&startTime={start}&limit=1000")
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-backtest"}), timeout=20) as r:
            rows = json.load(r)
        if not rows:
            break
        for k in rows:
            if k[6] < end_ms:  # close time passed => bar closed
                out.append((k[0], float(k[1]), float(k[2]), float(k[3]), float(k[4])))
        start = rows[-1][0] + step
        if len(rows) < 1000:
            break
    return out


# ---------- indicators ----------
def ema(vals, n):
    k, out, e = 2 / (n + 1), [], None
    for v in vals:
        e = v if e is None else v * k + e * (1 - k)
        out.append(e)
    return out


def atr(bars, n=14):
    out, a, prev = [], None, None
    for _, o, h, l, c in bars:
        tr = h - l if prev is None else max(h - l, abs(h - prev), abs(l - prev))
        a = tr if a is None else (a * (n - 1) + tr) / n
        out.append(a); prev = c
    return out


def rsi(closes, n=14):
    out, ag, al = [None], None, None
    for i in range(1, len(closes)):
        d = closes[i] - closes[i - 1]
        g, l = max(d, 0), max(-d, 0)
        if ag is None:
            ag, al = g, l
        else:
            ag, al = (ag * (n - 1) + g) / n, (al * (n - 1) + l) / n
        out.append(100 if al == 0 else 100 - 100 / (1 + ag / al))
    return out


# ---------- strategies ----------
# Each returns per-bar signals: list of dicts or None. A signal is evaluated on bar i's CLOSE and
# filled at bar i+1's OPEN. Keys: side (+1/-1), stop_dist, target_r, exit_on (callable(i)->bool), max_bars.
def s_ema_9_21(bars, fast=9, slow=21, trend=200, atr_mult=1.5, target_r=3.0, max_bars=30):
    """Bybit bot STRATEGY.md: 9/21 EMA cross on 4h, 200 EMA trend filter, 1.5 ATR stop, 3R or cross-back,
    5-day time stop. Funding filter NOT modelled (no funding history here)."""
    c = [b[4] for b in bars]
    f, s, t, a = ema(c, fast), ema(c, slow), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        up = f[i - 1] <= s[i - 1] and f[i] > s[i]
        dn = f[i - 1] >= s[i - 1] and f[i] < s[i]
        if up and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars,
                      "exit_on": lambda j: f[j] < s[j]}
        elif dn and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars,
                      "exit_on": lambda j: f[j] > s[j]}
    return sig


def s_donchian_20(bars, n=20, atr_mult=2.0, target_r=3.0, max_bars=60):
    """Breakout: close above the prior 20-bar high (long) / below the low (short). 2 ATR stop, 3R target."""
    a = atr(bars)
    sig = [None] * len(bars)
    for i in range(max(n, 14), len(bars)):
        hi = max(b[2] for b in bars[i - n:i]); lo = min(b[3] for b in bars[i - n:i])
        if bars[i][4] > hi:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif bars[i][4] < lo:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_rsi_revert(bars, n=14, lo=30, hi=70, trend=200, atr_mult=1.5, target_r=1.5, max_bars=12):
    """Mean reversion with the trend: RSI(14) crosses back above 30 while price > 200 EMA (long), mirror for short."""
    c = [b[4] for b in bars]
    r, t, a = rsi(c, n), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if r[i - 1] is None:
            continue
        if r[i - 1] < lo <= r[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif r[i - 1] > hi >= r[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_trend_pullback(bars, fast=21, trend=1200, atr_mult=1.5, target_r=2.0, max_bars=30):
    """Trend pullback: price above the ~1d 200 EMA (4h EMA 1200), close dips to/below the 21 EMA then closes back
    above it (mirror for short). 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    f, t, a = ema(c, fast), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if c[i] > t[i] and c[i - 1] <= f[i - 1] and c[i] > f[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < t[i] and c[i - 1] >= f[i - 1] and c[i] < f[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_squeeze_breakout(bars, n=20, look=60, recent=5, atr_mult=1.5, target_r=3.0, max_bars=30):
    """Volatility squeeze breakout: ATR hit a 60-bar low within the last 5 bars, then a close outside the prior
    20-bar high/low. 1.5 ATR stop, 3R target."""
    a = atr(bars)
    sig = [None] * len(bars)
    for i in range(look + 14, len(bars)):
        sq = any(a[k] <= min(a[k - look + 1:k + 1]) for k in range(i - recent, i))
        if not sq:
            continue
        hi = max(b[2] for b in bars[i - n:i]); lo = min(b[3] for b in bars[i - n:i])
        if bars[i][4] > hi:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif bars[i][4] < lo:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_ema_9_21_daily(bars):
    """The bot's 9/21 rule on 1d bars (200 EMA filter, 1.5 ATR stop, 3R, 5-bar time stop). Run on 1d data."""
    return s_ema_9_21(bars, max_bars=5)


def s_ema_9_21_no_short(bars):
    """The bot's 9/21 rule, longs only (same filter, stops and exits)."""
    return [x if x and x["side"] == 1 else None for x in s_ema_9_21(bars)]


def s_donchian_55(bars, n=55, exit_n=20, atr_mult=2.0, max_bars=200):
    """Slow trend follow: close above the prior 55-bar high (long) / below the low (short), 2 ATR stop, exit when
    the close breaks the opposite 20-bar channel. No profit target."""
    a = atr(bars)
    c = [b[4] for b in bars]
    sig = [None] * len(bars)

    def lo_exit(j):  # long exit: close under the prior 20-bar low
        return c[j] < min(b[3] for b in bars[j - exit_n:j])

    def hi_exit(j):  # short exit: close over the prior 20-bar high
        return c[j] > max(b[2] for b in bars[j - exit_n:j])

    for i in range(max(n, 14), len(bars)):
        hi = max(b[2] for b in bars[i - n:i]); lo = min(b[3] for b in bars[i - n:i])
        if c[i] > hi:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars, "exit_on": lo_exit}
        elif c[i] < lo:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars, "exit_on": hi_exit}
    return sig


def s_rsi_revert_1h(bars):
    """`rsi_revert` unchanged, run on 1h bars for more trades."""
    return s_rsi_revert(bars)


def s_inside_bar_break(bars, trend=200, target_r=2.0, max_bars=10):
    """Daily inside bar: bar i-1 sits inside bar i-2; the next close beyond the inside bar's high (low), in the
    200 EMA's direction, enters. Stop at the other side of the inside bar, 2R target. Run on 1d data."""
    c = [b[4] for b in bars]
    t = ema(c, trend)
    sig = [None] * len(bars)
    for i in range(max(trend, 3), len(bars)):
        _, _, ph, pl, _ = bars[i - 1]
        _, _, gh, gl, _ = bars[i - 2]
        if not (ph < gh and pl > gl):
            continue
        if c[i] > ph and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": c[i] - pl, "target_r": target_r, "max_bars": max_bars}
        elif c[i] < pl and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": ph - c[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_weekly_open_bias(bars, trend=300, atr_mult=1.0, target_r=2.0, max_bars=18):
    """Long only: 4h close crosses above the week's open (Monday 00:00 UTC) while above the ~1d 50 EMA (4h EMA 300).
    1 ATR stop, 2R target, 3-day (18 bar) time stop."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    wk, wopen = None, None
    for i, b in enumerate(bars):
        day = b[0] // 86_400_000
        key = day - (day + 3) % 7          # Monday of this bar's week (epoch day 0 was a Thursday)
        if key != wk:
            wk, wopen = key, b[1]
        if i >= trend and c[i] > wopen >= c[i - 1] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_macd_zero_cross(bars, trend=200, atr_mult=2.0, target_r=3.0, max_bars=30):
    """MACD(12,26) line crosses zero in the 200 EMA's direction. 2 ATR stop, 3R target."""
    c = [b[4] for b in bars]
    m = [x - y for x, y in zip(ema(c, 12), ema(c, 26))]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if m[i - 1] <= 0 < m[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif m[i - 1] >= 0 > m[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_three_bar_reversal(bars, trend=200, target_r=2.0, max_bars=12):
    """Long only: three lower closes, then a close above the prior bar's high while above the 200 EMA.
    Stop under the lowest low of those bars, 2R target."""
    c = [b[4] for b in bars]
    t = ema(c, trend)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if c[i - 3] < c[i - 4] and c[i - 2] < c[i - 3] and c[i - 1] < c[i - 2] \
                and c[i] > bars[i - 1][2] and c[i] > t[i]:
            dist = c[i] - min(b[3] for b in bars[i - 3:i + 1])
            if dist > 0:
                sig[i] = {"side": 1, "stop_dist": dist, "target_r": target_r, "max_bars": max_bars}
    return sig


def s_atr_channel_break(bars, mid=50, mult=2.0, atr_mult=2.0, max_bars=100):
    """Keltner-style trend follow: close crosses beyond the 50 EMA +/- 2 ATR channel; exit when the close is back
    inside the channel. 2 ATR stop, no profit target."""
    c = [b[4] for b in bars]
    m, a = ema(c, mid), atr(bars)
    up = [x + mult * y for x, y in zip(m, a)]
    lo = [x - mult * y for x, y in zip(m, a)]
    sig = [None] * len(bars)
    for i in range(mid, len(bars)):
        if c[i] > up[i] and c[i - 1] <= up[i - 1]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] < up[j]}
        elif c[i] < lo[i] and c[i - 1] >= lo[i - 1]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] > lo[j]}
    return sig


def s_rsi_trend_hold(bars, n=14, enter=55, leave=45, trend=50, atr_mult=2.0, max_bars=100):
    """Long only: RSI(14) crosses above 55 while price is above the 50 EMA; exit when RSI drops under 45.
    2 ATR stop, no profit target."""
    c = [b[4] for b in bars]
    r, t, a = rsi(c, n), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if r[i - 1] is not None and r[i - 1] <= enter < r[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: r[j] < leave}
    return sig


def s_ema_9_21_wider_stop(bars):
    """The bot's 9/21 rule with a 3 ATR stop and a 2R target (tests whether its stops are too tight)."""
    return s_ema_9_21(bars, atr_mult=3.0, target_r=2.0)


def s_ma_ribbon(bars, atr_mult=1.5, target_r=2.0, max_bars=30):
    """Stacked 10/20/50 EMAs (long: 10>20>50, short: 10<20<50); a bar dips to the 20 EMA and closes back on the
    trend side of it. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    e10, e20, e50, a = ema(c, 10), ema(c, 20), ema(c, 50), atr(bars)
    sig = [None] * len(bars)
    for i in range(50, len(bars)):
        if e10[i] > e20[i] > e50[i] and bars[i][3] <= e20[i] < c[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif e10[i] < e20[i] < e50[i] and bars[i][2] >= e20[i] > c[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_range_fade(bars, n=20, edge=0.1, flat=1.0, atr_mult=1.5, max_bars=20):
    """Range fade: the 50 EMA is flat (moved less than 1 ATR over 20 bars) and the close sits in the outer 10% of the
    prior 20-bar range (without breaking it); fade toward the range middle. 1.5 ATR stop."""
    c = [b[4] for b in bars]
    m, a = ema(c, 50), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(n, 50) + 1, len(bars)):
        hi = max(b[2] for b in bars[i - n:i]); lo = min(b[3] for b in bars[i - n:i])
        rng = hi - lo
        if rng <= 0 or abs(m[i] - m[i - n]) >= flat * a[i]:
            continue
        mid = (hi + lo) / 2
        stop = atr_mult * a[i]
        if lo <= c[i] <= lo + edge * rng and (mid - c[i]) / stop >= 0.5:
            sig[i] = {"side": 1, "stop_dist": stop, "target_r": (mid - c[i]) / stop, "max_bars": max_bars}
        elif hi - edge * rng <= c[i] <= hi and (c[i] - mid) / stop >= 0.5:
            sig[i] = {"side": -1, "stop_dist": stop, "target_r": (c[i] - mid) / stop, "max_bars": max_bars}
    return sig


def s_weekend_filter(bars):
    """`donchian_55` with no entries from Friday 20:00 to Sunday 20:00 UTC (checked at the entry bar's open)."""
    sig = s_donchian_55(bars)
    for i, x in enumerate(sig):
        if not x or i + 1 >= len(bars):
            continue
        ts = bars[i + 1][0]
        wd, hour = ((ts // 86_400_000) + 3) % 7, (ts // 3_600_000) % 24     # Monday = 0
        if (wd == 4 and hour >= 20) or wd == 5 or (wd == 6 and hour < 20):
            sig[i] = None
    return sig


def s_bollinger_revert(bars, n=20, k=2.0, trend=200, atr_mult=1.5, target_r=3.0, max_bars=20):
    """Bollinger(20, 2) reversion with the trend: close under the lower band while above the 200 EMA (long), mirror
    for short; exit when the close returns to the 20-bar mean. 1.5 ATR stop, 3R cap."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    mean, sd = [None] * len(c), [None] * len(c)
    for i in range(n - 1, len(c)):
        w = c[i - n + 1:i + 1]
        m = sum(w) / n
        mean[i], sd[i] = m, (sum((x - m) ** 2 for x in w) / n) ** 0.5
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        if c[i] < mean[i] - k * sd[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] >= mean[j]}
        elif c[i] > mean[i] + k * sd[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] <= mean[j]}
    return sig


def s_ema_50_200_cross(bars, fast=50, slow=200, atr_mult=3.0, max_bars=300):
    """Golden/death cross: 50 EMA crosses the 200 EMA; exit on the cross back. 3 ATR stop, no profit target."""
    c = [b[4] for b in bars]
    f, s, a = ema(c, fast), ema(c, slow), atr(bars)
    sig = [None] * len(bars)
    for i in range(slow, len(bars)):
        if f[i - 1] <= s[i - 1] and f[i] > s[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: f[j] < s[j]}
        elif f[i - 1] >= s[i - 1] and f[i] < s[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: f[j] > s[j]}
    return sig


def s_rsi2_revert(bars, trend=200, lo=10, hi=90, atr_mult=1.5, max_bars=20):
    """Connors-style: RSI(2) under 10 while above the 200 EMA (long); over 90 while below it (short). Exit when RSI(2)
    is back over 60 (long) / under 40 (short). 1.5 ATR stop, no profit target."""
    c = [b[4] for b in bars]
    r, t, a = rsi(c, 2), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if r[i] is None:
            continue
        if r[i] < lo and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: r[j] > 60}
        elif r[i] > hi and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: r[j] < 40}
    return sig


def s_chandelier_trend(bars, n=22, atr_mult=3.0, max_bars=300):
    """Long only: close above the prior 22-bar high; exit when the close falls under the 22-bar high minus 3 ATR
    (chandelier exit). 3 ATR initial stop, no profit target."""
    c = [b[4] for b in bars]
    a = atr(bars)
    sig = [None] * len(bars)

    def chandelier(j):
        return c[j] < max(b[2] for b in bars[j - n + 1:j + 1]) - atr_mult * a[j]

    for i in range(max(n, 14), len(bars)):
        if c[i] > max(b[2] for b in bars[i - n:i]):
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": chandelier}
    return sig


def s_utc_open_range_break(bars, target_r=2.0, max_bars=6):
    """The first 4h bar of each UTC day (00:00) sets a range; the first later close beyond it that day enters. Stop at the
    other side of the range, 2R target, one day max. Run on 4h data."""
    sig = [None] * len(bars)
    day, hi, lo, fired = None, None, None, False
    for i, b in enumerate(bars):
        d, hour = b[0] // 86_400_000, (b[0] // 3_600_000) % 24
        if hour == 0:
            day, hi, lo, fired = d, b[2], b[3], False
            continue
        if day != d or fired or hi is None:
            continue
        c = b[4]
        if c > hi:
            sig[i] = {"side": 1, "stop_dist": c - lo, "target_r": target_r, "max_bars": max_bars}; fired = True
        elif c < lo:
            sig[i] = {"side": -1, "stop_dist": hi - c, "target_r": target_r, "max_bars": max_bars}; fired = True
    return sig


def s_fractal_break(bars, trend=200, atr_mult=1.5, target_r=2.0, max_bars=30):
    """Close beyond the last confirmed 5-bar swing high (long) / low (short), in the 200 EMA's direction. A swing is
    confirmed two bars after it forms. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    last_hi = last_lo = None
    for i in range(4, len(bars)):
        k = i - 2
        if all(bars[k][2] > bars[j][2] for j in (k - 2, k - 1, k + 1, k + 2)):
            last_hi = bars[k][2]
        if all(bars[k][3] < bars[j][3] for j in (k - 2, k - 1, k + 1, k + 2)):
            last_lo = bars[k][3]
        if i < trend:
            continue
        if last_hi is not None and c[i] > last_hi >= c[i - 1] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif last_lo is not None and c[i] < last_lo <= c[i - 1] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_rsi_revert_daily_filter(bars):
    """`rsi_revert` (4h) keeping only entries that agree with the previous completed day's RSI(14): longs when it is
    above 50, shorts when it is below 50."""
    day = [b[0] // 86_400_000 for b in bars]
    daily_close, order = {}, []
    for b, d in zip(bars, day):
        if d not in daily_close:
            order.append(d)
        daily_close[d] = b[4]
    r = rsi([daily_close[d] for d in order])
    prev = {d: (r[i - 1] if i >= 1 else None) for i, d in enumerate(order)}   # RSI as of the previous completed day
    sig = s_rsi_revert(bars)
    for i, x in enumerate(sig):
        p = prev[day[i]]
        if x and (p is None or (x["side"] == 1 and p <= 50) or (x["side"] == -1 and p >= 50)):
            sig[i] = None
    return sig


def s_range_thrust(bars, n=20, mult=2.0, trend=200, atr_mult=1.5, target_r=2.0, max_bars=12):
    """Momentum thrust: a bar whose range is over 2x the prior 20-bar average and closes in its top (bottom) 20%, in the
    200 EMA's direction. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    rng = [b[2] - b[3] for b in bars]
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        avg = sum(rng[i - n:i]) / n
        if avg <= 0 or rng[i] <= mult * avg:
            continue
        if c[i] >= bars[i][3] + 0.8 * rng[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] <= bars[i][3] + 0.2 * rng[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_inside_bar_break_4h(bars):
    """`inside_bar_break` unchanged, on 4h bars for more trades (the stop is the other side of the inside bar, 2R)."""
    return s_inside_bar_break(bars)


def s_bollinger_squeeze_break(bars, n=20, k=2.0, look=60, recent=5, trend=200, atr_mult=1.5, target_r=3.0, max_bars=30):
    """Bollinger(20,2) width at a 60-bar low within the last 5 bars, then a close outside the band in the 200 EMA's
    direction. 1.5 ATR stop, 3R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    mean, sd, width = [None] * len(c), [None] * len(c), [None] * len(c)
    for i in range(n - 1, len(c)):
        w = c[i - n + 1:i + 1]
        m = sum(w) / n
        mean[i], sd[i] = m, (sum((x - m) ** 2 for x in w) / n) ** 0.5
        width[i] = 2 * k * sd[i] / m
    sig = [None] * len(bars)
    for i in range(max(trend, n + look), len(bars)):
        if not any(width[j] <= min(width[j - look + 1:j + 1]) for j in range(i - recent, i)):
            continue
        if c[i] > mean[i] + k * sd[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < mean[i] - k * sd[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_ema_slope_flip(bars, n=21, trend=200, atr_mult=2.0, target_r=2.0, max_bars=30):
    """The 21 EMA's slope turns up (down) while price is above (below) the 200 EMA. 2 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    e, t, a = ema(c, n), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, 3), len(bars)):
        up_now, up_prev = e[i] - e[i - 1] > 0, e[i - 1] - e[i - 2] > 0
        if up_now and not up_prev and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif not up_now and up_prev and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_daily_prior_high_break(bars, trend=200, atr_mult=1.5, target_r=2.0, max_bars=10):
    """1d close above the prior day's high (below its low), in the 200 EMA's direction. 1.5 ATR stop, 2R target.
    Run on 1d data."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if c[i] > bars[i - 1][2] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < bars[i - 1][3] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_stoch_cross(bars, n=14, smooth=3, lo=20, hi=80, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """Slow stochastic(14,3) %K crosses up through 20 (down through 80), in the 200 EMA's direction. 1.5 ATR stop,
    2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    raw = [None] * len(bars)
    for i in range(n - 1, len(bars)):
        hh = max(b[2] for b in bars[i - n + 1:i + 1]); ll = min(b[3] for b in bars[i - n + 1:i + 1])
        raw[i] = 100 * (c[i] - ll) / (hh - ll) if hh > ll else 50.0
    k = [None] * len(bars)
    for i in range(n + smooth - 2, len(bars)):
        k[i] = sum(raw[i - smooth + 1:i + 1]) / smooth
    sig = [None] * len(bars)
    for i in range(max(trend, n + smooth), len(bars)):
        if k[i - 1] < lo <= k[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif k[i - 1] > hi >= k[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_ema_9_21_daily_trend_filter(bars, n=50):
    """The bot's 4h 9/21 rule, keeping longs only when the previous completed day closed above the 1d 50 EMA and shorts
    only when it closed below."""
    day = [b[0] // 86_400_000 for b in bars]
    daily_close, order = {}, []
    for b, d in zip(bars, day):
        if d not in daily_close:
            order.append(d)
        daily_close[d] = b[4]
    closes = [daily_close[d] for d in order]
    e = ema(closes, n)
    bias = {d: (None if i <= n else (1 if closes[i - 1] > e[i - 1] else -1)) for i, d in enumerate(order)}
    sig = s_ema_9_21(bars)
    for i, x in enumerate(sig):
        if x and bias[day[i]] != x["side"]:
            sig[i] = None
    return sig


def s_higher_low_structure(bars, atr_mult=1.5, target_r=2.0, max_bars=30):
    """Two rising 5-bar swing lows, then a close above the last swing high (long); two falling swing highs, then a close
    below the last swing low (short). A swing is confirmed two bars after it forms. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    a = atr(bars)
    sig = [None] * len(bars)
    highs, lows = [], []
    for i in range(4, len(bars)):
        k = i - 2
        if all(bars[k][2] > bars[j][2] for j in (k - 2, k - 1, k + 1, k + 2)):
            highs = (highs + [bars[k][2]])[-2:]
        if all(bars[k][3] < bars[j][3] for j in (k - 2, k - 1, k + 1, k + 2)):
            lows = (lows + [bars[k][3]])[-2:]
        if i < 14:
            continue
        if len(lows) == 2 and lows[1] > lows[0] and highs and c[i] > highs[-1] >= c[i - 1]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif len(highs) == 2 and highs[1] < highs[0] and lows and c[i] < lows[-1] <= c[i - 1]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_atr_expansion_pullback(bars, look=50, mult=1.5, recent=10, fast=21, trend=200, atr_mult=1.5, target_r=2.0,
                             max_bars=30):
    """ATR% went over 1.5x its prior 50-bar average within the last 10 bars, then a bar dips to the 21 EMA and closes
    back on the 200 EMA's side of it. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    f, t, a = ema(c, fast), ema(c, trend), atr(bars)
    pct = [x / y for x, y in zip(a, c)]
    hot = [i >= look and pct[i] > mult * sum(pct[i - look:i]) / look for i in range(len(bars))]
    sig = [None] * len(bars)
    for i in range(max(trend, look + recent), len(bars)):
        if not any(hot[i - recent:i]):
            continue
        if c[i] > t[i] and bars[i][3] <= f[i] < c[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < t[i] and bars[i][2] >= f[i] > c[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_donchian_20_1d(bars):
    """`donchian_20` unchanged, on 1d bars."""
    return s_donchian_20(bars)


def s_macd_signal_cross(bars, trend=200, atr_mult=2.0, target_r=2.0, max_bars=30):
    """MACD(12,26,9) line crosses above its signal line while below zero, above the 200 EMA (long); mirror for short.
    2 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    m = [x - y for x, y in zip(ema(c, 12), ema(c, 26))]
    s = ema(m, 9)
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if m[i - 1] <= s[i - 1] and m[i] > s[i] and m[i] < 0 and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif m[i - 1] >= s[i - 1] and m[i] < s[i] and m[i] > 0 and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_wick_reversal(bars, n=20, wick=2.0, trend=200, target_r=2.0, max_bars=20):
    """A bar making a new 20-bar low whose lower wick is over 2x its body, closing above the 200 EMA (long); mirror at a
    20-bar high below the 200 EMA. Stop at the end of the wick, 2R target."""
    c = [b[4] for b in bars]
    t = ema(c, trend)
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        _, o, h, l, close = bars[i]
        body = abs(close - o)
        low_wick, up_wick = min(o, close) - l, h - max(o, close)
        if l < min(b[3] for b in bars[i - n + 1:i]) and low_wick > wick * body and close > t[i] and close > l:
            sig[i] = {"side": 1, "stop_dist": close - l, "target_r": target_r, "max_bars": max_bars}
        elif h > max(b[2] for b in bars[i - n + 1:i]) and up_wick > wick * body and close < t[i] and h > close:
            sig[i] = {"side": -1, "stop_dist": h - close, "target_r": target_r, "max_bars": max_bars}
    return sig


def s_donchian_20_trend_filter(bars, trend=200):
    """`donchian_20` keeping only breakouts in the 200 EMA's direction."""
    c = [b[4] for b in bars]
    t = ema(c, trend)
    return [x if x and i >= trend and (c[i] - t[i]) * x["side"] > 0 else None for i, x in enumerate(s_donchian_20(bars))]


def s_outside_bar_trend(bars, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """A bar that engulfs the prior bar's range and closes in its top (bottom) quarter, in the 200 EMA's direction.
    1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        _, _, h, l, close = bars[i]
        if not (h > bars[i - 1][2] and l < bars[i - 1][3]):
            continue
        if close >= l + 0.75 * (h - l) and close > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif close <= l + 0.25 * (h - l) and close < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_close_streak_momentum(bars, streak=4, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """Four higher closes in a row above the 200 EMA (four lower closes below it for short). 1.5 ATR stop, 2R."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, streak), len(bars)):
        if c[i] > t[i] and all(c[j] > c[j - 1] for j in range(i - streak + 1, i + 1)):
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < t[i] and all(c[j] < c[j - 1] for j in range(i - streak + 1, i + 1)):
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_ema_9_21_session(bars, start=12, end=20):
    """The bot's 9/21 rule, keeping only entries whose fill bar opens from 12:00 up to 20:00 UTC."""
    sig = s_ema_9_21(bars)
    for i, x in enumerate(sig):
        if x and i + 1 < len(bars) and not start <= (bars[i + 1][0] // 3_600_000) % 24 < end:
            sig[i] = None
    return sig


def s_ema_20_reclaim(bars, n=20, wrong=10, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """After 10 closes on the wrong side of the 20 EMA, the first close back across it, in the 200 EMA's direction.
    1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    e, t, a = ema(c, n), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, wrong), len(bars)):
        if c[i] > e[i] and c[i] > t[i] and all(c[j] < e[j] for j in range(i - wrong, i)):
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < e[i] and c[i] < t[i] and all(c[j] > e[j] for j in range(i - wrong, i)):
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_nr7_break_1d(bars, n=7, trend=200, target_r=2.0, max_bars=10):
    """The prior 1d bar has the narrowest range of the last 7; a close beyond it, in the 200 EMA's direction, enters.
    Stop at its other side, 2R target. Run on 1d data."""
    c = [b[4] for b in bars]
    t = ema(c, trend)
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        _, _, h, l, _ = bars[i - 1]
        if h - l > min(b[2] - b[3] for b in bars[i - n:i]):
            continue
        if c[i] > h and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": c[i] - l, "target_r": target_r, "max_bars": max_bars}
        elif c[i] < l and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": h - c[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_rsi_50_reclaim(bars, n=14, trend=200, atr_mult=2.0, target_r=2.0, max_bars=30):
    """RSI(14) crosses back above 50 after having dipped under 40, above the 200 EMA (long); mirror: back below 50 after
    over 60, below the 200 EMA. 2 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    r, t, a = rsi(c, n), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    dipped = spiked = False
    for i in range(1, len(bars)):
        if r[i - 1] is not None:
            if dipped and r[i - 1] <= 50 < r[i]:
                if i >= trend and c[i] > t[i]:
                    sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
                dipped = False
            if spiked and r[i - 1] >= 50 > r[i]:
                if i >= trend and c[i] < t[i]:
                    sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
                spiked = False
        if r[i] < 40:
            dipped = True
        if r[i] > 60:
            spiked = True
    return sig


def s_donchian_20_time_stop(bars):
    """`donchian_20` with a 2R target and a 24-bar time stop."""
    return s_donchian_20(bars, target_r=2.0, max_bars=24)


def s_ema_9_21_trail(bars):
    """The bot's 9/21 entries and stop, but no 3R target: it also exits on a close across the 21 EMA."""
    c = [b[4] for b in bars]
    e = ema(c, 21)
    sig = s_ema_9_21(bars)
    for i, x in enumerate(sig):
        if x:
            side, back = x["side"], x["exit_on"]
            sig[i] = dict(x, target_r=1000.0,
                          exit_on=lambda j, side=side, back=back: back(j) or (c[j] - e[j]) * side < 0)
    return sig


def s_ema_50_pullback(bars, hold=20, trend=200, atr_mult=2.0, target_r=2.0, max_bars=30):
    """After 20 closes on one side of the 200 EMA, a bar dips to the 50 EMA and closes back on the trend side of it.
    2 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    m, t, a = ema(c, 50), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        window = range(i - hold, i)
        if bars[i][3] <= m[i] < c[i] and all(c[j] > t[j] for j in window) and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif bars[i][2] >= m[i] > c[i] and all(c[j] < t[j] for j in window) and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_bollinger_breakout_1d(bars, n=20, k=2.0, trend=200, atr_mult=1.5, target_r=3.0, max_bars=20):
    """1d close outside Bollinger(20,2), in the 200 EMA's direction. 1.5 ATR stop, 3R target. Run on 1d data."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        w = c[i - n + 1:i + 1]
        m = sum(w) / n
        sd = (sum((x - m) ** 2 for x in w) / n) ** 0.5
        if c[i] > m + k * sd and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < m - k * sd and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_two_bar_momentum(bars, mult=1.3, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """Two bars in a row, each with a range over 1.3x the ATR before them, closing the same way, in the 200 EMA's
    direction. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, 2), len(bars)):
        pair = (bars[i - 1], bars[i])
        if not all(b[2] - b[3] > mult * a[i - 2] for b in pair):
            continue
        if all(b[4] > b[1] for b in pair) and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif all(b[4] < b[1] for b in pair) and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_donchian_10_trend(bars, trend=200):
    """10-bar breakout in the 200 EMA's direction. 1.5 ATR stop, 2R target, 30-bar time stop."""
    c = [b[4] for b in bars]
    t = ema(c, trend)
    raw = s_donchian_20(bars, n=10, atr_mult=1.5, target_r=2.0, max_bars=30)
    return [x if x and i >= trend and (c[i] - t[i]) * x["side"] > 0 else None for i, x in enumerate(raw)]


def s_prior_week_break(bars, trend=200, atr_mult=2.0, target_r=3.0, max_bars=30):
    """Close crosses the previous week's (Monday 00:00 UTC) high or low, in the 200 EMA's direction. 2 ATR stop, 3R."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    wk = hi = lo = phi = plo = None
    for i, b in enumerate(bars):
        day = b[0] // 86_400_000
        key = day - (day + 3) % 7
        if key != wk:
            wk, phi, plo, hi, lo = key, hi, lo, b[2], b[3]
        else:
            hi, lo = max(hi, b[2]), min(lo, b[3])
        if i < trend or phi is None:
            continue
        if c[i] > phi >= c[i - 1] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < plo <= c[i - 1] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_atr_breakout_1d(bars, trend=200, atr_mult=1.5, target_r=3.0, max_bars=20):
    """1d close more than 1 ATR (as of the day before) above or below the prior close, in the 200 EMA's direction.
    1.5 ATR stop, 3R target. Run on 1d data."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        move = c[i] - c[i - 1]
        if move > a[i - 1] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif -move > a[i - 1] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_keltner_breakout_1d(bars, n=20, mult=2.0, trend=200, atr_mult=1.5, target_r=3.0, max_bars=20):
    """1d close outside the 20 EMA +/- 2 ATR, in the 200 EMA's direction. 1.5 ATR stop, 3R target. Run on 1d data."""
    c = [b[4] for b in bars]
    m, t, a = ema(c, n), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if c[i] > m[i] + mult * a[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < m[i] - mult * a[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_new_high_20_hold_1d(bars, n=20, trend=200, atr_mult=2.0, max_bars=100):
    """1d close at a 20-day closing high above the 200 EMA (low below it for short); exit on a close across the 10 EMA.
    2 ATR stop, no profit target. Run on 1d data."""
    c = [b[4] for b in bars]
    e, t, a = ema(c, 10), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        prior = c[i - n + 1:i]
        if c[i] > max(prior) and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] < e[j]}
        elif c[i] < min(prior) and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] > e[j]}
    return sig


def s_inside_week_break(bars, target_r=2.0, max_bars=20):
    """Last completed week (Monday 00:00 UTC) sits inside the one before; a daily close first crossing its high (low)
    enters. Stop at its other side, 2R target. Run on 1d data."""
    c = [b[4] for b in bars]
    sig = [None] * len(bars)
    weeks, key = [], None            # weeks: [high, low] per week, the last one still forming
    for i, b in enumerate(bars):
        day = b[0] // 86_400_000
        k = day - (day + 3) % 7
        if k != key:
            key = k
            weeks = (weeks + [[b[2], b[3]]])[-3:]
        else:
            weeks[-1] = [max(weeks[-1][0], b[2]), min(weeks[-1][1], b[3])]
        if i == 0 or len(weeks) < 3:
            continue
        (ph, pl), (h, l) = weeks[0], weeks[1]
        if not (h < ph and l > pl):
            continue
        if c[i] > h >= c[i - 1]:
            sig[i] = {"side": 1, "stop_dist": c[i] - l, "target_r": target_r, "max_bars": max_bars}
        elif c[i] < l <= c[i - 1]:
            sig[i] = {"side": -1, "stop_dist": h - c[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_ema_10_30_cross_1d(bars, trend=200, atr_mult=2.0, target_r=3.0, max_bars=60):
    """10/30 EMA cross on 1d in the 200 EMA's direction. 2 ATR stop, 3R target. Run on 1d data."""
    c = [b[4] for b in bars]
    f, s, t, a = ema(c, 10), ema(c, 30), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if f[i - 1] <= s[i - 1] and f[i] > s[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif f[i - 1] >= s[i - 1] and f[i] < s[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_three_day_thrust_1d(bars, trend=200, mult=2.0, atr_mult=1.5, target_r=2.0, max_bars=20):
    """Three 1d closes the same way, together more than 2 ATR, in the 200 EMA's direction. 1.5 ATR stop, 2R."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, 3), len(bars)):
        steps = [c[j] - c[j - 1] for j in range(i - 2, i + 1)]
        big = abs(c[i] - c[i - 3]) > mult * a[i - 3]
        if big and all(x > 0 for x in steps) and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif big and all(x < 0 for x in steps) and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_rsi_2_pullback_1d(bars, trend=200, lo=10, hi=90, atr_mult=2.0, max_bars=20):
    """1d RSI(2) under 10 above the 200 EMA (over 90 below it); exit on a close back across the 5-day average. 2 ATR
    stop, no profit target."""
    c = [b[4] for b in bars]
    r, t, a = rsi(c, 2), ema(c, trend), atr(bars)
    avg = [sum(c[max(0, i - 4):i + 1]) / min(i + 1, 5) for i in range(len(c))]
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if r[i] < lo and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] > avg[j]}
        elif r[i] > hi and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] < avg[j]}
    return sig


def s_ema_20_bounce_1d(bars, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """A 1d dip to the 20 EMA (after closing on the trend side of it) that closes back on that side, in the 200 EMA's
    direction. 1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    e, t, a = ema(c, 20), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if c[i - 1] > e[i - 1] and bars[i][3] <= e[i] < c[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i - 1] < e[i - 1] and bars[i][2] >= e[i] > c[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_three_bar_pullback_1d(bars, trend=200, atr_mult=2.0, target_r=2.0, max_bars=20):
    """Three 1d closes against the 200 EMA trend, then the first close back with it. 2 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(max(trend, 4), len(bars)):
        steps = [c[j] - c[j - 1] for j in range(i - 3, i)]
        if c[i] > t[i] and c[i] > c[i - 1] and all(x < 0 for x in steps):
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] < t[i] and c[i] < c[i - 1] and all(x > 0 for x in steps):
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_range_expansion_1d(bars, n=10, mult=2.0, trend=200, atr_mult=1.5, target_r=2.0, max_bars=20):
    """A 1d range over 2x the prior 10-day average that closes in its outer quarter, in the 200 EMA's direction.
    1.5 ATR stop, 2R target."""
    c = [b[4] for b in bars]
    t, a = ema(c, trend), atr(bars)
    rng = [b[2] - b[3] for b in bars]
    sig = [None] * len(bars)
    for i in range(max(trend, n), len(bars)):
        if rng[i] <= mult * sum(rng[i - n:i]) / n:
            continue
        if c[i] >= bars[i][3] + 0.75 * rng[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
        elif c[i] <= bars[i][3] + 0.25 * rng[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": target_r, "max_bars": max_bars}
    return sig


def s_ema_50_cross_1d(bars, trend=200, atr_mult=2.0, max_bars=100):
    """1d close crossing the 50 EMA in the 200 EMA's direction; exit when it crosses back. 2 ATR stop, no target."""
    c = [b[4] for b in bars]
    e, t, a = ema(c, 50), ema(c, trend), atr(bars)
    sig = [None] * len(bars)
    for i in range(trend, len(bars)):
        if c[i - 1] <= e[i - 1] and c[i] > e[i] and c[i] > t[i]:
            sig[i] = {"side": 1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] < e[j]}
        elif c[i - 1] >= e[i - 1] and c[i] < e[i] and c[i] < t[i]:
            sig[i] = {"side": -1, "stop_dist": atr_mult * a[i], "target_r": 1000.0, "max_bars": max_bars,
                      "exit_on": lambda j: c[j] > e[j]}
    return sig


STRATEGIES = {"ema_9_21": s_ema_9_21, "donchian_20": s_donchian_20, "rsi_revert": s_rsi_revert,
              "trend_pullback": s_trend_pullback, "squeeze_breakout": s_squeeze_breakout,
              "ema_9_21_daily": s_ema_9_21_daily, "ema_9_21_no_short": s_ema_9_21_no_short,
              "donchian_55": s_donchian_55, "rsi_revert_1h": s_rsi_revert_1h,
              "inside_bar_break": s_inside_bar_break, "weekly_open_bias": s_weekly_open_bias,
              "macd_zero_cross": s_macd_zero_cross, "three_bar_reversal": s_three_bar_reversal,
              "atr_channel_break": s_atr_channel_break, "rsi_trend_hold": s_rsi_trend_hold,
              "ema_9_21_wider_stop": s_ema_9_21_wider_stop, "ma_ribbon": s_ma_ribbon, "range_fade": s_range_fade,
              "weekend_filter": s_weekend_filter, "bollinger_revert": s_bollinger_revert,
              "ema_50_200_cross": s_ema_50_200_cross, "rsi2_revert": s_rsi2_revert,
              "chandelier_trend": s_chandelier_trend, "utc_open_range_break": s_utc_open_range_break,
              "fractal_break": s_fractal_break, "rsi_revert_daily_filter": s_rsi_revert_daily_filter,
              "range_thrust": s_range_thrust, "inside_bar_break_4h": s_inside_bar_break_4h,
              "bollinger_squeeze_break": s_bollinger_squeeze_break, "ema_slope_flip": s_ema_slope_flip, "daily_prior_high_break": s_daily_prior_high_break,
              "stoch_cross": s_stoch_cross, "ema_9_21_daily_trend_filter": s_ema_9_21_daily_trend_filter,
              "higher_low_structure": s_higher_low_structure, "atr_expansion_pullback": s_atr_expansion_pullback,
              "donchian_20_1d": s_donchian_20_1d, "macd_signal_cross": s_macd_signal_cross,
              "wick_reversal": s_wick_reversal, "donchian_20_trend_filter": s_donchian_20_trend_filter,
              "outside_bar_trend": s_outside_bar_trend, "close_streak_momentum": s_close_streak_momentum,
              "ema_9_21_session": s_ema_9_21_session, "ema_20_reclaim": s_ema_20_reclaim,
              "nr7_break_1d": s_nr7_break_1d, "rsi_50_reclaim": s_rsi_50_reclaim, "donchian_20_time_stop": s_donchian_20_time_stop,
              "ema_9_21_trail": s_ema_9_21_trail, "ema_50_pullback": s_ema_50_pullback, "bollinger_breakout_1d": s_bollinger_breakout_1d,
              "two_bar_momentum": s_two_bar_momentum, "donchian_10_trend": s_donchian_10_trend, "prior_week_break": s_prior_week_break,
              "atr_breakout_1d": s_atr_breakout_1d, "keltner_breakout_1d": s_keltner_breakout_1d, "new_high_20_hold_1d": s_new_high_20_hold_1d,
              "inside_week_break": s_inside_week_break, "ema_10_30_cross_1d": s_ema_10_30_cross_1d, "three_day_thrust_1d": s_three_day_thrust_1d,
              "rsi_2_pullback_1d": s_rsi_2_pullback_1d, "ema_20_bounce_1d": s_ema_20_bounce_1d, "three_bar_pullback_1d": s_three_bar_pullback_1d,
              "range_expansion_1d": s_range_expansion_1d, "ema_50_cross_1d": s_ema_50_cross_1d}
STRATEGY_INTERVAL = {"ema_9_21_daily": "1d", "rsi_revert_1h": "1h", "inside_bar_break": "1d",
                     "daily_prior_high_break": "1d", "donchian_20_1d": "1d", "nr7_break_1d": "1d", "bollinger_breakout_1d": "1d", "atr_breakout_1d": "1d",
                     "keltner_breakout_1d": "1d", "new_high_20_hold_1d": "1d",
                     "inside_week_break": "1d", "ema_10_30_cross_1d": "1d", "three_day_thrust_1d": "1d",
                     "rsi_2_pullback_1d": "1d", "ema_20_bounce_1d": "1d", "three_bar_pullback_1d": "1d",
                     "range_expansion_1d": "1d", "ema_50_cross_1d": "1d"}  # strategies that always need a specific bar size


# ---------- simulation ----------
def simulate(bars, signals, fee=FEE, slip=SLIP):
    """One position at a time. Stop checked before target inside a bar (conservative).
    Returns trades: dicts with entry_i, exit_i, side, r (after costs), reason."""
    trades, i, n = [], 0, len(bars)
    while i < n - 1:
        s = signals[i]
        if not s or s["stop_dist"] <= 0:
            i += 1; continue
        side, ei = s["side"], i + 1
        entry = bars[ei][1]
        stop = entry - side * s["stop_dist"]
        target = entry + side * s["target_r"] * s["stop_dist"]
        exit_px, reason, j = None, None, ei
        while j < n:
            _, o, h, l, c = bars[j]
            if (side == 1 and l <= stop) or (side == -1 and h >= stop):
                exit_px, reason = stop, "stop"; break
            if (side == 1 and h >= target) or (side == -1 and l <= target):
                exit_px, reason = target, "target"; break
            if s.get("exit_on") and s["exit_on"](j) and j + 1 < n:
                j += 1; exit_px, reason = bars[j][1], "signal"; break
            if j - ei + 1 >= s["max_bars"] and j + 1 < n:
                j += 1; exit_px, reason = bars[j][1], "time"; break
            j += 1
        if exit_px is None:
            break  # still open at the end of data: not counted
        gross = side * (exit_px - entry)
        cost = (entry + exit_px) * (fee + slip)
        trades.append({"entry_i": ei, "exit_i": j, "side": side, "entry": entry, "exit": exit_px,
                       "r": (gross - cost) / s["stop_dist"], "reason": reason, "t": bars[ei][0]})
        i = j  # next signal can come from the exit bar on
    return trades


def stats(trades):
    if not trades:
        return {"trades": 0, "win_rate": 0.0, "avg_r": 0.0, "total_r": 0.0, "profit_factor": 0.0, "max_drawdown_r": 0.0}
    rs = [t["r"] for t in trades]
    wins = [r for r in rs if r > 0]; losses = [-r for r in rs if r <= 0]
    peak = eq = dd = 0.0
    for r in rs:
        eq += r; peak = max(peak, eq); dd = max(dd, peak - eq)
    pf = (sum(wins) / sum(losses)) if losses and sum(losses) > 0 else (math.inf if wins else 0.0)
    return {"trades": len(rs), "win_rate": round(len(wins) / len(rs), 3), "avg_r": round(sum(rs) / len(rs), 3),
            "total_r": round(sum(rs), 2), "profit_factor": round(pf, 2) if pf != math.inf else 99.0,
            "max_drawdown_r": round(dd, 2)}


def gate(all_stats, oos_stats, g=GATE):
    """Return (passed, reasons_failed)."""
    why = []
    if all_stats["trades"] < g["min_trades"]: why.append(f"only {all_stats['trades']} trades (<{g['min_trades']})")
    if all_stats["avg_r"] < g["min_avg_r"]: why.append(f"avg {all_stats['avg_r']}R after costs (<{g['min_avg_r']})")
    if all_stats["profit_factor"] < g["min_profit_factor"]: why.append(f"profit factor {all_stats['profit_factor']} (<{g['min_profit_factor']})")
    if all_stats["max_drawdown_r"] > g["max_drawdown_r"]: why.append(f"drawdown {all_stats['max_drawdown_r']}R (>{g['max_drawdown_r']})")
    if oos_stats["trades"] and oos_stats["avg_r"] < g["oos_min_avg_r"]: why.append(f"lost money in the newest 30% ({oos_stats['avg_r']}R/trade)")
    return (not why), why


def backtest(name, data_by_symbol):
    fn = STRATEGIES[name]
    all_t, oos_t = [], []
    per = {}
    for sym, bars in data_by_symbol.items():
        t = simulate(bars, fn(bars))
        cut = int(len(bars) * 0.7)
        per[sym] = stats(t)
        all_t += t; oos_t += [x for x in t if x["entry_i"] >= cut]
    all_t.sort(key=lambda x: x["t"]); oos_t.sort(key=lambda x: x["t"])
    a, o = stats(all_t), stats(oos_t)
    ok, why = gate(a, o)
    return {"strategy": name, "doc": (fn.__doc__ or "").strip(), "all": a, "out_of_sample": o, "per_symbol": per,
            "passed": ok, "failed_because": why}


def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list")
    r = sub.add_parser("run")
    r.add_argument("--strategy", action="append", default=[])
    r.add_argument("--all", action="store_true")
    r.add_argument("--symbols", default="BTCUSDT,ETHUSDT,SOLUSDT")
    r.add_argument("--interval", default="4h", choices=list(INTERVAL_MS))
    r.add_argument("--days", type=int, default=730)
    r.add_argument("--end-days-ago", type=int, default=0,
                   help="end the window this many days ago (e.g. --days 730 --end-days-ago 730 = the 2 years before the last 2)")
    r.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if a.cmd == "list":
        for k, f in STRATEGIES.items():
            print(f"{k}: {(f.__doc__ or '').strip().splitlines()[0]}")
        return 0
    names = list(STRATEGIES) if a.all else (a.strategy or ["ema_9_21"])
    end_ms = int(time.time() * 1000) - a.end_days_ago * 86_400_000
    data = {s: fetch_klines(s, a.interval, a.days, end_ms) for s in a.symbols.split(",")}
    syms = a.symbols.split(",")
    extra = {}  # bars for strategies that need another interval
    res = []
    for n in names:
        iv = STRATEGY_INTERVAL.get(n, a.interval)
        if iv != a.interval and iv not in extra:
            extra[iv] = {s: fetch_klines(s, iv, a.days, end_ms) for s in syms}
        res.append(backtest(n, data if iv == a.interval else extra[iv]))
    meta = {"interval": a.interval, "days": a.days, "end_days_ago": a.end_days_ago, "bars": {s: len(b) for s, b in data.items()},
            "costs": f"{FEE*100:.3f}% fee + {SLIP*100:.2f}% slippage per side", "source": "Binance spot (public)",
            "gate": GATE, "note": "Past data, not a prediction. Research only."}
    if a.json:
        print(json.dumps({"meta": meta, "results": res}, indent=1)); return 0
    print(f"{a.interval} bars, {a.days} days, {meta['costs']}. Past data, not a prediction.")
    for x in res:
        s, o = x["all"], x["out_of_sample"]
        tag = "PASS" if x["passed"] else "FAIL"
        print(f"[{tag}] {x['strategy']}: {s['trades']} trades, win {s['win_rate']*100:.0f}%, avg {s['avg_r']}R, "
              f"total {s['total_r']}R, PF {s['profit_factor']}, max DD {s['max_drawdown_r']}R | newest 30%: "
              f"{o['trades']} trades, avg {o['avg_r']}R")
        for w in x["failed_because"]:
            print(f"    - {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

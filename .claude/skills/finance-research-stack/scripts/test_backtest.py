import os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
import backtest as bt


def bar(t, o, h, l, c):
    return (t, float(o), float(h), float(l), float(c))


class T(unittest.TestCase):
    def test_ema_constant(self):
        self.assertAlmostEqual(bt.ema([5] * 10, 3)[-1], 5)

    def test_long_hits_target_with_costs(self):
        bars = [bar(0, 100, 100, 100, 100), bar(1, 100, 101, 99.5, 100), bar(2, 100, 112, 99.9, 111)]
        sig = [{"side": 1, "stop_dist": 2.0, "target_r": 3.0, "max_bars": 10}, None, None]
        t = bt.simulate(bars, sig, fee=0, slip=0)
        self.assertEqual(t[0]["reason"], "target"); self.assertAlmostEqual(t[0]["r"], 3.0)
        t2 = bt.simulate(bars, sig)
        self.assertLess(t2[0]["r"], 3.0)  # costs reduce R

    def test_stop_wins_tie(self):
        bars = [bar(0, 100, 100, 100, 100), bar(1, 100, 110, 90, 100)]
        sig = [{"side": 1, "stop_dist": 2.0, "target_r": 3.0, "max_bars": 10}, None]
        t = bt.simulate(bars, sig, fee=0, slip=0)
        self.assertEqual(t[0]["reason"], "stop"); self.assertAlmostEqual(t[0]["r"], -1.0)

    def test_short_and_time_stop(self):
        bars = [bar(i, 100, 100.5, 99.5, 100) for i in range(6)]
        sig = [{"side": -1, "stop_dist": 2.0, "target_r": 3.0, "max_bars": 2}] + [None] * 5
        t = bt.simulate(bars, sig, fee=0, slip=0)
        self.assertEqual(t[0]["reason"], "time"); self.assertAlmostEqual(t[0]["r"], 0.0)

    def test_open_trade_at_end_not_counted(self):
        bars = [bar(0, 100, 100, 100, 100), bar(1, 100, 101, 99, 100)]
        sig = [{"side": 1, "stop_dist": 5.0, "target_r": 3.0, "max_bars": 10}, None]
        self.assertEqual(bt.simulate(bars, sig), [])

    def test_stats_and_gate(self):
        tr = [{"r": 2.0}, {"r": -1.0}, {"r": -1.0}, {"r": 2.0}]
        s = bt.stats(tr)
        self.assertEqual(s["trades"], 4); self.assertEqual(s["win_rate"], 0.5)
        self.assertEqual(s["avg_r"], 0.5); self.assertEqual(s["profit_factor"], 2.0); self.assertEqual(s["max_drawdown_r"], 2.0)
        ok, why = bt.gate(s, s)
        self.assertFalse(ok); self.assertTrue(any("trades" in w for w in why))
        ok, _ = bt.gate(bt.stats(tr * 10), bt.stats(tr))
        self.assertTrue(ok)

    def test_gate_fails_on_oos_loss(self):
        good = bt.stats([{"r": 2.0}, {"r": -1.0}] * 20)
        bad = bt.stats([{"r": -1.0}] * 5)
        ok, why = bt.gate(good, bad)
        self.assertFalse(ok); self.assertTrue(any("newest" in w for w in why))

    def test_strategies_run_on_synthetic(self):
        import math
        bars = [bar(i, 100 + 10 * math.sin(i / 15), 101 + 10 * math.sin(i / 15), 99 + 10 * math.sin(i / 15),
                    100 + 10 * math.sin((i + 1) / 15)) for i in range(600)]
        for name, fn in bt.STRATEGIES.items():
            t = bt.simulate(bars, fn(bars))
            self.assertIsInstance(t, list, name)
            for x in t:
                self.assertLess(x["entry_i"], x["exit_i"] + 1)


class NewIdeas(unittest.TestCase):
    def test_trend_pullback_long_signal(self):
        # steady uptrend, then one dip below the 21 EMA and a close back above it
        closes = [100 + 0.5 * i for i in range(1300)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        bars[1250] = bar(1250, 700, 701, 650, 660)   # sharp dip below the fast EMA
        bars[1251] = bar(1251, 660, 800, 659, 790)   # closes back above it
        sig = bt.s_trend_pullback(bars)
        self.assertIsNotNone(sig[1251]); self.assertEqual(sig[1251]["side"], 1)
        self.assertEqual(sig[1251]["target_r"], 2.0)
        self.assertIsNone(sig[1000])

    def test_squeeze_breakout_signals_after_quiet_then_break(self):
        import math
        bars = [bar(i, 100, 100 + 6 + 4 * math.sin(i / 7), 100 - 6 - 4 * math.sin(i / 7), 100) for i in range(150)]
        bars += [bar(150 + k, 100, 100.2, 99.8, 100) for k in range(40)]   # ATR decays to a low
        bars.append(bar(190, 100, 103, 99.9, 102.5))                       # close above the 20-bar high
        sig = bt.s_squeeze_breakout(bars)
        self.assertIsNotNone(sig[190]); self.assertEqual(sig[190]["side"], 1)
        self.assertIsNone(sig[100])

    def test_ema_9_21_daily_uses_5_bar_time_stop_and_1d(self):
        self.assertEqual(bt.STRATEGY_INTERVAL["ema_9_21_daily"], "1d")
        closes = [100 + i * 0.3 for i in range(400)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        for s in bt.s_ema_9_21_daily(bars):
            if s:
                self.assertEqual(s["max_bars"], 5)


class NewIdeas2(unittest.TestCase):
    def test_no_short_only_keeps_longs(self):
        import math
        base = [100 + 0.1 * i if i < 750 else 175 - 0.15 * (i - 750) for i in range(1500)]   # up, then down
        closes = [b + 4 * math.sin(i / 4) for i, b in enumerate(base)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        full = [x for x in bt.s_ema_9_21(bars) if x]
        part = [x for x in bt.s_ema_9_21_no_short(bars) if x]
        self.assertTrue(any(x["side"] == -1 for x in full))
        self.assertTrue(part and all(x["side"] == 1 for x in part))

    def test_donchian_55_breakout_and_channel_exit(self):
        bars = [bar(i, 100, 101, 99, 100) for i in range(80)]
        bars.append(bar(80, 100, 106, 100, 105))          # close above the 55-bar high
        bars += [bar(81 + k, 105 + k, 106 + k, 104 + k, 105.5 + k) for k in range(5)]
        bars.append(bar(86, 108, 108, 90, 91))            # close under the 20-bar low
        bars += [bar(87 + k, 91, 92, 90, 91) for k in range(3)]
        sig = bt.s_donchian_55(bars)
        self.assertEqual(sig[80]["side"], 1)
        self.assertIsNone(sig[60])
        self.assertFalse(sig[80]["exit_on"](82)); self.assertTrue(sig[80]["exit_on"](86))

    def test_rsi_revert_1h_runs_on_1h(self):
        self.assertEqual(bt.STRATEGY_INTERVAL["rsi_revert_1h"], "1h")
        self.assertEqual(bt.INTERVAL_MS["1h"], 3600_000)


class NewIdeas3(unittest.TestCase):
    def test_inside_bar_break_long_and_short(self):
        base = [bar(i, 100 + 0.5 * i, 101 + 0.5 * i, 99 + 0.5 * i, 100 + 0.5 * i) for i in range(260)]
        base[255] = bar(255, 230, 240, 220, 235)          # mother bar
        base[256] = bar(256, 232, 236, 225, 233)          # inside bar
        base[257] = bar(257, 233, 245, 232, 242)          # closes above the inside bar's high, uptrend
        sig = bt.s_inside_bar_break(base)
        self.assertEqual(sig[257]["side"], 1)
        self.assertAlmostEqual(sig[257]["stop_dist"], 242 - 225)
        self.assertEqual(bt.STRATEGY_INTERVAL["inside_bar_break"], "1d")
        down = [bar(i, 400 - 0.5 * i, 401 - 0.5 * i, 399 - 0.5 * i, 400 - 0.5 * i) for i in range(260)]
        down[255] = bar(255, 270, 280, 260, 265)
        down[256] = bar(256, 268, 275, 262, 266)
        down[257] = bar(257, 266, 267, 250, 252)
        self.assertEqual(bt.s_inside_bar_break(down)[257]["side"], -1)

    def test_weekly_open_bias_crosses_week_open_in_uptrend(self):
        day = 86_400_000
        monday = (20 * 7 + 4) * day      # epoch day 144 = a Monday (day % 7 == 4 is Monday)
        bars = []
        for i in range(400):
            t0 = monday - 400 * 4 * 3_600_000 + i * 14_400_000
            c = 100 + 0.05 * i
            bars.append((t0, c, c + 0.5, c - 0.5, c))
        wk_start = [i for i, b in enumerate(bars) if (b[0] // day - (b[0] // day + 3) % 7) * day == b[0] - b[0] % day and (b[0] // day + 3) % 7 == 0 and b[0] % day == 0]
        self.assertTrue(wk_start)
        k = wk_start[-2]                                   # a Monday 00:00 bar well inside the data
        bars[k] = (bars[k][0], 120.0, 120.5, 100.0, 105.0)  # week opens high...
        bars[k + 1] = (bars[k + 1][0], 105.0, 125.0, 104.0, 124.0)  # ...then closes above the week open
        sig = bt.s_weekly_open_bias(bars)
        self.assertEqual(sig[k + 1]["side"], 1)
        self.assertEqual(sig[k + 1]["max_bars"], 18)
        self.assertTrue(all(x is None or x["side"] == 1 for x in sig))

    def test_macd_zero_cross_up_in_uptrend(self):
        import math
        closes = [100 + 0.05 * i + 4 * math.sin(i / 5) for i in range(800)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        sig = [x for x in bt.s_macd_zero_cross(bars) if x]
        self.assertTrue(sig)
        self.assertTrue(all(x["target_r"] == 3.0 for x in sig))
        self.assertTrue(sum(x["side"] == 1 for x in sig) > sum(x["side"] == -1 for x in sig))


class NewIdeas4(unittest.TestCase):
    def test_three_bar_reversal_long(self):
        closes = [100 + 0.5 * i for i in range(300)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        for k, c in zip((250, 251, 252), (224, 222, 220)):      # three lower closes (bar 249 closed at 224.5)
            bars[k] = bar(k, c + 1, c + 1.5, c - 1, c)
        bars[253] = bar(253, 221, 231, 220, 230)                # closes above the prior bar's high (221.5)
        sig = bt.s_three_bar_reversal(bars)
        self.assertEqual(sig[253]["side"], 1)
        self.assertAlmostEqual(sig[253]["stop_dist"], 230 - 219)   # lowest low of bars 250..253 is 219
        self.assertTrue(all(x is None or x["side"] == 1 for x in sig))

    def test_atr_channel_break_enters_on_cross_and_exits_inside(self):
        bars = [bar(i, 100, 100.5, 99.5, 100) for i in range(120)]
        bars.append(bar(120, 100, 110, 100, 109))               # close far above the upper band
        bars += [bar(121 + k, 100, 100.5, 99.5, 100) for k in range(5)]   # back inside
        sig = bt.s_atr_channel_break(bars)
        self.assertEqual(sig[120]["side"], 1)
        self.assertEqual(sig[120]["target_r"], 1000.0)
        self.assertTrue(sig[120]["exit_on"](122))

    def test_rsi_trend_hold_long_only_with_rsi_exit(self):
        closes = [100 + 0.3 * i for i in range(100)]
        closes += [closes[-1] - 1.5 * (k + 1) for k in range(5)] + [closes[-1] - 7.5 + 1.5 * (k + 1) for k in range(30)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = [x for x in bt.s_rsi_trend_hold(bars) if x]
        self.assertTrue(sig)
        self.assertTrue(all(x["side"] == 1 for x in sig))
        self.assertTrue(callable(sig[0]["exit_on"]))


class NewIdeas5(unittest.TestCase):
    def test_wider_stop_changes_only_stop_and_target(self):
        import math
        base = [100 + 0.1 * i if i < 750 else 175 - 0.15 * (i - 750) for i in range(1500)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate([b + 4 * math.sin(i / 4) for i, b in enumerate(base)])]
        std = [x for x in bt.s_ema_9_21(bars) if x]
        wide = [x for x in bt.s_ema_9_21_wider_stop(bars) if x]
        self.assertEqual(len(std), len(wide))
        self.assertAlmostEqual(wide[0]["stop_dist"], 2 * std[0]["stop_dist"])
        self.assertEqual(wide[0]["target_r"], 2.0)

    def test_ma_ribbon_long_on_touch_of_20_ema(self):
        closes = [100 + 0.5 * i for i in range(200)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        bars[150] = bar(150, 174, 175, 150, 176)       # low dips under the 20 EMA, closes back above it
        sig = bt.s_ma_ribbon(bars)
        self.assertEqual(sig[150]["side"], 1)
        self.assertEqual(sig[150]["target_r"], 2.0)
        self.assertTrue(all(x is None or x["side"] == 1 for x in sig))   # a steady uptrend has no short setups

    def test_range_fade_long_at_range_low_targets_the_middle(self):
        import math
        bars = [bar(i, 100, 100.5 + 4.5 * math.sin(i / 3), 99.5 + 4.5 * math.sin(i / 3), 100 + 4.5 * math.sin(i / 3)) for i in range(120)]
        bars.append(bar(120, 96, 96.2, 94.9, 95.4))        # close at the bottom of the range
        sig = bt.s_range_fade(bars)
        s = sig[120]
        self.assertIsNotNone(s); self.assertEqual(s["side"], 1)
        hi = max(b[2] for b in bars[100:120]); lo = min(b[3] for b in bars[100:120])
        self.assertAlmostEqual(s["target_r"] * s["stop_dist"], (hi + lo) / 2 - 95.4)


class NewIdeas6(unittest.TestCase):
    def test_weekend_filter_blocks_weekend_entries_only(self):
        day = 86_400_000
        monday0 = 144 * day                                   # epoch day 144 is a Monday
        bars = []
        for i in range(200):
            t0 = monday0 + i * 14_400_000
            bars.append((t0, 100.0, 101.0, 99.0, 100.0))
        def breakout_at(k):
            b = list(bars)
            b[k] = (b[k][0], 100.0, 110.0, 100.0, 109.0)
            return b
        outcomes = set()
        for k in (60 + 32, 60 + 59, 60 + 113):      # entry bars on a weekday, a weekend and another day
            b = breakout_at(k)
            ts = b[k + 1][0]
            wd, hour = ((ts // day) + 3) % 7, (ts // 3_600_000) % 24      # Monday = 0
            blocked = (wd == 4 and hour >= 20) or wd == 5 or (wd == 6 and hour < 20)
            full, filt = bt.s_donchian_55(b), bt.s_weekend_filter(b)
            self.assertIsNotNone(full[k])
            self.assertEqual(filt[k] is None, blocked)
            outcomes.add(blocked)
        self.assertEqual(outcomes, {True, False})     # the test must exercise both a blocked and an allowed entry

    def test_bollinger_revert_long_below_lower_band_in_uptrend(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[290] = bar(290, 186, 186.5, 170, 171)            # sharp drop under the lower band, still above 200 EMA
        sig = bt.s_bollinger_revert(bars)
        self.assertEqual(sig[290]["side"], 1)
        self.assertTrue(callable(sig[290]["exit_on"]))
        self.assertTrue(all(x is None or x["side"] == 1 for x in sig))

    def test_ema_50_200_cross_up(self):
        closes = [200 - 0.3 * i for i in range(300)] + [110 + 1.0 * k for k in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_ema_50_200_cross(bars)
        longs = [i for i, x in enumerate(sig) if x and x["side"] == 1]
        self.assertTrue(longs)
        self.assertEqual(sig[longs[0]]["target_r"], 1000.0)


class NewIdeas7(unittest.TestCase):
    def test_rsi2_revert_long_after_sharp_dip_in_uptrend(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        for k, c in zip((290, 291, 292), (183, 180, 177)):      # a quick 3-bar drop, still above the 200 EMA
            bars[k] = bar(k, c + 3, c + 3.5, c - 0.5, c)
        sig = bt.s_rsi2_revert(bars)
        dips = [i for i in (290, 291, 292) if sig[i]]
        self.assertTrue(dips and all(sig[i]["side"] == 1 for i in dips))
        self.assertTrue(sig[dips[0]]["exit_on"](299))             # RSI(2) is back above 60 after the recovery
        self.assertTrue(all(x is None or x["side"] == 1 for x in sig))

    def test_chandelier_breakout_then_exit_on_drop(self):
        bars = [bar(i, 100, 101, 99, 100) for i in range(60)]
        bars.append(bar(60, 100, 106, 100, 105))                # close above the prior 22-bar high
        bars += [bar(61 + k, 105 + k, 106 + k, 104 + k, 105.5 + k) for k in range(8)]
        bars.append(bar(69, 113, 113, 95, 96))                  # collapse under the chandelier line
        sig = bt.s_chandelier_trend(bars)
        self.assertEqual(sig[60]["side"], 1)
        self.assertFalse(sig[60]["exit_on"](65)); self.assertTrue(sig[60]["exit_on"](69))
        self.assertIsNone(sig[30])

    def test_utc_open_range_break_once_per_day_stop_at_far_side(self):
        day = 86_400_000
        base = 144 * day
        bars = []
        for d in range(3):
            for h in range(6):
                t0 = base + d * day + h * 14_400_000
                bars.append((t0, 100.0, 101.0, 99.0, 100.0))
        bars[1] = (bars[1][0], 100.0, 104.0, 100.0, 103.0)       # day 0: close above the 00:00 bar's high
        bars[2] = (bars[2][0], 103.0, 106.0, 102.0, 105.0)       # day 0: a second break must not signal again
        bars[7] = (bars[7][0], 100.0, 100.5, 96.0, 97.0)         # day 1: close below the range low
        sig = bt.s_utc_open_range_break(bars)
        self.assertEqual(sig[1]["side"], 1); self.assertAlmostEqual(sig[1]["stop_dist"], 103 - 99)
        self.assertIsNone(sig[2])
        self.assertEqual(sig[7]["side"], -1); self.assertAlmostEqual(sig[7]["stop_dist"], 101 - 97)
        self.assertEqual(sig[1]["target_r"], 2.0)


class NewIdeas8(unittest.TestCase):
    def test_fractal_break_long_above_confirmed_swing_high(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[250] = bar(250, 175, 190, 175, 176)               # swing high 190 (its neighbours are all lower)
        bars[251] = bar(251, 176, 177, 174, 175)
        bars[252] = bar(252, 175, 177, 174, 176)               # confirmed here (two bars later)
        bars[253] = bar(253, 176, 192, 175, 191)               # first close above the swing high
        sig = bt.s_fractal_break(bars)
        self.assertEqual(sig[253]["side"], 1)
        self.assertIsNone(sig[252])
        self.assertEqual(sig[253]["target_r"], 2.0)

    def test_rsi_revert_daily_filter_only_removes_signals(self):
        import math
        closes = [100 + 6 * math.sin(i / 20) + 3 * math.sin(i / 2.3) + 0.1 * i for i in range(2400)]
        bars = [(i * 14_400_000, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        base, filt = bt.s_rsi_revert(bars), bt.s_rsi_revert_daily_filter(bars)
        self.assertTrue(any(base))
        for b, f in zip(base, filt):
            self.assertTrue(f is None or f is b or f == b)
        self.assertLess(sum(1 for f in filt if f), sum(1 for b in base if b))     # the daily RSI filter removes some

    def test_range_thrust_long_on_wide_bar_closing_high(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 184, 194, 183, 193.5)             # range 11 vs about 1 average, closes in the top 5%
        sig = bt.s_range_thrust(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertTrue(all(x is None or x["side"] == 1 for x in sig))


class NewIdeas9(unittest.TestCase):
    def test_inside_bar_break_4h_matches_1d_logic(self):
        base = [bar(i, 100 + 0.5 * i, 101 + 0.5 * i, 99 + 0.5 * i, 100 + 0.5 * i) for i in range(260)]
        base[255] = bar(255, 230, 240, 220, 235)
        base[256] = bar(256, 232, 236, 225, 233)
        base[257] = bar(257, 233, 245, 232, 242)
        self.assertEqual(bt.s_inside_bar_break_4h(base), bt.s_inside_bar_break(base))
        self.assertNotIn("inside_bar_break_4h", bt.STRATEGY_INTERVAL)      # runs on the default 4h bars

    def test_bollinger_squeeze_break_after_quiet_spell(self):
        import math
        closes = [100 + 0.2 * i + 3 * math.sin(i / 3) for i in range(260)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        for k in range(200, 250):                                # a quiet spell: the band width falls to a low
            c = 100 + 0.2 * 200 + 0.02 * (k - 200)
            bars[k] = bar(k, c, c + 0.2, c - 0.2, c)
        bars[250] = bar(250, 140, 150, 140, 149)                 # a close far above the upper band
        sig = bt.s_bollinger_squeeze_break(bars)
        self.assertEqual(sig[250]["side"], 1)
        self.assertEqual(sig[250]["target_r"], 3.0)
        self.assertIsNone(sig[210])

    def test_ema_slope_flip_long_when_slope_turns_up_above_200(self):
        closes = [100 + 0.3 * i for i in range(300)]
        for k in range(250, 256):
            closes[k] = closes[249] - 2 * (k - 249)              # a dip makes the 21 EMA slope down
        for k in range(256, 300):
            closes[k] = closes[255] + 1.5 * (k - 255)            # then a rally turns it up again
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_ema_slope_flip(bars)
        flips = [i for i in range(250, 300) if sig[i] and sig[i]["side"] == 1]
        self.assertTrue(flips)
        self.assertEqual(sig[flips[0]]["target_r"], 2.0)


class NewIdeas10(unittest.TestCase):
    def test_daily_prior_high_break(self):
        self.assertEqual(bt.STRATEGY_INTERVAL["daily_prior_high_break"], "1d")
        closes = [100 + 0.3 * i for i in range(260)]
        bars = [bar(i, c, c + 0.1, c - 0.1, c) for i, c in enumerate(closes)]   # every close beats the prior high
        sig = bt.s_daily_prior_high_break(bars)
        self.assertEqual(sig[250]["side"], 1)
        self.assertIsNone(sig[100])
        flat = [bar(i, 100, 101, 99, 100) for i in range(260)]
        self.assertFalse(any(bt.s_daily_prior_high_break(flat)))

    def test_stoch_cross_long_after_dip_in_uptrend(self):
        closes = [100 + 0.3 * i for i in range(300)]
        for k in range(270, 278):
            closes[k] = closes[269] - 2 * (k - 269)              # dip pushes %K under 20
        for k in range(278, 300):
            closes[k] = closes[277] + 2 * (k - 277)              # recovery crosses back up
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_stoch_cross(bars)
        longs = [i for i in range(278, 300) if sig[i] and sig[i]["side"] == 1]
        self.assertEqual(len(longs), 1)

    def test_daily_trend_filter_drops_signals_against_the_daily_bias(self):
        import math
        base = [100 + 0.1 * i if i < 900 else 190 - 0.15 * (i - 900) for i in range(1800)]
        bars = [(i * 14_400_000, c, c + 1, c - 1, c) for i, c in enumerate([b + 4 * math.sin(i / 4) for i, b in enumerate(base)])]
        full, filt = bt.s_ema_9_21(bars), bt.s_ema_9_21_daily_trend_filter(bars)
        self.assertLess(sum(1 for x in filt if x), sum(1 for x in full if x))
        for f, x in zip(filt, full):
            if f:
                self.assertEqual(f["side"], x["side"])


class NewIdeas11(unittest.TestCase):
    def test_higher_low_structure_long(self):
        bars = [bar(i, 100, 101, 99, 100) for i in range(60)]
        bars[20] = bar(20, 100, 101, 90, 100)          # first swing low
        bars[30] = bar(30, 100, 101, 94, 100)          # higher swing low
        bars[40] = bar(40, 100, 108, 99, 100)          # swing high at 108
        bars[45] = bar(45, 101, 111, 100, 110)         # close above it
        sig = bt.s_higher_low_structure(bars)
        self.assertEqual(sig[45]["side"], 1)
        self.assertIsNone(sig[44])
        self.assertEqual(sig[45]["target_r"], 2.0)

    def test_atr_expansion_pullback_long(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        for k in range(270, 274):                       # wide bars: ATR% jumps well above its 50-bar average
            bars[k] = bar(k, closes[k], closes[k] + 8, closes[k] - 8, closes[k])
        bars[276] = bar(276, closes[276], closes[276] + 0.5, closes[276] - 12, closes[276])  # dips to the 21 EMA
        sig = bt.s_atr_expansion_pullback(bars)
        self.assertEqual(sig[276]["side"], 1)
        self.assertIsNone(sig[250])

    def test_donchian_20_1d_is_donchian_20_on_1d(self):
        bars = [bar(i, 100 + i, 101 + i, 99 + i, 100.5 + i) for i in range(80)]
        self.assertEqual(bt.s_donchian_20_1d(bars), bt.s_donchian_20(bars))
        self.assertEqual(bt.STRATEGY_INTERVAL["donchian_20_1d"], "1d")


class NewIdeas12(unittest.TestCase):
    def test_macd_signal_cross_long_below_zero_in_uptrend(self):
        closes = [100 + 0.3 * i for i in range(400)]
        for k in range(330, 342):
            closes[k] = closes[329] - 1.5 * (k - 329)            # pullback takes MACD below zero
        for k in range(342, 400):
            closes[k] = closes[341] + 1.0 * (k - 341)
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_macd_signal_cross(bars)
        longs = [i for i in range(342, 360) if sig[i] and sig[i]["side"] == 1]
        self.assertTrue(longs)
        self.assertEqual(sig[longs[0]]["target_r"], 2.0)

    def test_wick_reversal_long_stop_at_wick_low(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 183, 184.5, 170, 184)               # long lower wick to a new 20-bar low
        sig = bt.s_wick_reversal(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertAlmostEqual(sig[280]["stop_dist"], 184 - 170)
        self.assertIsNone(sig[279])

    def test_donchian_trend_filter_drops_counter_trend_breakouts(self):
        closes = [400 - 0.5 * i for i in range(300)]
        bars = [bar(i, c, c + 0.1, c - 0.1, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 260, 276, 260, 275)                  # upward breakout inside a downtrend
        self.assertEqual(bt.s_donchian_20(bars)[280]["side"], 1)
        self.assertIsNone(bt.s_donchian_20_trend_filter(bars)[280])
        self.assertEqual(bt.s_donchian_20_trend_filter(bars)[270]["side"], -1)


class NewIdeas13(unittest.TestCase):
    def test_outside_bar_trend_long(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 184, 188, 182, 187)               # engulfs the prior bar, closes in the top quarter
        sig = bt.s_outside_bar_trend(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertEqual(sum(1 for x in sig if x), 1)

    def test_close_streak_momentum_needs_four_higher_closes(self):
        closes = [100.0] * 300
        closes[280:284] = [101, 102, 103, 104]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_close_streak_momentum(bars)
        self.assertEqual(sig[283]["side"], 1)
        self.assertIsNone(sig[282])

    def test_ema_9_21_session_keeps_only_day_session_fills(self):
        import math
        base = [100 + 0.1 * i if i < 900 else 190 - 0.15 * (i - 900) for i in range(1800)]
        bars = [(i * 14_400_000, c, c + 1, c - 1, c) for i, c in enumerate([b + 4 * math.sin(i / 4) for i, b in enumerate(base)])]
        full, filt = bt.s_ema_9_21(bars), bt.s_ema_9_21_session(bars)
        kept = [i for i, x in enumerate(filt) if x]
        self.assertTrue(kept)
        self.assertLess(len(kept), sum(1 for x in full if x))
        self.assertTrue(all((bars[i + 1][0] // 3_600_000) % 24 in (12, 16) for i in kept))


class NewIdeas14(unittest.TestCase):
    def test_ema_20_reclaim_long_after_ten_closes_below(self):
        closes = [100 + 0.3 * i for i in range(300)]
        for k in range(260, 272):
            closes[k] = closes[259] - 2.0 * (k - 259)            # 12 falling closes under the 20 EMA
        closes[272] = closes[259] + 8                            # snaps back above it
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_ema_20_reclaim(bars)
        self.assertEqual(sig[272]["side"], 1)
        self.assertIsNone(sig[265])

    def test_nr7_break_1d_long_stop_under_the_narrow_bar(self):
        self.assertEqual(bt.STRATEGY_INTERVAL["nr7_break_1d"], "1d")
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 2, c - 2, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 184, 184.5, 183.5, 184)             # narrowest range of 7
        bars[281] = bar(281, 184, 188, 184, 187)                 # closes above it
        sig = bt.s_nr7_break_1d(bars)
        self.assertEqual(sig[281]["side"], 1)
        self.assertAlmostEqual(sig[281]["stop_dist"], 187 - 183.5)
        self.assertIsNone(sig[279])

    def test_rsi_50_reclaim_long_needs_a_dip_under_40(self):
        closes = [100 + 0.3 * i for i in range(300)]
        for k in range(260, 270):
            closes[k] = closes[259] - 1.0 * (k - 259)
        for k in range(270, 300):
            closes[k] = closes[269] + 1.0 * (k - 269)
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        sig = bt.s_rsi_50_reclaim(bars)
        longs = [i for i in range(260, 300) if sig[i] and sig[i]["side"] == 1]
        self.assertEqual(len(longs), 1)
        self.assertFalse(any(sig[210:260]))                      # a steady climb never dipped, so no signal


class NewIdeas15(unittest.TestCase):
    def test_donchian_20_time_stop_settings(self):
        bars = [bar(i, 100 + i, 101 + i, 99 + i, 100.5 + i) for i in range(80)]
        bars[50] = bar(50, 150, 160, 150, 159)
        x = bt.s_donchian_20_time_stop(bars)[50]
        self.assertEqual((x["target_r"], x["max_bars"]), (2.0, 24))

    def test_ema_9_21_trail_exits_on_close_across_21_ema(self):
        import math
        base = [100 + 0.1 * i if i < 750 else 175 - 0.15 * (i - 750) for i in range(1500)]
        closes = [b + 4 * math.sin(i / 4) for i, b in enumerate(base)]
        bars = [bar(i, c, c + 1, c - 1, c) for i, c in enumerate(closes)]
        full, trail = bt.s_ema_9_21(bars), bt.s_ema_9_21_trail(bars)
        e = bt.ema(closes, 21)
        longs = [i for i, x in enumerate(trail) if x and x["side"] == 1]
        self.assertTrue(longs)
        i = longs[0]
        self.assertEqual(trail[i]["target_r"], 1000.0)
        self.assertEqual(trail[i]["stop_dist"], full[i]["stop_dist"])
        below = next(j for j in range(i + 1, len(bars)) if closes[j] < e[j])
        self.assertTrue(trail[i]["exit_on"](below))
        self.assertEqual(full[i]["target_r"], 3.0)        # the bot's own signals are left unchanged

    def test_ema_50_pullback_long(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, closes[280], closes[280] + 0.5, 170, closes[280])   # wick down to the 50 EMA
        sig = bt.s_ema_50_pullback(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertEqual(sum(1 for x in sig if x), 1)


class NewIdeas16(unittest.TestCase):
    def test_bollinger_breakout_1d_long(self):
        self.assertEqual(bt.STRATEGY_INTERVAL["bollinger_breakout_1d"], "1d")
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 184, 201, 183, 200)                 # far above the upper band
        sig = bt.s_bollinger_breakout_1d(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertEqual(sig[280]["target_r"], 3.0)
        self.assertIsNone(sig[279])

    def test_two_bar_momentum_needs_two_wide_bars_same_way(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        bars[279] = bar(279, 183, 188, 182.5, 187)
        bars[280] = bar(280, 187, 193, 186.5, 192)
        sig = bt.s_two_bar_momentum(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertIsNone(sig[279])

    def test_donchian_10_trend_drops_counter_trend_breakouts(self):
        closes = [400 - 0.5 * i for i in range(300)]
        bars = [bar(i, c, c + 0.1, c - 0.1, c) for i, c in enumerate(closes)]
        bars[280] = bar(280, 260, 276, 260, 275)
        self.assertIsNone(bt.s_donchian_10_trend(bars)[280])
        short = bt.s_donchian_10_trend(bars)[270]
        self.assertEqual((short["side"], short["target_r"], short["max_bars"]), (-1, 2.0, 30))


class NewIdeas17(unittest.TestCase):
    def test_prior_week_break_long(self):
        day = 86_400_000
        monday = 144 * day
        bars = []
        for i in range(6 * 7 * 8):                                # eight weeks of 4h bars starting on a Monday
            c = 100 + 0.01 * i
            bars.append((monday + i * 14_400_000, c, c + 0.5, c - 0.5, c))
        k = 6 * 7 * 6 + 3                                          # inside week 7
        prior_high = max(b[2] for b in bars[6 * 7 * 5: 6 * 7 * 6])
        for j in range(6 * 7 * 6, k):                              # hold week 7 under last week's high until bar k
            bars[j] = (bars[j][0], prior_high - 1, prior_high - 0.6, prior_high - 1.4, prior_high - 1)
        bars[k] = (bars[k][0], prior_high - 1, prior_high + 2, prior_high - 1, prior_high + 1.5)
        sig = bt.s_prior_week_break(bars)
        self.assertEqual(sig[k]["side"], 1)
        self.assertEqual(sig[k]["target_r"], 3.0)
        self.assertIsNone(sig[k - 1])

    def test_atr_and_keltner_breakout_1d_long_on_a_big_up_day(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 2, c - 2, c) for i, c in enumerate(closes)]      # wide bars: ATR about 4
        bars[280] = bar(280, 184, 201, 183, 200)
        for fn in (bt.s_atr_breakout_1d, bt.s_keltner_breakout_1d):
            self.assertEqual(fn(bars)[280]["side"], 1)
            self.assertIsNone(fn(bars)[279])
        self.assertEqual(bt.STRATEGY_INTERVAL["atr_breakout_1d"], "1d")
        self.assertEqual(bt.STRATEGY_INTERVAL["keltner_breakout_1d"], "1d")


class NewIdeas18(unittest.TestCase):
    def test_new_high_20_hold_long_with_10_ema_exit(self):
        closes = [100 + 0.3 * i for i in range(300)]
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        x = bt.s_new_high_20_hold_1d(bars)[250]
        self.assertEqual((x["side"], x["target_r"]), (1, 1000.0))
        self.assertFalse(x["exit_on"](251))
        self.assertEqual(bt.STRATEGY_INTERVAL["new_high_20_hold_1d"], "1d")

    def test_inside_week_break_long(self):
        day = 86_400_000
        bars = [((144 + i) * day, 100.0, 101.0, 99.0, 100.0) for i in range(35)]   # day 144 is a Monday
        bars[7] = ((144 + 7) * day, 100.0, 110.0, 90.0, 100.0)      # week 2: the wide week
        bars[14] = ((144 + 14) * day, 100.0, 105.0, 95.0, 100.0)    # week 3: inside it
        bars[22] = ((144 + 22) * day, 100.0, 108.0, 100.0, 107.0)   # week 4: close above week 3's high
        sig = bt.s_inside_week_break(bars)
        self.assertEqual(sig[22]["side"], 1)
        self.assertAlmostEqual(sig[22]["stop_dist"], 107 - 95)
        self.assertIsNone(sig[21])

    def test_ema_10_30_cross_up_above_200(self):
        closes = [100 + 0.3 * i for i in range(300)]
        for k in range(250, 265):
            closes[k] = closes[249] - 1.5 * (k - 249)
        for k in range(265, 300):
            closes[k] = closes[264] + 2.0 * (k - 264)
        bars = [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]
        longs = [x for x in bt.s_ema_10_30_cross_1d(bars)[265:] if x and x["side"] == 1]
        self.assertEqual(len(longs), 1)


class NewIdeas19(unittest.TestCase):
    def up(self):
        closes = [100 + 0.3 * i for i in range(300)]
        return [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]

    def test_three_day_thrust_needs_size(self):
        bars = self.up()
        for k, c in zip((278, 279, 280), (186, 190, 194)):
            bars[k] = bar(k, c - 2, c + 0.5, c - 2.5, c)
        sig = bt.s_three_day_thrust_1d(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertIsNone(sig[250])                               # a slow climb is under 2 ATR
        self.assertEqual(bt.STRATEGY_INTERVAL["three_day_thrust_1d"], "1d")

    def test_rsi_2_pullback_long_and_exit_over_average(self):
        bars = self.up()
        for k, c in zip((270, 271, 272), (178, 175, 172)):
            bars[k] = bar(k, c + 2, c + 2.5, c - 0.5, c)
        x = bt.s_rsi_2_pullback_1d(bars)[272]
        self.assertEqual((x["side"], x["target_r"]), (1, 1000.0))
        self.assertFalse(x["exit_on"](272))
        self.assertTrue(x["exit_on"](290))

    def test_ema_20_bounce_long(self):
        bars = self.up()
        bars[280] = bar(280, 184, 184.5, 170, 184)                # wick to the 20 EMA, closes back above
        sig = bt.s_ema_20_bounce_1d(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertEqual(sum(1 for x in sig if x), 1)


class NewIdeas20(unittest.TestCase):
    def up(self):
        closes = [100 + 0.3 * i for i in range(300)]
        return [bar(i, c, c + 0.5, c - 0.5, c) for i, c in enumerate(closes)]

    def test_three_bar_pullback_long(self):
        bars = self.up()
        for k, c in zip((277, 278, 279, 280), (181, 179, 177, 180)):
            bars[k] = bar(k, c, c + 0.5, c - 0.5, c)
        sig = bt.s_three_bar_pullback_1d(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertIsNone(sig[279])
        self.assertEqual(bt.STRATEGY_INTERVAL["three_bar_pullback_1d"], "1d")

    def test_range_expansion_long(self):
        bars = self.up()
        bars[280] = bar(280, 184, 190, 183, 189)
        sig = bt.s_range_expansion_1d(bars)
        self.assertEqual(sig[280]["side"], 1)
        self.assertEqual(sum(1 for x in sig if x), 1)

    def test_ema_50_cross_long_and_exit_back_below(self):
        bars = self.up()
        bars[270] = bar(270, 181, 181.5, 160, 165)                # closes under the 50 EMA
        bars[290] = bar(290, 187, 187.5, 150, 150)
        sig = bt.s_ema_50_cross_1d(bars)
        self.assertEqual((sig[271]["side"], sig[271]["target_r"]), (1, 1000.0))
        self.assertFalse(sig[271]["exit_on"](275))
        self.assertTrue(sig[271]["exit_on"](290))


class EarlierWindow(unittest.TestCase):
    """CLI seam: `run --end-days-ago N` backtests a window that ends N days before now."""

    def test_end_days_ago_moves_the_window_back(self):
        import io, contextlib, time as _t
        seen = []
        real = bt.fetch_klines
        bt.fetch_klines = lambda sym, interval, days, end_ms=None: seen.append((days, end_ms)) or []
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                bt.main(["run", "--strategy", "ema_9_21", "--symbols", "BTCUSDT", "--days", "730",
                         "--end-days-ago", "730", "--json"])
        finally:
            bt.fetch_klines = real
        days, end_ms = seen[0]
        self.assertEqual(days, 730)
        ago = (_t.time() * 1000 - end_ms) / 86_400_000
        self.assertAlmostEqual(ago, 730, delta=0.01)
        self.assertIn('"end_days_ago": 730', out.getvalue())


if __name__ == "__main__":
    unittest.main()

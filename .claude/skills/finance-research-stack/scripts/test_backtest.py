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

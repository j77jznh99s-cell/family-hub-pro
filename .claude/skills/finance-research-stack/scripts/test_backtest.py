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

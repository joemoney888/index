import os, importlib.util
import numpy as np
_sp = importlib.util.spec_from_file_location("fvg_run", os.path.join(os.path.dirname(__file__), "..", "famFVG", "run.py"))
fv = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(fv)
M = fv.M


def mkday(rows):
    """rows: list of (o,h,l,c) per 15-min bar from 09:30. Returns sess, arrs, spread, atr(1.0 everywhere)."""
    o, h, l, c = (np.array([r[j] for r in rows], float) for j in range(4))
    sess = [(M(9, 30) + 15 * k, k) for k in range(len(rows))]
    return sess, {1: (o, h, l), -1: (-o, -l, -h)}, np.zeros(len(rows)), np.ones(len(rows))


def mk5(rows):
    """each 15-minute row becomes three identical-range 5-minute bars (open, o->c path simplified): same OHLC split by thirds of time is not needed for these tests."""
    r5 = []
    for (o, h, l, c) in rows:
        r5 += [(o, h, l, c)] * 3
    o, h, l, c = (np.array([r[j] for r in r5], float) for j in range(4))
    return [(M(9, 30) + 5 * k, k) for k in range(len(r5))], {1: (o, h, l), -1: (-o, -l, -h)}


def pad(rows, n=26):
    c = rows[-1][3]
    return rows + [(c, c, c, c)] * (n - len(rows))


def test_long_gap_fills_at_edge_and_hits_1r():
    rows = [(100, 100.2, 99.8, 100), (100, 100.5, 99.9, 100.4), (101, 102, 100.8, 101.5),     # gap: low[2]=100.8 > high[0]=100.2 (size .6); stop = low[1]=99.9
            (101.5, 101.6, 100.7, 101), (101, 101.8, 100.9, 101.7)]                           # bar 3 low 100.7 <= 100.8: fill 100.8; 1R target = 100.8+0.9=101.7
    sess, arrs, sp, atr = mkday(pad(rows))
    s5, a5 = mk5(pad(rows)); tr, ns, nu = fv.day_trade(sess, arrs, atr, s5, a5, 0.5)
    assert tr and tr["sign"] == 1 and abs(tr["fill_mid"] - 100.8) < 1e-9 and abs(tr["sl"] - 99.9) < 1e-9 and tr["start"] == 9
    r = fv.run_spec(tr, a5, np.zeros(78))
    assert r[2] == "target" and abs(r[0] - 1.0) < 1e-9


def test_gap_below_threshold_ignored_and_expiry_after_four_bars():
    rows = [(100, 100.2, 99.8, 100), (100, 100.5, 99.9, 100.4), (101, 102, 100.8, 101.5)]
    sess, arrs, sp, atr = mkday(pad(rows + [(101.5, 102, 101.2, 101.6)] * 5))                  # never returns to 100.8 within 4 bars
    s5, a5 = mk5(pad(rows + [(101.5, 102, 101.2, 101.6)] * 5))
    assert fv.day_trade(sess, arrs, atr, s5, a5, 0.5)[0] is None
    assert fv.day_trade(sess, arrs, atr, s5, a5, 1.0)[0] is None                                   # size 0.6 < 1.0 ATR
    rows2 = rows + [(101.5, 102, 101.2, 101.6)] * 3 + [(101.5, 101.6, 100.7, 101)]            # fill on the 4th bar after bar 2 (bar index 6)
    sess, arrs, sp, atr = mkday(pad(rows2))
    s5, a5 = mk5(pad(rows2)); assert fv.day_trade(sess, arrs, atr, s5, a5, 0.5)[0] is not None


def test_short_is_mirror_of_long():
    rows = [(100, 100.2, 99.8, 100), (100, 100.1, 99.5, 99.6), (99, 99.2, 98, 98.5), (98.5, 99.3, 98.4, 99), (99, 99.1, 98.2, 98.3)]
    sess, arrs, sp, atr = mkday(pad(rows))
    s5, a5 = mk5(pad(rows)); tr, _, _ = fv.day_trade(sess, arrs, atr, s5, a5, 0.5)                                           # high[2]=99.2 < low[0]=99.8: short gap, entry at 99.2, stop high[1]=100.1
    assert tr and tr["sign"] == -1 and abs(tr["fill_mid"] + 99.2) < 1e-9 and abs(tr["sl"] + 100.1) < 1e-9


def test_one_trade_per_day_and_aggregation():
    t = np.arange(0, 900 * 2, 300).astype("int64"); o = np.arange(6.0); h = o + 1; l = o - 1; c = o + .5; s = np.ones(6)
    t15, o15, h15, l15, c15, s15 = fv.build_15m(t, o, h, l, c, s)
    assert len(t15) == 2 and o15[0] == 0 and h15[0] == 3 and l15[0] == -1 and c15[0] == 2.5 and o15[1] == 3


def test_target_not_credited_on_fill_bar():
    o = np.array([100, 100, 100, 100.0]); h = np.array([100, 103, 100, 100.0]); l = np.array([100, 99.5, 100, 100.0]); sp = np.zeros(4)
    r = fv.sim_limit(o, h, l, sp, [0, 1, 2, 3], 1, 100.0, 99.0, 101.0, 3)                 # fill bar high 103 >= target 101 but the order may have filled after that high
    assert r[2] == "time" and abs(r[0]) < 1e-9
    r = fv.sim_limit(o, np.array([100, 103, 101.5, 100.0]), l, sp, [0, 1, 2, 3], 1, 100.0, 99.0, 101.0, 3)
    assert r[2] == "target" and r[1] == 2
    r = fv.sim_limit(o, h, np.array([100, 98.5, 100, 100.0]), sp, [0, 1, 2, 3], 1, 100.0, 99.0, 101.0, 3)
    assert r[2] == "stop" and abs(r[0] + 1.0) < 1e-9

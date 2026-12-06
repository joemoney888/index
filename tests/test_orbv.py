import os, importlib.util
import numpy as np
_sp = importlib.util.spec_from_file_location("orbv_run", os.path.join(os.path.dirname(__file__), "..", "famORBV", "run.py"))
ov = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(ov)
M = ov.M


def day(rows):
    """rows: (o,h,l,c,vol) per 5-minute bar from 09:30 to 15:55 (padded flat). Returns sess, arrs, c, vw, atr(=1)."""
    last = rows[-1][3]; rows = rows + [(last, last, last, last, 100)] * (78 - len(rows))
    o, h, l, c, v = (np.array([r[j] for r in rows], float) for j in range(5))
    sess = [(M(9, 30) + 5 * k, k) for k in range(len(rows))]
    return sess, {1: (o, h, l), -1: (-o, -l, -h)}, c, ov.vwap_series(sess, h, l, c, v), np.ones(len(rows)), np.zeros(len(rows))


def test_vwap_anchored_and_volume_weighted():
    rows = [(10, 11, 9, 10, 100), (10, 12, 10, 11, 300)]
    sess, arrs, c, vw, atr, sp = day(rows)
    tp0, tp1 = (11 + 9 + 10) / 3, (12 + 10 + 11) / 3
    assert abs(vw[0] - tp0) < 1e-9 and abs(vw[1] - (tp0 * 100 + tp1 * 300) / 400) < 1e-9


def test_slope4_exact():
    assert abs(ov.slope4(np.array([1.0, 2, 3, 4])) - 1.0) < 1e-12 and abs(ov.slope4(np.array([4.0, 3, 2, 1])) + 1.0) < 1e-12


def test_long_breakout_entry_stop_target_and_next_bar_open():
    rows = [(100, 101, 99, 100.5, 100), (100.5, 101, 99.5, 100.2, 100), (100.2, 100.8, 99.2, 100.4, 100),       # range 99..101
            (100.4, 101.8, 100.3, 101.5, 100), (101.6, 102.5, 101.4, 102.4, 100), (102.4, 106, 102, 105, 100)]  # bar 3 closes above 101: enter bar 4 open 101.6
    sess, arrs, c, vw, atr, sp = day(rows)
    tr, first = ov.day_trade(sess, arrs, c, vw, atr, "V0")
    assert tr and tr["sign"] == 1 and tr["start"] == 4 and abs(tr["fill_mid"] - 101.6) < 1e-9 and abs(tr["sl"] - 99) < 1e-9 and abs(tr["tp"] - 104.2) < 1e-9
    r = ov.run_spec(tr, arrs, sp); assert r[2] == "target" and abs(r[0] - 1.0) < 1e-9


def test_short_is_mirror_and_filter_blocks_wrong_vwap_direction():
    rows = [(100, 101, 99, 99.5, 100), (99.5, 100.5, 98.8, 99.8, 100), (99.8, 100.2, 98.6, 99.0, 100),
            (99.0, 99.1, 97.5, 97.8, 100), (97.7, 97.9, 96.5, 96.9, 100)]
    sess, arrs, c, vw, atr, sp = day(rows)
    tr, _ = ov.day_trade(sess, arrs, c, vw, atr, "V0")
    assert tr and tr["sign"] == -1 and abs(tr["fill_mid"] + 97.7) < 1e-9 and abs(tr["sl"] + 101) < 1e-9
    vw2 = vw[0] + np.arange(len(vw), dtype=float)                               # VWAP rising on every bar while the breakout is a short: V1 must reject all triggers
    tr2, first = ov.day_trade(sess, arrs, c, vw2, atr, "V1")
    assert tr2 is None and first == (-1, False)


def test_distance_filter_and_no_lookahead_of_vwap():
    rows = [(100, 101, 99, 100.5, 100), (100.5, 101, 99.5, 100.2, 100), (100.2, 100.8, 99.2, 100.4, 100), (100.4, 109, 100.3, 108, 100), (108, 109, 107, 108.5, 100)]
    sess, arrs, c, vw, atr, sp = day(rows)
    assert ov.passes("V5", 3, 1, sess, c, vw, atr) is False                    # close 108 is far more than 1 ATR (=1) above VWAP
    assert abs(vw[3] - ((rows[0][1] + rows[0][2] + rows[0][3]) / 3 * 100 + sum((r[1] + r[2] + r[3]) / 3 * 100 for r in rows[1:4])) / 400) < 1e-9

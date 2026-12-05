import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "famORR"))
import run as orr

M = orr.M


def day(spec):
    """spec: list of (minute, o, h, l, c) -> arrays and bars list, spread 0."""
    o = np.array([x[1] for x in spec], float); h = np.array([x[2] for x in spec], float); l = np.array([x[3] for x in spec], float); c = np.array([x[4] for x in spec], float)
    bars = [(x[0], i) for i, x in enumerate(spec)]
    return bars, o, h, l, c, np.zeros(len(spec))


def build(extra):
    # range bar 09:30: high 101 low 100; then flat bars to fill the day up to the scripted ones
    base = [(M(9, 30), 100.5, 101.0, 100.0, 100.5)]
    return base + extra


def test_dip_reclaim_hits_target():
    spec = build([(M(9, 35), 100.4, 100.5, 99.5, 100.6),      # dips below RL=100 and closes above it: reclaim on the dip bar
                  (M(9, 40), 100.6, 100.8, 100.4, 100.7),      # entry at this open 100.6
                  (M(9, 45), 100.7, 101.2, 100.6, 101.1)])     # target = 100*(1+0.00438)=100.438 hit
    spec += [(M(9, 50) + 5 * k, 101, 101, 101, 101) for k in range(0, 100)]
    bars, o, h, l, c, s = day([x for x in spec if x[0] <= M(15, 55)])
    tr = orr.day_trade(bars, o, h, l, c, s)
    # entry open 100.6 is already above the target 100.438 -> skipped by the gap rule
    assert tr is None


def test_stop_and_target_and_breakeven():
    RL = 100.0
    sl, tp, be = RL * (1 - orr.STOP_PCT), RL * (1 + orr.TGT_PCT), RL * (1 + orr.BE_PCT)
    # entry at 100.0 (open), target far above entry is tp=100.438; stop 99.781
    spec = build([(M(9, 35), 100.1, 100.2, 99.9, 100.05),     # dip (low 99.9 < 100) and close 100.05 > RL: reclaim
                  (M(9, 40), 100.05, 100.1, 99.7, 99.8)])      # entry open 100.05; low 99.7 < stop 99.781 -> stopped at the stop price
    bars, o, h, l, c, s = day(spec + [(M(9, 45), 100, 100, 100, 100)])
    tr = orr.day_trade(bars, o, h, l, c, s)
    assert tr is not None and abs(tr["r"] - (sl - 100.05) / (100.05 - sl)) < 1e-9 and abs(tr["r"] + 1.0) < 1e-9
    # target: next bar reaches tp
    spec2 = build([(M(9, 35), 100.1, 100.2, 99.9, 100.05), (M(9, 40), 100.05, 100.5, 100.0, 100.4)])
    bars, o, h, l, c, s = day(spec2 + [(M(9, 45), 100, 100, 100, 100)])
    tr = orr.day_trade(bars, o, h, l, c, s)
    assert abs(tr["r"] - (tp - 100.05) / (100.05 - sl)) < 1e-9
    # break-even: bar 1 reaches be trigger (100.219) but not tp; bar 2 falls to the entry price: exit at entry mid, R = 0 (zero spread)
    spec3 = build([(M(9, 35), 100.1, 100.2, 99.9, 100.05), (M(9, 40), 100.05, 100.3, 100.04, 100.2), (M(9, 45), 100.2, 100.25, 99.9, 100.0), (M(15, 55), 100, 100, 100, 100)])
    bars, o, h, l, c, s = day(spec3)
    tr = orr.day_trade(bars, o, h, l, c, s)
    assert abs(tr["r"]) < 1e-9


def test_no_dip_no_trade_and_late_entry_skipped():
    spec = build([(M(9, 35), 100.5, 101.5, 100.2, 101.0), (M(9, 40), 101, 102, 100.9, 101.5)])
    bars, o, h, l, c, s = day(spec)
    assert orr.day_trade(bars, o, h, l, c, s) is None                          # never below RL
    late = build([(M(15, 40), 100.1, 100.2, 99.9, 100.05), (M(15, 45), 100.05, 100.2, 100.0, 100.1), (M(15, 50), 100.1, 100.2, 100.0, 100.1), (M(15, 55), 100, 100, 100, 100)])
    bars, o, h, l, c, s = day(late)
    assert orr.day_trade(bars, o, h, l, c, s)["e"] == 2                        # entry bar 15:45 is allowed
    later = build([(M(15, 45), 100.1, 100.2, 99.9, 100.05), (M(15, 50), 100.05, 100.2, 100.0, 100.1), (M(15, 55), 100, 100, 100, 100)])
    bars, o, h, l, c, s = day(later)
    assert orr.day_trade(bars, o, h, l, c, s) is None                          # reclaim at 15:45 would enter at 15:50: past the last entry

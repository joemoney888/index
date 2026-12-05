import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "famORR"))
import run as orr

M = orr.M


def test_one_minute_management_catches_the_fall_the_five_minute_bar_hides():
    # long entered at 100.0 (sl 99.781, be trigger 100.219). Minute 0: high 100.30 (arms BE), then minutes 1-4 fall to 99.9 and below entry.
    o = np.array([100.0, 100.2, 100.1, 99.95, 99.9]); h = np.array([100.30, 100.25, 100.12, 100.0, 99.95]); l = np.array([99.99, 100.1, 99.95, 99.9, 99.85]); s = np.zeros(5)
    bars1 = [(M(9, 40) + k, k) for k in range(5)] + [(M(15, 55), 5)]
    o = np.append(o, 99.9); h = np.append(h, 99.9); l = np.append(l, 99.9); s = np.append(s, 0.0)
    r1, ex1 = orr.simulate_from(o, h, l, s, bars1, 0, 99.781, 100.438, 100.219)
    assert abs(r1) < 1e-9 and ex1 == 2                         # stop moved after minute 0, hit at the entry price in minute 2
    # the same minutes as ONE 5-minute bar: high 100.30 arms BE, but the stop only applies from the NEXT 5-minute bar; the next bar opens at 99.9 (below entry)
    o5 = np.array([100.0, 99.9, 99.9]); h5 = np.array([100.30, 99.95, 99.9]); l5 = np.array([99.85, 99.85, 99.9]); s5 = np.zeros(3)
    bars5 = [(M(9, 40), 0), (M(9, 45), 1), (M(15, 55), 2)]
    r5, ex5 = orr.simulate_from(o5, h5, l5, s5, bars5, 0, 99.781, 100.438, 100.219)
    assert r5 < -0.4                                           # gap-through fill at 99.9: the artifact the 1-minute test removes

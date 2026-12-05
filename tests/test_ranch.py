import os, sys, importlib.util
import numpy as np
import pandas as pd
_sp = importlib.util.spec_from_file_location("ranch_run", os.path.join(os.path.dirname(__file__), "..", "famRANCH", "run.py"))
rr = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(rr)
M = rr.M


def arrs(rows):
    """rows: list of (minute, o, h, l, c); spread 0. Returns bm, o, h, l, c, spread."""
    o = np.array([r[1] for r in rows], float); h = np.array([r[2] for r in rows], float); l = np.array([r[3] for r in rows], float); c = np.array([r[4] for r in rows], float)
    return {r[0]: i for i, r in enumerate(rows)}, o, h, l, c, np.zeros(len(rows))


def flat(start, end, px):
    return [(m, px, px, px, px) for m in range(start, end + 1, 5)]


def test_simulate_stop_target_time_and_gap():
    o = np.array([100, 100, 100, 100.0]); h = np.array([100, 100.5, 101, 100.0]); l = np.array([100, 99.5, 99.9, 100.0]); s = np.zeros(4)
    r = rr.simulate(o, h, l, s, [0, 1, 2, 3], 0, 100.0, 99.0, 101.0, 3)
    assert r[2] == "target" and abs(r[0] - 1.0) < 1e-9                                            # bar 1 low 99.5 > stop, bar 2 high reaches 101
    r = rr.simulate(o, h, np.array([100, 98.9, 99.9, 100.0]), s, [0, 1, 2, 3], 0, 100.0, 99.0, 105.0, 3)
    assert r[2] == "stop" and abs(r[0] + 1.0) < 1e-9
    r = rr.simulate(np.array([100, 98.0, 100, 100.0]), h, l, s, [0, 1, 2, 3], 0, 100.0, 99.0, 105.0, 3)
    assert abs(r[0] + 2.0) < 1e-9                                                                  # gap open beyond the stop fills at the open
    r = rr.simulate(o, np.array([100, 100.5, 100.8, 100.0]), l, s, [0, 1, 2, 3], 0, 100.0, 99.0, 105.0, 3)
    assert r[2] == "time" and abs(r[0]) < 1e-9


def test_stop_checked_before_target_in_same_bar():
    o = np.array([100, 100, 100.0]); h = np.array([100, 102, 100.0]); l = np.array([100, 98, 100.0]); s = np.zeros(3)
    r = rr.simulate(o, h, l, s, [0, 1, 2], 0, 100.0, 99.0, 101.0, 2)
    assert r[2] == "stop"


def test_breakeven_moves_from_next_bar():
    o = np.array([100, 100, 100, 100, 100.0]); h = np.array([100, 101.0, 100, 100, 100.0]); l = np.array([100, 99.9, 99.9, 99.9, 100.0]); s = np.zeros(5)
    r = rr.simulate(o, h, l, s, [0, 1, 2, 3, 4], 0, 100.0, 99.0, 105.0, 4, 1.0, 100.5)
    assert r[2] == "be" and r[1] == 2 and abs(r[0]) < 1e-9                                         # trigger in bar 1, stop at entry applies from bar 2


def test_pink_rule_dip_reclaim_and_window():
    rows = flat(M(9, 30), M(9, 55), 100.0)
    rows[0] = (M(9, 30), 100, 100.5, 99.9, 100)                                                    # RL = 99.9
    rows += [(M(10, 0), 100, 100.1, 99.5, 99.6), (M(10, 5), 99.6, 100.3, 99.6, 100.1), (M(10, 10), 100.1, 100.2, 100.0, 100.1)] + flat(M(10, 15), M(15, 55), 100.1)
    bm, o, h, l, c, s = arrs(rows)
    sp = rr.rule_pink(bm, o, h, l, c)
    assert sp is not None and sp["mins"][sp["start"]] == M(10, 10) and abs(sp["sl"] - 99.9 * (1 - 0.002199)) < 1e-9
    rows2 = list(rows); rows2[6] = (M(10, 0), 100, 100.1, 100.0, 100.0); rows2[7] = (M(10, 5), 100, 100.1, 100.0, 100.0); rows2[8] = (M(10, 10), 100, 100.1, 99.5, 99.6)
    rows2[9] = (M(10, 15), 99.6, 100.3, 99.6, 100.1)                                              # reclaim signal bar opens 10:15 > 10:55? no: 10:15 is before 10:55, entry at 10:20 > 11:00? no -> allowed
    bm2, o2, h2, l2, c2, s2 = arrs(rows2)
    assert rr.rule_pink(bm2, o2, h2, l2, c2) is not None
    rows3 = flat(M(9, 30), M(9, 55), 100.0) + flat(M(10, 0), M(11, 0), 100.0) + [(M(11, 5), 100, 100.1, 99.0, 99.2), (M(11, 10), 99.2, 100.3, 99.2, 100.2)] + flat(M(11, 15), M(15, 55), 100.2)
    bm3, o3, h3, l3, c3, s3 = arrs(rows3)
    assert rr.rule_pink(bm3, o3, h3, l3, c3) is None                                              # the dip comes after the 10:55 signal limit


def test_greenie_skips_when_price_already_ran_more_than_20_percent_of_range():
    rows = flat(M(9, 30), M(9, 55), 100.0); rows[0] = (M(9, 30), 100, 101.0, 99.0, 100)           # RH 101, RL 99, W 2
    rows += [(M(10, 0), 101.6, 101.8, 101.5, 101.7)] + flat(M(10, 5), M(15, 55), 101.7)           # opens 101.6 > RH + 0.4
    bm, o, h, l, c, s = arrs(rows)
    assert rr.rule_greenie(bm, o, h, l, c, True) is None
    rows[6] = (M(10, 0), 101.2, 101.5, 101.1, 101.3); bm, o, h, l, c, s = arrs(rows)
    sp = rr.rule_greenie(bm, o, h, l, c, True)
    assert sp is not None and abs(sp["fill_mid"] - 101.2) < 1e-9
    assert rr.rule_greenie(bm, o, h, l, c, False) is None                                         # the previous-session filter blocks it


def test_tokyo_clock_follows_japan_not_new_york():
    # 2026-01-15 00:00 UTC = 09:00 Tokyo; 2026-07-15 00:00 UTC = 09:00 Tokyo (no DST in Japan)
    for ts in (pd.Timestamp("2026-01-15", tz="UTC"), pd.Timestamp("2026-07-15", tz="UTC")):
        d = rr.tokyo_days(np.array([int(ts.timestamp())]))
        (day, bm), = d.items()
        assert list(bm.keys()) == [M(9, 0)]


def test_ema_and_null_equals_direct_simulation():
    x = np.arange(1, 50, dtype=float); e = rr.ema_series(x, 10)
    assert e[0] == 1 and e[-1] < x[-1]
    rows = flat(M(9, 30), M(15, 55), 100.0)
    rows = [(m, 100 + 0.01 * k, 100.3 + 0.01 * k, 99.8 + 0.01 * k, 100.1 + 0.01 * k) for k, (m, *_r) in enumerate(rows)]
    bm, o, h, l, c, s = arrs(rows)
    idx = list(range(len(rows))); ex = len(rows) - 1
    sp = {"idx": idx, "start": 10, "fill_mid": o[10], "sl": o[10] * 0.998, "tp": o[10] * 1.004, "exit_p": ex, "be_trig": None, "cand": [10, 20, 30]}
    rr.NULL_RUNS = 50
    nl = rr.null_dist([sp], o, h, l, s, np.random.default_rng(1))
    direct = {rr.simulate(o, h, l, s, idx, k, o[k], o[k] * (1 - 0.002), o[k] * (1 + (sp["tp"] - sp["fill_mid"]) / sp["fill_mid"]), ex)[0] for k in (10, 20, 30)}
    assert set(np.round(nl, 12)) <= set(np.round(list(direct), 12))


def test_run_once_guard(tmp_path):
    (tmp_path / "RESULT.json").write_text("{}")
    import subprocess
    r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "..", "famRANCH", "run.py"), "nofile.gz", str(tmp_path)], capture_output=True, text=True)
    assert r.returncode != 0 and "ONCE" in (r.stderr + r.stdout)

"""Opening-range dip-and-reclaim (Blue Couch 5m ORR replication) runner, implementing docs/BLUE_COUCH_ORR_REGISTRATION.md exactly. Deterministic given the data; nothing tuned. Run ONCE.
Usage: python famORR/run.py <NAS100 5-minute csv.gz: t,o,h,l,c,spread> [out_dir]
Bars are named by their OPENING time (New York). Prices are OANDA MID; a long pays the half-spread of its entry bar on top of the open and gives up the half-spread of its exit bar. Writes RESULT.json and RESULT.md and refuses to run if RESULT.json exists.
Clarification made before any run: early-close days are EXCLUDED as in Family A (the 12:55 exit in the registration is then unused)."""
import gzip, hashlib, json, os, sys
import numpy as np
import pandas as pd

START, END = "2021-05-20", "2026-11-17"
THIRDS = (("T1", "2021-05-20", "2023-03-31"), ("T2", "2023-04-03", "2025-01-31"), ("T3", "2025-02-03", "2026-11-17"))
NY = "America/New_York"
STOP_PCT, TGT_PCT, BE_PCT = 0.00219, 0.00438, 0.00219
NULL_RUNS = 1000
M = lambda h, m: h * 60 + m


def load(path):
    a = np.loadtxt(gzip.open(path, "rt"), delimiter=",", skiprows=1)
    return a[:, 0].astype("int64"), a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]


def nw_t(x, lags=5):
    x = np.asarray(x, float); n = len(x); m = x.mean(); e = x - m
    v = float(e @ e) / n
    for l in range(1, lags + 1):
        v += 2 * (1 - l / (lags + 1)) * float(e[l:] @ e[:-l]) / n
    se = (v / n) ** 0.5
    return (m / se if se > 0 else 0.0), se


def simulate_from(o, h, l, spread, bars, e, sl, tp, be_trig, spread_mult=1.0):
    """Long from the open of bars[e]. bars = list of (minute_of_day, array_index) for one day, e = position in bars. Returns (R, exit_position)."""
    i0 = bars[e][1]; entry_mid = o[i0]; entry_fill = entry_mid + spread_mult * spread[i0] / 2; risk = entry_fill - sl
    if risk <= 0:
        return None
    be_on = False
    for p in range(e, len(bars)):
        mn, i = bars[p]
        if mn >= M(15, 55):
            px = o[i]; ex = p; break
        if l[i] <= sl:
            px = min(sl, o[i]) if p > e else sl; ex = p; break
        if h[i] >= tp:
            px = tp; ex = p; break
        if (not be_on) and h[i] >= be_trig:
            be_on = True; sl = max(sl, entry_mid)                    # moves to entry from the NEXT bar
    else:
        i = bars[-1][1]; px = o[i]; ex = len(bars) - 1
    exit_i = bars[ex][1]
    return (px - spread_mult * spread[exit_i] / 2 - entry_fill) / risk, ex


def day_trade(bars, o, h, l, c, spread, points=False, spread_mult=1.0):
    """bars: list of (minute, idx) in time order for one day. Returns dict or None (no trade)."""
    pos = {m: k for k, (m, _) in enumerate(bars)}
    if M(9, 30) not in pos:
        return None
    r0 = bars[pos[M(9, 30)]][1]; RL = l[r0]
    dip = next((k for k, (m, i) in enumerate(bars) if m >= M(9, 35) and l[i] < RL), None)
    if dip is None:
        return None
    rec = next((k for k in range(dip, len(bars)) if bars[k][0] <= M(15, 40) and c[bars[k][1]] > RL), None)
    if rec is None or rec + 1 >= len(bars) or bars[rec + 1][0] != bars[rec][0] + 5 or bars[rec + 1][0] > M(15, 45):
        return None
    e = rec + 1; i_e = bars[e][1]
    sl, tp, be = (RL - 60.0, RL + 120.0, RL + 60.0) if points else (RL * (1 - STOP_PCT), RL * (1 + TGT_PCT), RL * (1 + BE_PCT))
    if o[i_e] >= tp or o[i_e] <= sl:
        return None
    res = simulate_from(o, h, l, spread, bars, e, sl, tp, be, spread_mult)
    if res is None:
        return None
    return {"r": res[0], "e": e, "sl": sl, "tp": tp, "be": be, "RL": RL}


def day_table(t, cal):
    ts = pd.to_datetime(t, unit="s", utc=True).tz_convert(NY)
    hol, early = set(cal["full_holidays"]), set(cal["early_close_1300"]); days = {}
    for idx, (d, mn) in enumerate(zip(ts.date, ts.hour * 60 + ts.minute)):
        days.setdefault(d, []).append((int(mn), idx))
    out = []
    for d in sorted(days):
        iso = d.isoformat()
        if not (START <= iso <= END) or d.weekday() > 4 or iso in hol or iso in early:
            continue
        bars = [b for b in sorted(days[d]) if M(9, 30) <= b[0] <= M(15, 55)]
        if sum(1 for m, _ in bars if m < M(16, 0)) < 78:
            continue
        out.append((d, bars))
    return out


def null_league(days_trades, o, h, l, spread, rng):
    """Random-entry null: same days, same stop/target distances (as % of entry), entry at a random bar opening 09:35-15:45."""
    prep = []
    for d, bars, tr in days_trades:
        cand = [k for k, (m, _) in enumerate(bars) if M(9, 35) <= m <= M(15, 45)]
        i_e = bars[tr["e"]][1]; ent = o[i_e]
        prep.append((bars, cand, (ent - tr["sl"]) / ent, (tr["tp"] - ent) / ent, (tr["be"] - ent) / ent))
    means = []
    for _ in range(NULL_RUNS):
        rs = []
        for bars, cand, sd, td, bd in prep:
            k = cand[int(rng.integers(len(cand)))]; ent = o[bars[k][1]]
            r = simulate_from(o, h, l, spread, bars, k, ent * (1 - sd), ent * (1 + td), ent * (1 + bd))
            if r is not None:
                rs.append(r[0])
        means.append(float(np.mean(rs)) if rs else 0.0)
    return np.array(means)


def stats(rs):
    a = np.asarray(rs, float)
    if len(a) == 0:
        return {"n": 0}
    eq = np.cumsum(a); w = a[a > 0].sum(); lo = -a[a < 0].sum()
    return {"n": int(len(a)), "mean_r": float(a.mean()), "win_pct": float((a > 0.05).mean()), "be_pct": float((abs(a) <= 0.05).mean()), "loss_pct": float((a < -0.05).mean()),
            "profit_factor": float(w / lo) if lo > 0 else None, "max_dd_r": float((np.maximum.accumulate(eq) - eq).max())}


def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(od, exist_ok=True); res = os.path.join(od, "RESULT.json")
    if os.path.exists(res):
        sys.exit("RESULT.json exists: this test is run ONCE. Refusing.")
    cal = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "famA", "calendar.json")))
    t, o, h, l, c, s = load(path); table = day_table(t, cal)
    trades, trades2, trades_pts = [], [], []
    for d, bars in table:
        tr = day_trade(bars, o, h, l, c, s)
        if tr:
            tr["d"] = d; trades.append((d, bars, tr))
            tr2 = day_trade(bars, o, h, l, c, s, spread_mult=2.0)
            if tr2: trades2.append(tr2["r"])
        trp = day_trade(bars, o, h, l, c, s, points=True)
        if trp: trades_pts.append(trp["r"])
    rs = np.array([tr["r"] for _, _, tr in trades]); n = len(rs)
    tstat, se = nw_t(rs) if n > 5 else (0.0, 0.0)
    thirds = {}
    for nm, a, b in THIRDS:
        v = [tr["r"] for d, _, tr in trades if a <= d.isoformat() <= b]; thirds[nm] = {"n": len(v), "mean_r": float(np.mean(v)) if v else 0.0}
    rng = np.random.default_rng(20261205); nl = null_league(trades, o, h, l, s, rng) if n else np.array([0.0]); p975 = float(np.percentile(nl, 97.5))
    byday = {}
    for d, _, tr in trades:
        byday[d.weekday()] = byday.get(d.weekday(), []) + [tr["r"]]
    a_ok = bool(tstat >= 2.8); b_ok = bool(n and rs.mean() >= 0.05); c_ok = sum(1 for v in thirds.values() if v["mean_r"] > 0) >= 2
    d_ok = bool(trades2 and np.mean(trades2) > 0); e_ok = bool(n and rs.mean() > p975); f_ok = bool(n and rs.mean() > float(nl.mean()))
    out = {"spec": "docs/BLUE_COUCH_ORR_REGISTRATION.md", "data_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "window": [START, END], "days_eligible": len(table),
           "primary": stats(rs), "nw_t": float(tstat), "thirds": thirds, "spread_x2_mean_r": float(np.mean(trades2)) if trades2 else None,
           "null_mean_r": float(nl.mean()), "null_p975": p975, "weekday_mean_r": {str(k): float(np.mean(v)) for k, v in sorted(byday.items())},
           "pct_trade_days_ge0": float(np.mean([sum(tr["r"] for dd, _, tr in trades if dd == d) >= 0 for d in {x[0] for x in trades}])) if n else None,
           "informational_fixed_points": stats(trades_pts),
           "rules": {"a_t_ge_2.8": a_ok, "b_mean_ge_0.05R": b_ok, "c_two_of_three_thirds_positive": bool(c_ok), "d_spread_x2_positive": d_ok, "e_above_null_p975": e_ok, "f_above_null_mean": f_ok},
           "PASS": bool(a_ok and b_ok and c_ok and d_ok and e_ok and f_ok)}
    json.dump(out, open(res, "w"), indent=1)
    L = ["# Opening-range dip-and-reclaim: result (run once)", "", "Spec: docs/BLUE_COUCH_ORR_REGISTRATION.md. Window %s to %s, %d eligible days, data sha256 %s..." % (START, END, len(table), out["data_sha256"][:16]), "",
         "**%s**" % ("PASSED its frozen rule (not established; see spec)" if out["PASS"] else "CLOSED: did not meet the frozen rule"), "",
         "| trades | mean R | NW t | win/BE/loss % | PF | max DD (R) | spread x2 mean R | null mean | null 97.5th |", "|---|---|---|---|---|---|---|---|---|",
         "| %d | %+.3f | %.2f | %.0f/%.0f/%.0f | %s | %.1f | %s | %+.3f | %+.3f |" % (n, out["primary"].get("mean_r", 0), tstat, 100 * out["primary"].get("win_pct", 0), 100 * out["primary"].get("be_pct", 0), 100 * out["primary"].get("loss_pct", 0),
                                                         ("%.2f" % out["primary"]["profit_factor"]) if out["primary"].get("profit_factor") else "n/a", out["primary"].get("max_dd_r", 0), ("%+.3f" % out["spread_x2_mean_r"]) if out["spread_x2_mean_r"] is not None else "n/a", out["null_mean_r"], p975),
         "", "Rules: " + ", ".join("%s=%s" % kv for kv in out["rules"].items()), "", "Thirds: " + ", ".join("%s n=%d mean %+.3f R" % (k, v["n"], v["mean_r"]) for k, v in thirds.items()),
         "", "Weekday mean R (0=Mon): " + ", ".join("%s %+.3f" % kv for kv in out["weekday_mean_r"].items()),
         "", "Informational, page's fixed 60/120/60 points: " + json.dumps(out["informational_fixed_points"])]
    open(os.path.join(od, "RESULT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

"""ORR-1m runner, implementing docs/ORR_1MIN_REGISTRATION.md exactly. Same signals as famORR (built from 5-minute bars aggregated from the 1-minute data), trade management on 1-minute bars. Run ONCE.
Usage: python famORR1m/run.py <NAS100 1-minute csv.gz: t,o,h,l,c,spread> [out_dir]   Refuses to run if RESULT.json exists."""
import hashlib, json, os, sys
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "famORR"))
import run as orr

START, END = "2023-11-20", "2026-11-17"
THIRDS = (("T1", "2023-11-20", "2024-11-15"), ("T2", "2024-11-18", "2025-11-14"), ("T3", "2025-11-17", "2026-11-17"))
NULL_RUNS = 500
M = orr.M


def build_days(t, o, h, l, c, s, cal):
    """Eligible days -> list of dicts with 1-minute bars [(minute, idx)] and 5-minute bars [(minute, idx5)] plus the global 5-minute arrays."""
    ts = pd.to_datetime(t, unit="s", utc=True).tz_convert(orr.NY)
    hol, early = set(cal["full_holidays"]), set(cal["early_close_1300"])
    by = {}
    for idx, (d, mn) in enumerate(zip(ts.date, ts.hour * 60 + ts.minute)):
        if M(9, 30) <= mn < M(16, 0):
            by.setdefault(d, []).append((int(mn), idx))
    o5, h5, l5, c5, s5 = [], [], [], [], []; days = []
    for d in sorted(by):
        iso = d.isoformat()
        if not (START <= iso <= END) or d.weekday() > 4 or iso in hol or iso in early:
            continue
        mins = dict(by[d]); bars5, ok = [], True; pending = []
        for k in range(78):
            m0 = M(9, 30) + 5 * k; idxs = [mins[m] for m in range(m0, m0 + 5) if m in mins]
            if not idxs:
                ok = False; break
            pending.append((m0, [x for x in idxs]))
        if not ok:
            continue
        for m0, idxs in pending:
            o5.append(o[idxs[0]]); h5.append(max(h[i] for i in idxs)); l5.append(min(l[i] for i in idxs)); c5.append(c[idxs[-1]]); s5.append(s[idxs[-1]])
            bars5.append((m0, len(o5) - 1))
        days.append({"d": d, "bars1": sorted(by[d]), "bars5": bars5})
    return days, [np.array(x, float) for x in (o5, h5, l5, c5, s5)]


def trade_1m(day, tr, o, h, l, s, spread_mult=1.0):
    em = day["bars5"][tr["e"]][0]
    pos = {m: k for k, (m, _) in enumerate(day["bars1"])}
    if em not in pos:
        return None
    return orr.simulate_from(o, h, l, s, day["bars1"], pos[em], tr["sl"], tr["tp"], tr["be"], spread_mult)


def null_league(items, o, h, l, s, rng, runs=NULL_RUNS):
    prep = []
    for day, tr in items:
        cands = [k for k, (m, _) in enumerate(day["bars1"]) if M(9, 35) <= m <= M(15, 45) and m % 5 == 0]
        ent = tr["entry"]; prep.append((day["bars1"], cands, (ent - tr["sl"]) / ent, (tr["tp"] - ent) / ent, (tr["be"] - ent) / ent))
    means = []
    for _ in range(runs):
        rs = []
        for bars, cands, sd, td, bd in prep:
            k = cands[int(rng.integers(len(cands)))]; e = o[bars[k][1]]
            r = orr.simulate_from(o, h, l, s, bars, k, e * (1 - sd), e * (1 + td), e * (1 + bd))
            if r is not None:
                rs.append(r[0])
        means.append(float(np.mean(rs)) if rs else 0.0)
    return np.array(means)


def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
    os.makedirs(od, exist_ok=True); res = os.path.join(od, "RESULT.json")
    if os.path.exists(res):
        sys.exit("RESULT.json exists: this test is run ONCE. Refusing.")
    cal = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "famA", "calendar.json")))
    t, o, h, l, c, s = orr.load(path)
    days, (o5, h5, l5, c5, s5) = build_days(t, o, h, l, c, s, cal)
    rows = []; items = []
    for day in days:
        tr = orr.day_trade(day["bars5"], o5, h5, l5, c5, s5)
        if not tr:
            continue
        r1 = trade_1m(day, tr, o, h, l, s)
        if r1 is None:
            continue
        r2 = trade_1m(day, tr, o, h, l, s, 2.0)
        i1 = day["bars1"][[m for m, _ in day["bars1"]].index(day["bars5"][tr["e"]][0])][1]
        tr["entry"] = o[i1]; items.append((day, tr))
        rows.append({"d": day["d"], "r1": r1[0], "r5": tr["r"], "r1x2": r2[0] if r2 else r1[0]})
    n = len(rows); r1 = np.array([x["r1"] for x in rows]); r5 = np.array([x["r5"] for x in rows]); r2 = np.array([x["r1x2"] for x in rows])
    tstat, se = orr.nw_t(r1) if n > 5 else (0.0, 0.0)
    thirds = {}
    for nm, a, b in THIRDS:
        v = [x["r1"] for x in rows if a <= x["d"].isoformat() <= b]; thirds[nm] = {"n": len(v), "mean_r": float(np.mean(v)) if v else 0.0}
    rng = np.random.default_rng(20261205); nl = null_league(items, o, h, l, s, rng) if n else np.array([0.0]); p975 = float(np.percentile(nl, 97.5))
    rules = {"a_t_ge_2.8": bool(tstat >= 2.8), "b_mean_ge_0.05R": bool(n and r1.mean() >= 0.05), "c_two_of_three_thirds_positive": sum(1 for v in thirds.values() if v["mean_r"] > 0) >= 2,
             "d_spread_x2_positive": bool(n and r2.mean() > 0), "e_above_null_p975": bool(n and r1.mean() > p975), "f_above_null_mean": bool(n and r1.mean() > float(nl.mean()))}
    wk = {}
    for x in rows:
        wk.setdefault(x["d"].weekday(), []).append(x["r1"])
    out = {"spec": "docs/ORR_1MIN_REGISTRATION.md", "data_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "window": [START, END], "days_eligible": len(days), "trades": n,
           "mean_r_1min_management": float(r1.mean()) if n else None, "mean_r_5min_management_same_trades": float(r5.mean()) if n else None, "nw_t": float(tstat), "thirds": thirds,
           "spread_x2_mean_r": float(r2.mean()) if n else None, "null_mean_r": float(nl.mean()), "null_p975": p975, "null_runs": NULL_RUNS, "rules": rules, "PASS": bool(all(rules.values())),
           "stats_1min": orr.stats(r1), "stats_5min_same_trades": orr.stats(r5), "weekday_mean_r": {str(k): float(np.mean(v)) for k, v in sorted(wk.items())}}
    json.dump(out, open(res, "w"), indent=1)
    st1, st5 = out["stats_1min"], out["stats_5min_same_trades"]
    L = ["# ORR-1m result (run once)", "", "Spec: docs/ORR_1MIN_REGISTRATION.md. Window %s to %s, %d eligible days, %d trades, data sha256 %s..." % (START, END, len(days), n, out["data_sha256"][:16]), "",
         "**%s**" % ("PASSED its frozen rule (not established; same trades as famORR)" if out["PASS"] else "CLOSED: did not meet the frozen rule"), "",
         "| management | mean R | win/BE/loss % | PF | max DD (R) |", "|---|---|---|---|---|",
         "| 1-minute (this test) | %+.3f | %.0f/%.0f/%.0f | %s | %.1f |" % (st1.get("mean_r", 0), 100 * st1.get("win_pct", 0), 100 * st1.get("be_pct", 0), 100 * st1.get("loss_pct", 0), ("%.2f" % st1["profit_factor"]) if st1.get("profit_factor") else "n/a", st1.get("max_dd_r", 0)),
         "| 5-minute (famORR rule, same trades) | %+.3f | %.0f/%.0f/%.0f | %s | %.1f |" % (st5.get("mean_r", 0), 100 * st5.get("win_pct", 0), 100 * st5.get("be_pct", 0), 100 * st5.get("loss_pct", 0), ("%.2f" % st5["profit_factor"]) if st5.get("profit_factor") else "n/a", st5.get("max_dd_r", 0)),
         "", "NW t %.2f | spread x2 mean %+.3f R | null mean %+.3f, null 97.5th %+.3f (%d runs)" % (tstat, out["spread_x2_mean_r"] or 0, out["null_mean_r"], p975, NULL_RUNS),
         "", "Rules: " + ", ".join("%s=%s" % kv for kv in rules.items()), "", "Thirds: " + ", ".join("%s n=%d mean %+.3f R" % (k, v["n"], v["mean_r"]) for k, v in thirds.items()),
         "", "Weekday mean R (0=Mon): " + ", ".join("%s %+.3f" % kv for kv in out["weekday_mean_r"].items())]
    open(os.path.join(od, "RESULT.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()

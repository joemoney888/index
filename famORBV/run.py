"""ORB 15m on M5 with tick-volume VWAP variants, implementing docs/ORB_VWAP_REGISTRATION.md exactly (registered 6 Dec 2026, N 941,575). Deterministic; nothing tuned. Run ONCE.
Usage: python famORBV/run.py <5-minute csv.gz: t,o,h,l,c,spread,volume> [out_dir]. Volume is a broker TICK COUNT. Shorts are simulated on mirrored prices (-price)."""
import gzip, hashlib, importlib.util, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("ranch_run", os.path.join(HERE, "..", "famRANCH", "run.py"))
rr = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(rr)
M, simulate, nw_t, stats, ny_days, OOS, REP = rr.M, rr.simulate, rr.nw_t, rr.stats, rr.ny_days, rr.OOS, rr.REP
NULL_RUNS = 1000
VARIANTS = ["V0", "V1", "V2", "V3", "V4", "V5"]
Z_THR, DIST_ATR = 0.05, 1.0


def load_vol(path):
    a = np.loadtxt(gzip.open(path, "rt"), delimiter=",", skiprows=1)
    return a[:, 0].astype("int64"), a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5], a[:, 6]


def wilder_atr(h, l, c, n=14):
    tr = np.empty(len(c)); tr[0] = h[0] - l[0]
    tr[1:] = np.maximum.reduce([h[1:] - l[1:], np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])])
    atr = np.full(len(c), np.nan)
    if len(c) >= n:
        atr[n - 1] = tr[:n].mean()
        for i in range(n, len(c)):
            atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    return atr


def slope4(v):
    x = np.arange(4) - 1.5
    return float((x * (v - v.mean())).sum() / (x * x).sum())


def vwap_series(sess, h, l, c, vol):
    """VWAP after each completed bar of the session, anchored at the first bar. nan while cumulative volume is 0."""
    cv = cpv = 0.0; out = []
    for m, i in sess:
        tp = (h[i] + l[i] + c[i]) / 3; cv += vol[i]; cpv += tp * vol[i]
        out.append(cpv / cv if cv > 0 else np.nan)
    return np.array(out)


def passes(var, k, side, sess, c, vw, atr):
    """Filter at trigger bar k (position in sess). side +1 long, -1 short."""
    if var == "V0":
        return True
    i = sess[k][1]; a = atr[i]
    if not (a == a and a > 0) or np.isnan(vw[k]):
        return False
    if var == "V1":
        return bool(k >= 3 and not np.isnan(vw[k - 3]) and side * (vw[k] - vw[k - 3]) > 0)
    if var == "V5":
        return bool(abs(c[i] - vw[k]) <= DIST_ATR * a)
    if k < 3 or np.isnan(vw[k - 3:k + 1]).any():
        return False
    z = slope4(vw[k - 3:k + 1]) / a
    if not (side * z >= Z_THR):
        return False
    if var == "V2":
        return True
    if var == "V3":
        if k < 4 or np.isnan(vw[k - 4:k]).any():
            return False
        return bool(side * (z - slope4(vw[k - 4:k]) / a) >= 0)
    if var == "V4":
        if k < 1 or np.isnan(vw[k - 1]):
            return False
        return bool(side * (c[i] - vw[k]) > 0 and side * (c[sess[k - 1][1]] - vw[k - 1]) > 0)
    return False


def day_trade(sess, arrs, c, vw, atr, var):
    """sess: [(minute, idx)] 09:30..15:55 bars. Returns (spec or None, first_trigger_info) where first_trigger_info = (side, passes) for the day's first trigger (for the filter-contribution report)."""
    if len(sess) < 3 or [m for m, _ in sess[:3]] != [M(9, 30), M(9, 35), M(9, 40)]:
        return None, None
    o, h, l, _ = (arrs[1][0], arrs[1][1], arrs[1][2], None)
    ii = [i for _, i in sess]; RH = max(h[ii[0]], h[ii[1]], h[ii[2]]); RL = min(l[ii[0]], l[ii[1]], l[ii[2]])
    ex = next((k for k, (m, _) in enumerate(sess) if m >= M(15, 55)), len(sess) - 1)
    first = None
    for k in range(3, len(sess)):
        m = sess[k][0]
        if m > M(10, 55) or k + 1 >= len(sess):
            break
        i = ii[k]; side = 1 if c[i] > RH else (-1 if c[i] < RL else 0)
        if side == 0:
            continue
        ok = passes(var, k, side, sess, c, vw, atr)
        if first is None:
            first = (side, ok)
        if not ok:
            continue
        e = k + 1
        if sess[e][0] > M(11, 0) or sess[e][0] != sess[k][0] + 5:
            return None, first
        O, H, L = arrs[side]; fill = O[ii[e]]
        sl = RL if side == 1 else -RH
        if side == -1:
            fill = O[ii[e]]
        if fill <= sl or e >= ex:
            return None, first
        cand = [q for q, (mm, _) in enumerate(sess) if M(9, 50) <= mm <= M(11, 0)]
        return {"sign": side, "idx": ii, "start": e, "fill_mid": fill, "sl": sl, "tp": fill + (fill - sl), "exit_p": ex, "cand": cand}, first
    return None, first


def run_spec(sp, arrs, spread, mult=1.0):
    O, H, L = arrs[sp["sign"]]
    return simulate(O, H, L, spread, sp["idx"], sp["start"], sp["fill_mid"], sp["sl"], sp["tp"], sp["exit_p"], mult)


def null_dist(specs, arrs, spread, rng):
    pools = []
    for sp in specs:
        O, H, L = arrs[sp["sign"]]; d = (sp["fill_mid"] - sp["sl"]) / abs(sp["fill_mid"]); rs = []
        for k in sp["cand"]:
            if k >= sp["exit_p"]:
                continue
            e = O[sp["idx"][k]]; r = simulate(O, H, L, spread, sp["idx"], k, e, e - d * abs(e), e + d * abs(e), sp["exit_p"])
            if r is not None:
                rs.append(r[0])
        if rs:
            pools.append(np.array(rs))
    return np.array([float(np.mean([p[int(rng.integers(len(p)))] for p in pools])) if pools else 0.0 for _ in range(NULL_RUNS)])


def evaluate(var, trades, arrs, spread, seed, v0_mean):
    oos = sorted([x for x in trades if OOS[0] <= x[0] <= OOS[1]], key=lambda x: x[0])
    rep = sorted([x for x in trades if REP[0] <= x[0] <= REP[1]], key=lambda x: x[0])
    def rs_of(rows, mult=1.0):
        out = []
        for d, sp in rows:
            r = run_spec(sp, arrs, spread, mult)
            if r is not None:
                out.append((d, r[0], r[2], sp["sign"]))
        return out
    a, a2, b = rs_of(oos), rs_of(oos, 2.0), rs_of(rep)
    rs = np.array([x[1] for x in a]); n = len(rs)
    tstat = nw_t(rs)[0] if n > 5 else 0.0
    thirds = {nm: ({"n": int(len(rs[p])), "mean_r": float(rs[p].mean())} if len(p) else {"n": 0, "mean_r": 0.0}) for nm, p in zip(("T1", "T2", "T3"), np.array_split(np.arange(n), 3))}
    nl = null_dist([sp for _, sp in oos], arrs, spread, np.random.default_rng(seed)) if n else np.array([0.0])
    p975 = float(np.percentile(nl, 97.5))
    rl = {"a_t_ge_2.8": bool(tstat >= 2.8), "b_mean_ge_0.05R": bool(n and rs.mean() >= 0.05), "c_two_of_three_thirds_positive": sum(1 for v in thirds.values() if v["mean_r"] > 0) >= 2,
          "d_spread_x2_positive": bool(a2 and np.mean([x[1] for x in a2]) > 0), "e_above_null_p975": bool(n and rs.mean() > p975)}
    if var != "V0":
        rl["f_beats_V0_by_0.05R"] = bool(n and v0_mean is not None and rs.mean() - v0_mean >= 0.05)
    yearly = {}
    for d, r, _, _ in sorted(a + b):
        yearly.setdefault(d[:4], []).append(r)
    kinds = {}
    for x in a:
        kinds[x[2]] = kinds.get(x[2], 0) + 1
    return {"variant": var, "oos": stats(rs), "nw_t": float(tstat), "thirds": thirds, "spread_x2_mean_r": float(np.mean([x[1] for x in a2])) if a2 else None,
            "null_mean_r": float(nl.mean()), "null_p975": p975, "rules": rl, "PASS": bool(var != "V0" and all(rl.values())), "exit_kinds_oos": kinds,
            "side_oos": {nm: stats(np.array([x[1] for x in a if x[3] == sg])) for nm, sg in (("long", 1), ("short", -1))},
            "replication": stats(np.array([x[1] for x in b])), "yearly_mean_r": {y: {"n": len(v), "mean_r": float(np.mean(v))} for y, v in sorted(yearly.items())}}


def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else HERE
    os.makedirs(od, exist_ok=True); res = os.path.join(od, "RESULT.json")
    if os.path.exists(res):
        sys.exit("RESULT.json exists: this test is run ONCE. Refusing.")
    cal = json.load(open(os.path.join(HERE, "..", "famA", "calendar.json")))
    hol, early = set(cal["full_holidays"]), set(cal["early_close_1300"])
    t, o, h, l, c, s, vol = load_vol(path)
    atr = wilder_atr(h, l, c)
    arrs = {1: (o, h, l), -1: (-o, -l, -h)}
    days = ny_days(t); table = []
    for d in sorted(days):
        iso = d.isoformat(); bm = days[d]
        if not (OOS[0] <= iso <= REP[1]) or d.weekday() > 4 or iso in hol or iso in early:
            continue
        if sum(1 for m in bm if M(9, 30) <= m < M(16, 0)) < 78:
            continue
        sess = [(m, bm[m]) for m in sorted(bm) if M(9, 30) <= m <= M(15, 55)]
        table.append((iso, sess, vwap_series(sess, h, l, c, vol)))
    T = {v: [] for v in VARIANTS}; firsts = {v: [] for v in VARIANTS}; filtered_out = {v: 0 for v in VARIANTS}
    for iso, sess, vw in table:
        for v in VARIANTS:
            sp, first = day_trade(sess, arrs, c, vw, atr, v)
            if sp:
                T[v].append((iso, sp))
            elif first is not None:
                filtered_out[v] += 1
            if first is not None:
                firsts[v].append((iso, first[0], first[1]))
    blocks = {}
    v0_mean = None
    for k, v in enumerate(VARIANTS):
        blocks[v] = evaluate(v, T[v], arrs, s, 20261208 + k, v0_mean)
        if v == "V0":
            v0_mean = blocks[v]["oos"].get("mean_r")
    # filter contribution: V0 trades in OOS split by whether the variant's filter passes on the day's first trigger
    v0 = {d: sp for d, sp in T["V0"] if OOS[0] <= d <= OOS[1]}
    contrib = {}
    for v in VARIANTS[1:]:
        ps, fl = [], []
        for d, side, ok in firsts[v]:
            if d in v0:
                r = run_spec(v0[d], arrs, s)
                if r is not None:
                    (ps if ok else fl).append(r[0])
        contrib[v] = {"pass_n": len(ps), "pass_mean_r": float(np.mean(ps)) if ps else None, "fail_n": len(fl), "fail_mean_r": float(np.mean(fl)) if fl else None}
    out = {"spec": "docs/ORB_VWAP_REGISTRATION.md", "N": 941575, "data_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "volume_is": "OANDA tick count (not exchange volume)",
           "oos_window": OOS, "replication_window": REP, "days_eligible": len(table), "variants": blocks, "filter_contribution_v0_trades_oos": contrib, "days_with_trigger_but_no_trade": filtered_out,
           "any_pass": bool(any(b["PASS"] for b in blocks.values()))}
    json.dump(out, open(res, "w"), indent=1)
    L = ["# ORB 15m on M5 with tick-volume VWAP variants: result (run once)", "", "Spec: docs/ORB_VWAP_REGISTRATION.md (N 941,575). OOS %s to %s decides; replication %s to %s is descriptive. Volume = OANDA tick count. Data sha256 %s..." % (OOS[0], OOS[1], REP[0], REP[1], out["data_sha256"][:16]), "",
         "**%s**" % ("At least one variant PASSED its frozen rule ('passed, not established')" if out["any_pass"] else "V1 to V5 all CLOSED: none met the frozen rule (V0 is the plain-breakout control)"), "",
         "| variant | OOS trades | mean R | NW t | win/BE/loss % | PF | spread x2 | null mean | null 97.5th | thirds | PASS |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for nm, b in blocks.items():
        p = b["oos"]
        L.append("| %s | %d | %+.3f | %.2f | %.0f/%.0f/%.0f | %s | %s | %+.3f | %+.3f | %s | %s |" % (nm, p.get("n", 0), p.get("mean_r", 0), b["nw_t"], 100 * p.get("win_pct", 0), 100 * p.get("be_pct", 0), 100 * p.get("loss_pct", 0),
                 ("%.2f" % p["profit_factor"]) if p.get("profit_factor") else "n/a", ("%+.3f" % b["spread_x2_mean_r"]) if b["spread_x2_mean_r"] is not None else "n/a", b["null_mean_r"], b["null_p975"],
                 "/".join("%+.2f" % v["mean_r"] for v in b["thirds"].values()), "control" if nm == "V0" else b["PASS"]))
    L += ["", "## Filter contribution: V0 breakouts (OOS) whose first trigger passes vs fails each filter", "", "| variant | pass n | pass mean R | fail n | fail mean R |", "|---|---|---|---|---|"]
    for v, x in contrib.items():
        L.append("| %s | %d | %s | %d | %s |" % (v, x["pass_n"], ("%+.3f" % x["pass_mean_r"]) if x["pass_mean_r"] is not None else "n/a", x["fail_n"], ("%+.3f" % x["fail_mean_r"]) if x["fail_mean_r"] is not None else "n/a"))
    L += ["", "## Replication 2025-26 (descriptive) and long/short split", ""]
    for nm, b in blocks.items():
        r = b["replication"]; sd = b["side_oos"]
        L.append("- %s: replication %d trades mean %+.3f R; OOS long %d (%+.3f R), short %d (%+.3f R)" % (nm, r.get("n", 0), r.get("mean_r", 0) or 0, sd["long"].get("n", 0), sd["long"].get("mean_r", 0) or 0, sd["short"].get("n", 0), sd["short"].get("mean_r", 0) or 0))
    years = sorted({y for b in blocks.values() for y in b["yearly_mean_r"]})
    L += ["", "## Year by year, mean R (n)", "", "| variant | " + " | ".join(years) + " |", "|---|" + "---|" * len(years)]
    for nm, b in blocks.items():
        L.append("| %s | " % nm + " | ".join(("%+.3f (%d)" % (b["yearly_mean_r"][y]["mean_r"], b["yearly_mean_r"][y]["n"])) if y in b["yearly_mean_r"] else "-" for y in years) + " |")
    L += ["", "## Decision rules"] + ["- %s: %s" % (nm, ", ".join("%s=%s" % kv for kv in b["rules"].items())) for nm, b in blocks.items() if nm != "V0"]
    open(os.path.join(od, "RESULT.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()

"""Fair Value Gap (FVG) retest runner, implementing docs/FVG_REGISTRATION.md exactly (registered 5 Dec 2026, N 941,569). Deterministic; nothing tuned. Run ONCE.
Usage: python famFVG/run.py <NAS100 5-minute csv.gz: t,o,h,l,c,spread> [out_dir]
15-minute bars are built from the 5-minute file (bars named by opening time, America/New_York). Shorts are simulated on mirrored prices (-price) so one long simulator is reused."""
import hashlib, importlib.util, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("ranch_run", os.path.join(HERE, "..", "famRANCH", "run.py"))
rr = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(rr)
M, simulate, nw_t, stats, load, ny_days = rr.M, rr.simulate, rr.nw_t, rr.stats, rr.load, rr.ny_days

OOS, REP = rr.OOS, rr.REP
NULL_RUNS = 1000
VARIANTS = {"V025": 0.25, "V050": 0.50, "V100": 1.00}
S_FIRST, S_LAST, EXIT_MIN, NULL_LO, NULL_HI, EXPIRY = M(9, 30), M(15, 45), M(15, 45), M(9, 45), M(15, 30), 4


def build_15m(t, o, h, l, c, s):
    df = pd.DataFrame({"k": t // 900, "o": o, "h": h, "l": l, "c": c, "s": s})
    g = df.groupby("k", sort=True)
    a = pd.DataFrame({"o": g["o"].first(), "h": g["h"].max(), "l": g["l"].min(), "c": g["c"].last(), "s": g["s"].mean()})
    return (a.index.values * 900).astype("int64"), a["o"].values, a["h"].values, a["l"].values, a["c"].values, a["s"].values


def wilder_atr(h, l, c, n=14):
    tr = np.empty(len(c)); tr[0] = h[0] - l[0]
    tr[1:] = np.maximum.reduce([h[1:] - l[1:], np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])])
    atr = np.full(len(c), np.nan)
    if len(c) < n:
        return atr
    atr[n - 1] = tr[:n].mean()
    for i in range(n, len(c)):
        atr[i] = (atr[i - 1] * (n - 1) + tr[i]) / n
    return atr


def day_trade(sess, arrs, atr, sess5, arrs5, thr):
    """sess: [(minute, index)] of 15-minute bars 09:30..15:45 (signals); sess5: same for 5-minute bars 09:30..15:55 (order fills and trade management on finer data).
    arrs/arrs5: {+1: (O,H,L), -1: mirrored}. Returns (spec or None, n_signals, n_unfilled). One trade per day. Short = long form on mirrored arrays."""
    n = len(sess); idx = [i for _, i in sess]; m5 = [m for m, _ in sess5]; idx5 = [i for _, i in sess5]
    ex = next((k for k, m in enumerate(m5) if m >= EXIT_MIN), len(m5) - 1)
    cand = [k for k, m in enumerate(m5) if NULL_LO <= m <= NULL_HI]
    k = 2; sig = unf = 0
    while k < n:
        hit = None
        for sd, (O, H, L) in arrs.items():
            a = atr[idx[k]]
            if a == a and L[idx[k]] > H[idx[k - 2]] and (L[idx[k]] - H[idx[k - 2]]) >= thr * a:
                hit = sd; break
        if hit is None:
            k += 1; continue
        sd = hit; O, H, L = arrs[sd]; O5, H5, L5 = arrs5[sd]; sig += 1
        level, sl = L[idx[k]], L[idx[k - 1]]
        if level <= sl:
            unf += 1; k += 1; continue
        t0 = sess[k][0] + 15; t1 = sess[k][0] + 15 * (EXPIRY + 1)            # order live from the close of bar i to the end of bar i+4
        f = next((j for j, m in enumerate(m5) if t0 <= m < min(t1, EXIT_MIN) and L5[idx5[j]] <= level), None)
        if f is None:
            unf += 1; k += EXPIRY + 1; continue
        fill = min(level, O5[idx5[f]])
        if fill <= sl or f >= ex:
            unf += 1; k += EXPIRY + 1; continue
        return {"sign": sd, "idx": idx5, "start": f, "fill_mid": fill, "sl": sl, "tp": fill + (fill - sl), "exit_p": ex, "cand": cand}, sig, unf
    return None, sig, unf


def sim_limit(O, H, L, spread, idx, start, fill_mid, sl, tp, exit_p, mult=1.0):
    """Limit-order trade. On the FILL bar only the stop is checked (a high on that bar may have come before the fill, so the target cannot be credited there); from the next bar, stop before target."""
    if exit_p <= start:
        return None
    fill = fill_mid + mult * spread[idx[start]] / 2; risk = fill - sl
    if risk <= 0:
        return None
    if L[idx[start]] <= sl:
        return (sl - mult * spread[idx[start]] / 2 - fill) / risk, start, "stop"
    for p in range(start + 1, exit_p + 1):
        i = idx[p]
        if p == exit_p:
            px, kind = O[i], "time"
        elif O[i] <= sl:
            px, kind = O[i], "stop"
        elif L[i] <= sl:
            px, kind = sl, "stop"
        elif H[i] >= tp:
            px, kind = tp, "target"
        else:
            continue
        return (px - mult * spread[i] / 2 - fill) / risk, p, kind
    return None


def run_spec(sp, arrs, spread, mult=1.0):
    O, H, L = arrs[sp["sign"]]
    return sim_limit(O, H, L, spread, sp["idx"], sp["start"], sp["fill_mid"], sp["sl"], sp["tp"], sp["exit_p"], mult)


def null_dist(specs, arrs, spread, rng):
    pools = []
    for sp in specs:
        O, H, L = arrs[sp["sign"]]; ent0 = abs(sp["fill_mid"]); d = (sp["fill_mid"] - sp["sl"]) / ent0; rs = []
        for k in sp["cand"]:
            if k >= sp["exit_p"]:
                continue
            e = O[sp["idx"][k]]; r = simulate(O, H, L, spread, sp["idx"], k, e, e - d * abs(e), e + d * abs(e), sp["exit_p"])
            if r is not None:
                rs.append(r[0])
        if rs:
            pools.append(np.array(rs))
    return np.array([float(np.mean([p[int(rng.integers(len(p)))] for p in pools])) if pools else 0.0 for _ in range(NULL_RUNS)])


def evaluate(name, trades, arrs, spread, seed, signals, unfilled):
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
    thirds = {}
    for nm, part in zip(("T1", "T2", "T3"), np.array_split(np.arange(n), 3)):
        v = rs[part] if len(part) else np.array([]); thirds[nm] = {"n": int(len(v)), "mean_r": float(v.mean()) if len(v) else 0.0}
    nl = null_dist([sp for _, sp in oos], arrs, spread, np.random.default_rng(seed)) if n else np.array([0.0])
    p975 = float(np.percentile(nl, 97.5))
    rl = {"a_t_ge_2.8": bool(tstat >= 2.8), "b_mean_ge_0.05R": bool(n and rs.mean() >= 0.05),
          "c_two_of_three_thirds_positive": sum(1 for v in thirds.values() if v["mean_r"] > 0) >= 2,
          "d_spread_x2_positive": bool(a2 and np.mean([x[1] for x in a2]) > 0), "e_above_null_p975": bool(n and rs.mean() > p975)}
    yearly = {}
    for d, r, _, _ in sorted(a + b):
        yearly.setdefault(d[:4], []).append(r)
    side = {nm: stats(np.array([x[1] for x in a if x[3] == sg])) for nm, sg in (("long", 1), ("short", -1))}
    kinds = {}
    for x in a:
        kinds[x[2]] = kinds.get(x[2], 0) + 1
    return {"variant": name, "oos": stats(rs), "nw_t": float(tstat), "thirds": thirds, "spread_x2_mean_r": float(np.mean([x[1] for x in a2])) if a2 else None,
            "null_mean_r": float(nl.mean()), "null_p975": p975, "rules": rl, "PASS": bool(all(rl.values())), "exit_kinds_oos": kinds, "side_oos": side,
            "replication": stats(np.array([x[1] for x in b])), "signals_oos_rep": signals, "unfilled_oos_rep": unfilled,
            "yearly_mean_r": {y: {"n": len(v), "mean_r": float(np.mean(v))} for y, v in sorted(yearly.items())}}


def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else HERE
    os.makedirs(od, exist_ok=True); res = os.path.join(od, "RESULT.json")
    if os.path.exists(res):
        sys.exit("RESULT.json exists: this test is run ONCE. Refusing.")
    cal = json.load(open(os.path.join(HERE, "..", "famA", "calendar.json")))
    hol, early = set(cal["full_holidays"]), set(cal["early_close_1300"])
    t5, o5, h5, l5, c5, s5 = load(path)
    t, o, h, l, c, s = build_15m(t5, o5, h5, l5, c5, s5)
    atr = wilder_atr(h, l, c)
    arrs = {1: (o, h, l), -1: (-o, -l, -h)}
    arrs5 = {1: (o5, h5, l5), -1: (-o5, -l5, -h5)}
    days = ny_days(t); days5 = ny_days(t5); table = []
    for d in sorted(days):
        iso = d.isoformat(); bm = days[d]
        if not (OOS[0] <= iso <= REP[1]) or d.weekday() > 4 or iso in hol or iso in early:
            continue
        sess = [(m, bm[m]) for m in sorted(bm) if S_FIRST <= m <= S_LAST]
        b5 = days5.get(d, {}); sess5 = [(m, b5[m]) for m in sorted(b5) if S_FIRST <= m <= M(15, 55)]
        if len(sess) >= 26 and len(sess5) >= 72:
            table.append((iso, sess, sess5))
    blocks = {}
    for k, (name, thr) in enumerate(VARIANTS.items()):
        trades = []; sg = {"oos": 0, "rep": 0}; un = {"oos": 0, "rep": 0}
        for iso, sess, sess5 in table:
            sp, ns, nu = day_trade(sess, arrs, atr, sess5, arrs5, thr)
            w = "oos" if iso <= OOS[1] else "rep"
            sg[w] += ns; un[w] += nu
            if sp:
                trades.append((iso, sp))
        blocks[name] = evaluate(name, trades, arrs5, s5, 20261207 + k, sg, un)
    out = {"spec": "docs/FVG_REGISTRATION.md", "N": 941569, "data_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "oos_window": OOS, "replication_window": REP,
           "days_eligible": len(table), "variants": blocks, "any_pass": bool(any(b["PASS"] for b in blocks.values()))}
    json.dump(out, open(res, "w"), indent=1)
    L = ["# FVG retest, three gap-size variants: result (run once)", "", "Spec: docs/FVG_REGISTRATION.md (N 941,569). OOS %s to %s decides; replication %s to %s is descriptive. Data sha256 %s..." % (OOS[0], OOS[1], REP[0], REP[1], out["data_sha256"][:16]), "",
         "**%s**" % ("At least one variant PASSED its frozen rule ('passed, not established')" if out["any_pass"] else "All three variants CLOSED: none met the frozen rule"), "",
         "| variant | OOS trades | mean R | NW t | win/BE/loss % | PF | spread x2 | null mean | null 97.5th | thirds | PASS |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for nm, b in blocks.items():
        p = b["oos"]
        L.append("| %s | %d | %+.3f | %.2f | %.0f/%.0f/%.0f | %s | %s | %+.3f | %+.3f | %s | %s |" % (nm, p.get("n", 0), p.get("mean_r", 0), b["nw_t"], 100 * p.get("win_pct", 0), 100 * p.get("be_pct", 0), 100 * p.get("loss_pct", 0),
                 ("%.2f" % p["profit_factor"]) if p.get("profit_factor") else "n/a", ("%+.3f" % b["spread_x2_mean_r"]) if b["spread_x2_mean_r"] is not None else "n/a", b["null_mean_r"], b["null_p975"],
                 "/".join("%+.2f" % v["mean_r"] for v in b["thirds"].values()), b["PASS"]))
    L += ["", "## Replication 2025-26 (descriptive), long/short split, signals", ""]
    for nm, b in blocks.items():
        r = b["replication"]; sd = b["side_oos"]
        L.append("- %s: replication %d trades mean %+.3f R; OOS long %d (%+.3f R), short %d (%+.3f R); signals OOS/rep %s, unfilled %s" % (nm, r.get("n", 0), r.get("mean_r", 0) or 0, sd["long"].get("n", 0), sd["long"].get("mean_r", 0) or 0, sd["short"].get("n", 0), sd["short"].get("mean_r", 0) or 0, b["signals_oos_rep"], b["unfilled_oos_rep"]))
    years = sorted({y for b in blocks.values() for y in b["yearly_mean_r"]})
    L += ["", "## Year by year, mean R (n)", "", "| variant | " + " | ".join(years) + " |", "|---|" + "---|" * len(years)]
    for nm, b in blocks.items():
        L.append("| %s | " % nm + " | ".join(("%+.3f (%d)" % (b["yearly_mean_r"][y]["mean_r"], b["yearly_mean_r"][y]["n"])) if y in b["yearly_mean_r"] else "-" for y in years) + " |")
    L += ["", "## Decision rules"] + ["- %s: %s" % (nm, ", ".join("%s=%s" % kv for kv in b["rules"].items())) for nm, b in blocks.items()]
    open(os.path.join(od, "RESULT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

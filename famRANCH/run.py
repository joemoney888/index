"""Trading Ranch five-rule out-of-sample runner, implementing docs/RANCH_OOS_REGISTRATION.md exactly (registered 5 Dec 2026, N 941,566). Deterministic given the data; nothing tuned. Run ONCE.
Usage: python famRANCH/run.py <NAS100 5-minute csv.gz: t,o,h,l,c,spread> [out_dir]
Bars are named by their OPENING time. Prices are OANDA MID; a long pays the half-spread of its entry bar above the fill and gives up the half-spread of its exit bar.
Clarifications made before any run (they follow the registration, no number changes): (1) Double Greenie's 'previous trading day' is the previous weekday that is not a full holiday in famA/calendar.json, and its close is the close of that day's last bar at or before 15:55 (early-close days therefore use 12:55);
(2) in the OG control a bar that touches both sides of the range on its first breakout bar is skipped; (3) Rule 3 uses Tokyo weekdays and no US calendar; (4) the random-entry null precomputes each trade's outcome for every candidate entry bar, which is exactly equal to simulating each random draw."""
import gzip, hashlib, importlib.util, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
_sp = importlib.util.spec_from_file_location("orr_run", os.path.join(HERE, "..", "famORR", "run.py"))
orr = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(orr)
load, nw_t, M, stats = orr.load, orr.nw_t, orr.M, orr.stats

NY, TK = "America/New_York", "Asia/Tokyo"
OOS, REP = ("2021-05-20", "2024-12-31"), ("2025-01-02", "2026-11-17")
NULL_RUNS = 1000
PCT = {"pink": (0.002199, 0.004397), "sunrise": (0.002773, 0.005546), "tokyo": (0.001628, 0.003257), "greenie": (0.003270, 0.004359)}
VENDOR_AVG_R = {"pink": 0.15, "sunrise": 0.23, "golden": 0.41, "tokyo": 0.17, "greenie": 0.20}      # approx average trade / dollar risk from the pages
ENTRY_WINDOW = {"pink": (M(10, 0), M(11, 0)), "sunrise": (M(9, 35), M(12, 30)), "golden": (M(9, 35), M(12, 30)), "tokyo": (M(9, 15), M(12, 15)), "greenie": (M(10, 0), M(14, 0))}


# ---------------------------------------------------------------- simulation
def simulate(o, h, l, spread, idx, start, fill_mid, sl, tp, exit_p, mult=1.0, be_trig=None):
    """idx: array indices of one session in time order. start: position of the entry bar. fill_mid: mid fill price (the open for a market entry, max(level, open) for a stop-order entry).
    exit_p: position of the time-exit bar (exit at its open). Stop is checked before target in every bar (adverse order); a bar opening beyond the stop fills at that open;
    break-even (optional) moves the stop to the entry mid from the NEXT bar. Returns (R, exit_position, kind) or None."""
    if exit_p <= start:
        return None
    i0 = idx[start]; fill = fill_mid + mult * spread[i0] / 2; risk = fill - sl
    if risk <= 0:
        return None
    cur = sl; be_on = False; px = None; kind = "time"; ex = exit_p
    for p in range(start, exit_p + 1):
        i = idx[p]
        if p == exit_p:
            px = o[i]; kind = "time"; ex = p; break
        if p > start and o[i] <= cur:
            px = o[i]; kind = "be" if be_on else "stop"; ex = p; break
        if l[i] <= cur:
            px = cur; kind = "be" if be_on else "stop"; ex = p; break
        if h[i] >= tp:
            px = tp; kind = "target"; ex = p; break
        if be_trig is not None and (not be_on) and h[i] >= be_trig:
            be_on = True; cur = max(cur, fill_mid)
    return (px - mult * spread[idx[ex]] / 2 - fill) / risk, ex, kind


# ---------------------------------------------------------------- calendars and day tables
def ny_days(t):
    ts = pd.to_datetime(t, unit="s", utc=True).tz_convert(NY)
    days = {}
    for k, (d, mn) in enumerate(zip(ts.date, ts.hour * 60 + ts.minute)):
        days.setdefault(d, {})[int(mn)] = k
    return days


def tokyo_days(t):
    ts = pd.to_datetime(t, unit="s", utc=True).tz_convert(TK)
    days = {}
    for k, (d, mn) in enumerate(zip(ts.date, ts.hour * 60 + ts.minute)):
        days.setdefault(d, {})[int(mn)] = k
    return days


def sess_list(bm, lo=M(9, 30), hi=M(15, 55)):
    return [(m, bm[m]) for m in sorted(bm) if lo <= m <= hi]


def mk(sess, start, fill_mid, sl, tp, lo, hi, be_trig=None, exit_min=M(15, 55), tag=""):
    ex = next((k for k, (m, _) in enumerate(sess) if m >= exit_min), len(sess) - 1)
    return {"idx": [i for _, i in sess], "start": start, "fill_mid": fill_mid, "sl": sl, "tp": tp, "exit_p": ex, "be_trig": be_trig,
            "cand": [k for k, (m, _) in enumerate(sess) if lo <= m <= hi], "mins": [m for m, _ in sess], "tag": tag}


# ---------------------------------------------------------------- rules (return a trade spec dict or None)
def dip_reclaim(sess, o, h, l, c, RL, dip_from, rec_last, entry_last, pct, lo_hi, tag):
    dip = next((k for k, (m, i) in enumerate(sess) if m >= dip_from and l[i] < RL), None)
    if dip is None:
        return None
    rec = next((k for k in range(dip, len(sess)) if sess[k][0] <= rec_last and c[sess[k][1]] > RL), None)
    if rec is None or rec + 1 >= len(sess) or sess[rec + 1][0] != sess[rec][0] + 5 or sess[rec + 1][0] > entry_last:
        return None
    e = rec + 1; ie = sess[e][1]; sl = RL * (1 - pct[0]); tp = RL * (1 + pct[1])
    if o[ie] >= tp or o[ie] <= sl:
        return None
    return mk(sess, e, o[ie], sl, tp, lo_hi[0], lo_hi[1], tag=tag)


def rule_pink(bm, o, h, l, c):
    rng = [bm.get(m) for m in range(M(9, 30), M(10, 0), 5)]
    if any(x is None for x in rng):
        return None
    return dip_reclaim(sess_list(bm), o, h, l, c, min(l[i] for i in rng), M(10, 0), M(10, 55), M(11, 0), PCT["pink"], ENTRY_WINDOW["pink"], "pink")


def rule_sunrise(bm, o, h, l, c, golden_ok=None):
    pre = [bm[m] for m in range(M(8, 0), M(9, 30), 5) if m in bm]
    if len(pre) < 16:
        return None
    tag = "sunrise" if golden_ok is None else "golden"
    if golden_ok is not None and not golden_ok:
        return None
    return dip_reclaim(sess_list(bm), o, h, l, c, min(l[i] for i in pre), M(9, 35), M(12, 25), M(12, 30), PCT["sunrise"], ENTRY_WINDOW[tag], tag)


def stop_order_entry(sess, o, h, l, RH, lo, hi, run_cap_w, sl, tp, tag):
    """First bar opening in [lo, hi] whose high reaches RH. Fill = max(RH, open). Skip if the fill is more than run_cap_w above RH (None = no cap) or at/above the target."""
    e = next((k for k, (m, i) in enumerate(sess) if lo <= m <= hi and h[i] >= RH), None)
    if e is None:
        return None
    fill = max(RH, o[sess[e][1]])
    if (run_cap_w is not None and fill > RH + run_cap_w) or fill >= tp or fill <= sl:
        return None
    return mk(sess, e, fill, sl, tp, lo, hi, tag=tag)


def rule_greenie(bm, o, h, l, c, prev_green):
    if not prev_green:
        return None
    rng = [bm.get(m) for m in range(M(9, 30), M(10, 0), 5)]
    if any(x is None for x in rng):
        return None
    RH = max(h[i] for i in rng); W = RH - min(l[i] for i in rng)
    return stop_order_entry(sess_list(bm), o, h, l, RH, M(10, 0), M(14, 0), 0.20 * W, RH * (1 - PCT["greenie"][0]), RH * (1 + PCT["greenie"][1]), "greenie")


def rule_tokyo(bm, o, h, l, c):
    rng = [bm.get(m) for m in (M(9, 0), M(9, 5), M(9, 10))]
    if any(x is None for x in rng):
        return None
    sess = sess_list(bm, M(9, 0), M(15, 15))
    if sum(1 for m, _ in sess if m <= M(15, 10)) < 68:          # at least 90% of the 75 bars from 09:00 to 15:10
        return None
    RH = max(h[i] for i in rng)
    sl, tp = RH * (1 - PCT["tokyo"][0]), RH * (1 + PCT["tokyo"][1])
    tr = stop_order_entry(sess, o, h, l, RH, M(9, 15), M(12, 15), None, sl, tp, "tokyo")
    if tr is not None:
        tr["exit_p"] = next((k for k, (m, _) in enumerate(sess) if m >= M(15, 15)), len(sess) - 1)      # exit at the open of the 15:15 Tokyo bar (last bar if absent)
    return tr


def rule_og(bm, o, h, l, c, side):
    """Descriptive control. side 'both' or 'long'. Returns (spec, direction) with direction +1/-1, or None. For a short, the spec is built on mirrored prices (caller mirrors arrays)."""
    rng = [bm.get(m) for m in (M(9, 30), M(9, 35), M(9, 40))]
    if any(x is None for x in rng):
        return None
    RH = max(h[i] for i in rng); RL = min(l[i] for i in rng); W = RH - RL
    sess = sess_list(bm)
    for k, (m, i) in enumerate(sess):
        if not (M(9, 45) <= m <= M(15, 45)):
            continue
        up, dn = h[i] >= RH, l[i] <= RL
        if up and dn:
            return None
        if up or (dn and side == "both"):
            return (k, sess, RH, RL, W, 1 if up else -1)
    return None


# ---------------------------------------------------------------- filters needing history
def ema_series(vals, n):
    a = 2.0 / (n + 1); out = np.empty(len(vals)); out[0] = vals[0]
    for k in range(1, len(vals)):
        out[k] = out[k - 1] + a * (vals[k] - out[k - 1])
    return out


def golden_map(t, c):
    """15-minute closes (last 5-minute close of each 15-minute group) with EMA72 and EMA89, first 200 candles ignored. Returns dict group_key -> (close, ema72, ema89)."""
    keys = t // 900
    last = {}
    for k in range(len(t)):
        last[int(keys[k])] = c[k]
    ks = sorted(last); cl = np.array([last[k] for k in ks])
    e72, e89 = ema_series(cl, 72), ema_series(cl, 89)
    return {k: (cl[j], e72[j], e89[j]) for j, k in enumerate(ks) if j >= 200}


# ---------------------------------------------------------------- null (random entry bar) and statistics
def null_dist(specs, o, h, l, spread, rng):
    arrs = []
    for sp in specs:
        idx = sp["idx"]; ent0 = sp["fill_mid"]; sd = (ent0 - sp["sl"]) / ent0; td = (sp["tp"] - ent0) / ent0; rs = []
        for k in sp["cand"]:
            if k >= sp["exit_p"]:
                continue
            ent = o[idx[k]]
            r = simulate(o, h, l, spread, idx, k, ent, ent * (1 - sd), ent * (1 + td), sp["exit_p"])
            if r is not None:
                rs.append(r[0])
        if rs:
            arrs.append(np.array(rs))
    means = np.empty(NULL_RUNS)
    for j in range(NULL_RUNS):
        means[j] = float(np.mean([a[int(rng.integers(len(a)))] for a in arrs])) if arrs else 0.0
    return means


def evaluate(name, trades_all, o, h, l, spread, seed):
    """trades_all: list of (date_iso, spec). Returns the OOS decision block and the replication block."""
    oos = sorted([(d, sp) for d, sp in trades_all if OOS[0] <= d <= OOS[1]], key=lambda x: x[0])
    rep = sorted([(d, sp) for d, sp in trades_all if REP[0] <= d <= REP[1]], key=lambda x: x[0])
    run = lambda sp, mult=1.0: simulate(o, h, l, spread, sp["idx"], sp["start"], sp["fill_mid"], sp["sl"], sp["tp"], sp["exit_p"], mult, sp["be_trig"])
    def rs_of(rows, mult=1.0):
        out = []
        for d, sp in rows:
            r = run(sp, mult)
            if r is not None:
                out.append((d, r[0], r[2]))
        return out
    a = rs_of(oos); a2 = rs_of(oos, 2.0); b = rs_of(rep)
    rs = np.array([x[1] for x in a]); n = len(rs)
    tstat, _ = nw_t(rs) if n > 5 else (0.0, 0.0)
    thirds = {}
    for nm, part in zip(("T1", "T2", "T3"), np.array_split(np.arange(n), 3)):
        v = rs[part] if len(part) else np.array([]); thirds[nm] = {"n": int(len(v)), "mean_r": float(v.mean()) if len(v) else 0.0}
    nl = null_dist([sp for _, sp in oos], o, h, l, spread, np.random.default_rng(seed)) if n else np.array([0.0])
    p975 = float(np.percentile(nl, 97.5))
    ra = bool(tstat >= 2.8); rb = bool(n and rs.mean() >= 0.05); rc = sum(1 for v in thirds.values() if v["mean_r"] > 0) >= 2
    rd = bool(a2 and np.mean([x[1] for x in a2]) > 0); re_ = bool(n and rs.mean() > p975)
    yearly = {}
    for d, r, _ in sorted(a + b):
        yearly.setdefault(d[:4], []).append(r)
    kinds = {}
    for _, _, k in a:
        kinds[k] = kinds.get(k, 0) + 1
    return {"rule": name, "oos": stats(rs), "nw_t": float(tstat), "thirds": thirds, "spread_x2_mean_r": float(np.mean([x[1] for x in a2])) if a2 else None,
            "null_mean_r": float(nl.mean()), "null_p975": p975, "exit_kinds_oos": kinds,
            "rules": {"a_t_ge_2.8": ra, "b_mean_ge_0.05R": rb, "c_two_of_three_thirds_positive": bool(rc), "d_spread_x2_positive": rd, "e_above_null_p975": re_},
            "PASS": bool(ra and rb and rc and rd and re_),
            "replication": stats(np.array([x[1] for x in b])), "vendor_avg_trade_r_approx": VENDOR_AVG_R.get(name),
            "yearly_mean_r": {y: {"n": len(v), "mean_r": float(np.mean(v))} for y, v in sorted(yearly.items())}}


def og_control(table, o, h, l, spread, side):
    """Descriptive only. table: list of (date_iso, bm). Mirrors prices for shorts so the long simulator is reused."""
    om, hm, lm = -o, -l, -h
    out = {"oos": [], "rep": []}
    for d, bm in table:
        r = rule_og(bm, o, h, l, None, side)
        if r is None:
            continue
        k, sess, RH, RL, W, dirn = r
        idx = [i for _, i in sess]; i = idx[k]
        if dirn == 1:
            level = RH; fill = max(RH, o[i])
            if fill > RH + 0.2 * W: continue
            tp = RH + W; sl = RL; arr = (o, h, l)
        else:
            level = RL; fill = min(RL, o[i])
            if fill < RL - 0.2 * W: continue
            arr = (om, hm, lm); fill = -fill; tp = -(RL - W); sl = -RH
        ex = next((j for j, (m, _) in enumerate(sess) if m >= M(15, 55)), len(sess) - 1)
        be = fill + 0.5 * (tp - fill)
        res = simulate(arr[0], arr[1], arr[2], spread, idx, k, fill, sl, tp, ex, 1.0, be)
        if res is None:
            continue
        key = "oos" if OOS[0] <= d <= OOS[1] else ("rep" if REP[0] <= d <= REP[1] else None)
        if key:
            out[key].append((res[0], res[2], dirn))
    def summ(rows):
        a = np.array([x[0] for x in rows]); kinds = {}
        for _, k, _ in rows:
            kinds[k] = kinds.get(k, 0) + 1
        return {**stats(a), "exit_kinds": kinds}
    return {"side": side, "oos": summ(out["oos"]), "replication": summ(out["rep"])}


# ---------------------------------------------------------------- main
def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else HERE
    os.makedirs(od, exist_ok=True); res = os.path.join(od, "RESULT.json")
    if os.path.exists(res):
        sys.exit("RESULT.json exists: this test is run ONCE. Refusing.")
    cal = json.load(open(os.path.join(HERE, "..", "famA", "calendar.json")))
    hol, early = set(cal["full_holidays"]), set(cal["early_close_1300"])
    t, o, h, l, c, s = load(path)
    nyd = ny_days(t); tkd = tokyo_days(t)
    lo_all, hi_all = OOS[0], REP[1]
    gmap = golden_map(t, c)
    table = []
    for d in sorted(nyd):
        iso = d.isoformat(); bm = nyd[d]
        if not (lo_all <= iso <= hi_all) or d.weekday() > 4 or iso in hol or iso in early:
            continue
        if sum(1 for m in bm if M(9, 30) <= m < M(16, 0)) < 78:
            continue
        table.append((iso, bm))
    closes = {}
    for d in sorted(nyd):                                              # previous-session green flag for Double Greenie
        iso = d.isoformat(); bm = nyd[d]
        if M(9, 30) in bm:
            last = max((m for m in bm if m <= M(15, 55)), default=None)
            if last is not None and last >= M(12, 55):
                closes[iso] = c[bm[last]] > o[bm[M(9, 30)]]
    allday = sorted(closes)
    def prev_green(iso):
        dd = pd.Timestamp(iso) - pd.Timedelta(days=1)
        while dd.weekday() > 4 or dd.date().isoformat() in hol:
            dd -= pd.Timedelta(days=1)
        return closes.get(dd.date().isoformat(), False)
    T = {"pink": [], "sunrise": [], "golden": [], "greenie": [], "tokyo": []}
    for iso, bm in table:
        for name, fn in (("pink", lambda: rule_pink(bm, o, h, l, c)), ("sunrise", lambda: rule_sunrise(bm, o, h, l, c)),
                         ("greenie", lambda: rule_greenie(bm, o, h, l, c, prev_green(iso)))):
            sp = fn()
            if sp:
                T[name].append((iso, sp))
        g = None
        if all(m in bm for m in (M(7, 45), M(7, 50), M(7, 55))):
            key = int(t[bm[M(7, 55)]] // 900)
            if key in gmap:
                cc, e72, e89 = gmap[key]; g = bool(cc < e72 and cc < e89)
        sp = rule_sunrise(bm, o, h, l, c, golden_ok=bool(g)) if g is not None else None
        if sp:
            T["golden"].append((iso, sp))
    tk_total = tk_ok = 0
    for d in sorted(tkd):
        iso = d.isoformat()
        if not (lo_all <= iso <= hi_all) or d.weekday() > 4:
            continue
        tk_total += 1; bm = tkd[d]
        if len(sess_list(bm, M(9, 0), M(15, 10))) >= 68:
            tk_ok += 1
        sp = rule_tokyo(bm, o, h, l, c)
        if sp:
            T["tokyo"].append((iso, sp))
    tokyo_testable = tk_total > 0 and tk_ok / tk_total >= 0.90
    blocks = {}
    for k, name in enumerate(("pink", "sunrise", "golden", "tokyo", "greenie")):
        blocks[name] = evaluate(name, T[name], o, h, l, s, 20261206 + k)
    if not tokyo_testable:
        blocks["tokyo"]["PASS"] = False; blocks["tokyo"]["NOT_TESTABLE"] = "fewer than 90% of Tokyo weekdays have the 09:00-15:10 Tokyo-time bars"
    controls = {sd: og_control(table, o, h, l, s, sd) for sd in ("both", "long")}
    out = {"spec": "docs/RANCH_OOS_REGISTRATION.md", "N": 941566, "data_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "oos_window": OOS, "replication_window": REP,
           "days_eligible_ny": len(table), "tokyo_weekdays": tk_total, "tokyo_weekdays_with_bars": tk_ok, "rules": blocks, "og_control": controls,
           "any_pass": bool(any(b["PASS"] for b in blocks.values())),
           "implementation_check": "vendor result not reproduced by this implementation" if all((b["replication"].get("mean_r", 0) or 0) <= 0 for b in blocks.values()) else "at least one rule is positive in the replication window"}
    json.dump(out, open(res, "w"), indent=1)
    L = ["# Trading Ranch five-rule out-of-sample test: result (run once)", "", "Spec: docs/RANCH_OOS_REGISTRATION.md (N 941,566). OOS %s to %s decides; replication %s to %s is descriptive. Data sha256 %s..." % (OOS[0], OOS[1], REP[0], REP[1], out["data_sha256"][:16]), "",
         "**%s**" % ("At least one rule PASSED its frozen rule (recorded as 'passed, not established')" if out["any_pass"] else "All five rules CLOSED: none met the frozen rule"), "",
         "| rule | OOS trades | mean R | NW t | win/BE/loss % | PF | spread x2 | null mean | null 97.5th | thirds | PASS |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for nm, b in blocks.items():
        p = b["oos"]
        L.append("| %s | %d | %+.3f | %.2f | %.0f/%.0f/%.0f | %s | %s | %+.3f | %+.3f | %s | %s |" % (nm, p.get("n", 0), p.get("mean_r", 0), b["nw_t"], 100 * p.get("win_pct", 0), 100 * p.get("be_pct", 0), 100 * p.get("loss_pct", 0),
                 ("%.2f" % p["profit_factor"]) if p.get("profit_factor") else "n/a", ("%+.3f" % b["spread_x2_mean_r"]) if b["spread_x2_mean_r"] is not None else "n/a", b["null_mean_r"], b["null_p975"],
                 "/".join("%+.2f" % v["mean_r"] for v in b["thirds"].values()), "NOT TESTABLE" if b.get("NOT_TESTABLE") else b["PASS"]))
    L += ["", "## Replication window (descriptive) next to the vendor's approximate average trade in R", "", "| rule | trades | mean R (ours) | vendor approx R |", "|---|---|---|---|"]
    for nm, b in blocks.items():
        r = b["replication"]; L.append("| %s | %d | %+.3f | %s |" % (nm, r.get("n", 0), r.get("mean_r", 0) or 0, b["vendor_avg_trade_r_approx"]))
    L += ["", "Implementation check: " + out["implementation_check"], "", "## Year by year, mean R (n)", ""]
    years = sorted({y for b in blocks.values() for y in b["yearly_mean_r"]})
    L += ["| rule | " + " | ".join(years) + " |", "|---|" + "---|" * len(years)]
    for nm, b in blocks.items():
        L.append("| %s | " % nm + " | ".join(("%+.3f (%d)" % (b["yearly_mean_r"][y]["mean_r"], b["yearly_mean_r"][y]["n"])) if y in b["yearly_mean_r"] else "-" for y in years) + " |")
    L += ["", "## Decision rules by rule", ""] + ["- %s: %s" % (nm, ", ".join("%s=%s" % kv for kv in b["rules"].items())) for nm, b in blocks.items()]
    L += ["", "## OG 15m ORB control (descriptive, no pass rule)", ""]
    for sd, cobj in controls.items():
        for w in ("oos", "replication"):
            x = cobj[w]; L.append("- %s, %s: %d trades, mean R %+.3f, win/BE/loss %.0f/%.0f/%.0f %%, exits %s" % (sd, w, x.get("n", 0), x.get("mean_r", 0) or 0, 100 * x.get("win_pct", 0), 100 * x.get("be_pct", 0), 100 * x.get("loss_pct", 0), x.get("exit_kinds")))
    L += ["", "Vendor's published OG split: win 32.4 / break-even 36.7 / loss 30.9 %; the video's claim: 55 / 22 / 22 %."]
    if tokyo_testable is False:
        L += ["", "Tokyo: NOT TESTABLE (data coverage %d of %d Tokyo weekdays)." % (tk_ok, tk_total)]
    open(os.path.join(od, "RESULT.md"), "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()

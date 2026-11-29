"""Idea 23 base runner implementing docs/IDEA23_BASE_REGISTRATION.md. Deterministic, run ONCE (refuses if RESULT.json exists).
Usage: python fam23/run.py <NAS100 5-minute csv.gz t,o,h,l,c,spread> [out_dir]"""
import gzip, hashlib, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
START, END = "2021-05-20", "2026-11-17"; NY = "America/New_York"

def load(path):
    a = np.loadtxt(gzip.open(path, "rt"), delimiter=",", skiprows=1)
    return a[:, 0].astype("int64"), a[:, 1], a[:, 2], a[:, 3], a[:, 4], a[:, 5]

def tstat(x):
    x = np.asarray(x, float); return float(x.mean() / (x.std(ddof=1) / len(x) ** .5)) if len(x) > 2 else float("nan")

def run(t, o, h, l, c, s, cal):
    ts = pd.to_datetime(t, unit="s", utc=True).tz_convert(NY)
    ix = {(d, m): i for i, (d, m) in enumerate(zip(ts.date, ts.hour * 60 + ts.minute))}
    hol, early = set(cal["full_holidays"]), set(cal["early_close_1300"])
    M = lambda hh, mm: hh * 60 + mm
    days = [d.date() for d in pd.date_range(START, END, freq="D") if d.weekday() < 5 and d.date().isoformat() not in hol]
    hs = lambda i: s[i] / 2
    skips = {"nosignal": 0, "skipped_day": 0, "bad_R": 0}
    dates, newR, orbR, info = [], [], [], []
    for D in days:
        iso = D.isoformat()
        if iso in early or sum(1 for m in range(M(9, 30), M(16, 0), 5) if (D, m) in ix) < 78: skips["skipped_day"] += 1; continue
        rb = [ix.get((D, M(9, 30) + 5 * k)) for k in range(3)]
        if None in rb: skips["skipped_day"] += 1; continue
        hi, lo = max(h[i] for i in rb), min(l[i] for i in rb)
        sig = None
        for m in range(M(9, 45), M(11, 25) + 1, 5):
            i = ix.get((D, m))
            if i is None: continue
            if c[i] > hi: sig = (1, m); break
            if c[i] < lo: sig = (-1, m); break
        if sig is None: skips["nosignal"] += 1; continue
        side, m = sig; ie = ix.get((D, m + 5))
        if ie is None: skips["skipped_day"] += 1; continue
        entry = o[ie] + side * hs(ie); stop = lo if side > 0 else hi
        R = (entry - stop) * side
        if R <= 0: skips["bad_R"] += 1; continue
        lvl1, tgt = entry + side * R, entry + side * 2 * R
        part = None; rest = None; be = False; kind = None
        # closed-ORB comparison exit
        orb = None
        for mm in range(m + 5, M(15, 55) + 1, 5):
            i = ix.get((D, mm))
            if i is None: continue
            if side > 0:
                if o[i] <= stop: px = o[i]; orb = 1
                elif l[i] <= stop: px = stop; orb = 1
                elif h[i] >= tgt: px = tgt; orb = 1
            else:
                if o[i] >= stop: px = o[i]; orb = 1
                elif h[i] >= stop: px = stop; orb = 1
                elif l[i] <= tgt: px = tgt; orb = 1
            if orb: px = px - side * hs(i); break
        if orb is None:
            i = ix.get((D, M(15, 55)))
            if i is None: skips["skipped_day"] += 1; continue
            px = c[i] - side * hs(i)
        orbR_day = (px - entry) * side / R
        # new exit
        for mm in range(m + 5, M(15, 55) + 1, 5):
            i = ix.get((D, mm))
            if i is None: continue
            cur = entry if be else stop
            if (side > 0 and o[i] <= cur) or (side < 0 and o[i] >= cur): px = o[i]; hit = "gap"
            elif (side > 0 and l[i] <= cur) or (side < 0 and h[i] >= cur): px = cur; hit = "stop"
            else: hit = None
            if hit:
                px -= side * hs(i)
                if part is None: part = (px - entry) * side / R  # whole position stopped: partial leg also at stop
                rest = (px - entry) * side / R; kind = "be" if be else "stop"; break
            if not be and ((side > 0 and h[i] >= lvl1) or (side < 0 and l[i] <= lvl1)):
                part = (lvl1 - side * hs(i) - entry) * side / R; be_next = True
                if (side > 0 and h[i] >= tgt) or (side < 0 and l[i] <= tgt):
                    rest = (tgt - side * hs(i) - entry) * side / R; kind = "tgt"; break
                be = True; continue
            if be and ((side > 0 and h[i] >= tgt) or (side < 0 and l[i] <= tgt)):
                rest = (tgt - side * hs(i) - entry) * side / R; kind = "tgt"; break
        if rest is None:
            i = ix.get((D, M(15, 55)))
            if i is None: skips["skipped_day"] += 1; continue
            rest = (c[i] - side * hs(i) - entry) * side / R; kind = "eod"
            if part is None: part = rest
        r_new = 0.3 * part + 0.7 * rest
        dates.append(iso); newR.append(r_new); orbR.append(orbR_day); info.append((kind, part is not None and part > 0.9))
    return dates, np.array(newR), np.array(orbR), info, skips

def summ(v, floor=0.03):
    idx = np.array_split(np.arange(len(v)), 3); th = [float(v[i].mean()) for i in idx]; tt = tstat(v)
    a, b, cc = tt >= 2.8, v.mean() >= floor, sum(x > 0 for x in th) >= 2
    return {"n": len(v), "net_mean_R": float(v.mean()), "sd_R": float(v.std(ddof=1)), "t": tt, "thirds": th, "rule_a": bool(a), "rule_b": bool(b), "rule_c": bool(cc), "PASS": bool(a and b and cc), "opposite_t_le_-2.8": bool(tt <= -2.8)}

def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else HERE; res = os.path.join(od, "RESULT.json")
    if os.path.exists(res): sys.exit("RESULT.json exists: run ONCE. Refusing.")
    cal = json.load(open(os.path.join(HERE, "..", "famA", "calendar.json")))
    t, o, h, l, c, s = load(path)
    dates, new, orb, info, skips = run(t, o, h, l, c, s, cal)
    kinds = {k: sum(1 for x, _ in info if x == k) for k in ("stop", "be", "tgt", "eod", "gap")}
    out = {"spec": "docs/IDEA23_BASE_REGISTRATION.md", "data_sha256": hashlib.sha256(open(path, "rb").read()).hexdigest(), "skips": skips,
           "new_exit": summ(new), "orb_exit_comparison": summ(orb, 0.05), "exit_kinds": kinds, "share_reached_1R_partial": float(np.mean([p for _, p in info]))}
    json.dump(out, open(res, "w"), indent=1); print(json.dumps(out, indent=1))

if __name__ == "__main__": main()

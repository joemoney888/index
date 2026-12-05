"""DESCRIPTIVE breakdown of the closed ORR test (docs/BLUE_COUCH_ORR_REGISTRATION.md): how the same trades ended and what each ending paid. Changes no verdict and adds no N.
Re-uses run.py's rules unchanged; the loop below is a copy of simulate_from that also records the reason for the exit, and the script checks it reproduces RESULT.json (trade count and mean R).
Usage: python famORR/describe.py <NAS100 5-minute csv.gz> [out_dir]"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run as orr

M = orr.M


def sim_reason(o, h, l, spread, bars, e, sl, tp, be_trig):
    i0 = bars[e][1]; entry_mid = o[i0]; entry_fill = entry_mid + spread[i0] / 2; risk = entry_fill - sl
    be_on = False; reason = "end"; px = None; ex = len(bars) - 1; gap = 0.0
    for p in range(e, len(bars)):
        mn, i = bars[p]
        if mn >= M(15, 55):
            px = o[i]; ex = p; reason = "time"; break
        if l[i] <= sl:
            px = min(sl, o[i]) if p > e else sl; ex = p; reason = "breakeven stop" if be_on else "stop"; gap = (px - sl) / risk; break
        if h[i] >= tp:
            px = tp; ex = p; reason = "target"; break
        if (not be_on) and h[i] >= be_trig:
            be_on = True; sl = max(sl, entry_mid)
    if px is None:
        px = o[bars[-1][1]]
    exit_i = bars[ex][1]
    return (px - spread[exit_i] / 2 - entry_fill) / risk, reason, risk / entry_fill, (spread[i0] / 2 + spread[exit_i] / 2) / risk, gap


def main():
    path = sys.argv[1]; od = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
    cal = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "famA", "calendar.json")))
    t, o, h, l, c, s = orr.load(path); rows = []
    for d, bars in orr.day_table(t, cal):
        tr = orr.day_trade(bars, o, h, l, c, s)
        if tr:
            r, why, risk_pct, cost_r, gap_r = sim_reason(o, h, l, s, bars, tr["e"], tr["sl"], tr["tp"], tr["be"])
            assert abs(r - tr["r"]) < 1e-9, "descriptive loop disagrees with the runner"
            rows.append((why, r, risk_pct, cost_r, gap_r))
    n = len(rows); allr = np.array([x[1] for x in rows])
    ref = os.path.join(os.path.dirname(os.path.abspath(__file__)), "RESULT.json")
    note = ""
    if os.path.exists(ref):
        j = json.load(open(ref)); note = "Reproduces RESULT.json: n %d vs %d, mean R %+.4f vs %+.4f." % (n, j["primary"]["n"], allr.mean(), j["primary"]["mean_r"])
        assert n == j["primary"]["n"] and abs(allr.mean() - j["primary"]["mean_r"]) < 1e-9, "does not reproduce RESULT.json"
    L = ["# ORR closed test: how the trades ended (descriptive; no verdict, no N)", "", note, "",
         "| ending | trades | share | average R | total R |", "|---|---|---|---|---|"]
    for why in ("target", "stop", "breakeven stop", "time", "end"):
        v = np.array([x[1] for x in rows if x[0] == why])
        if len(v):
            L.append("| %s | %d | %.0f%% | %+.3f | %+.1f |" % (why, len(v), 100 * len(v) / n, v.mean(), v.sum()))
    L += ["| **all** | %d | 100%% | %+.3f | %+.1f |" % (n, allr.mean(), allr.sum()), ""]
    w = allr[allr > 0]; lo = allr[allr < 0]
    L += ["Average winning trade %+.3f R (%d trades), average losing trade %+.3f R (%d trades), payoff ratio %.2f." % (w.mean(), len(w), lo.mean(), len(lo), w.mean() / abs(lo.mean())),
          "Average real risk per trade %.3f%% of price (the stop sits 0.219%% below the range low, entry is higher). Average round-trip spread cost %.3f R."
          % (100 * np.mean([x[2] for x in rows]), np.mean([x[3] for x in rows])),
          "For reference, a full target is +2R only if the entry is at the range low; the average target hit here paid the 'target' row above."]
    be = [x for x in rows if x[0] == "breakeven stop"]
    if be:
        gaps = np.array([x[4] for x in be]); cost = np.array([x[3] for x in be]); bar = np.array([x[1] for x in be])
        L += ["", "## Break-even stops: where the loss comes from", "",
              "| trades | average R | spread part (R) | gap-through part (R) | share that gapped through the stop | gap part when it gapped (R) | share with R > -0.02 |", "|---|---|---|---|---|---|---|",
              "| %d | %+.3f | %+.3f | %+.3f | %.0f%% | %+.3f | %.0f%% |" % (len(be), bar.mean(), -cost.mean(), gaps.mean(), 100 * np.mean(gaps < -1e-9), gaps[gaps < -1e-9].mean() if (gaps < -1e-9).any() else 0.0, 100 * np.mean(bar > -0.02)),
              "", "If the stop had filled exactly at the entry price (no gap), each of these trades would have lost only its spread part. Total R if gaps were removed: %+.1f vs %+.1f actual." % (float((bar - gaps).sum()), float(bar.sum()))]
    os.makedirs(od, exist_ok=True)
    open(os.path.join(od, "DESCRIBE.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    main()

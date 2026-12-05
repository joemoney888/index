"""Downloads the pinned 1-minute OANDA NAS100 history (mid OHLC + closing spread) into data/bars1/NAS100.csv.gz (not committed). Env: OANDA_API_TOKEN_INDEX, OANDA_ACCOUNT_ID_INDEX."""
import csv, gzip, os, sys, time
from datetime import datetime, timedelta, timezone
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from agent import oanda

START = datetime(2023, 11, 19, 16, 0, tzinfo=timezone.utc)
END = datetime(2026, 11, 18, 16, 0, tzinfo=timezone.utc)


def main():
    client = oanda.OandaPractice(os.environ["OANDA_API_TOKEN_INDEX"], os.environ["OANDA_ACCOUNT_ID_INDEX"])
    out, seen, cur = [], set(), START
    while cur < END:
        nxt = min(cur + timedelta(days=7), END)
        for attempt in range(6):
            try:
                chunk = client.get_candles_range("NAS100_USD", cur, nxt, "M1", price="MBA"); break
            except Exception:
                if attempt == 5:
                    raise
                time.sleep(10 * (attempt + 1))
        for c in chunk:
            if c.start not in seen and c.complete:
                seen.add(c.start); out.append(c)
        cur = nxt
    out.sort(key=lambda c: c.start)
    os.makedirs("data/bars1", exist_ok=True)
    with gzip.open("data/bars1/NAS100.csv.gz", "wt", newline="") as f:
        w = csv.writer(f); w.writerow(["t", "o", "h", "l", "c", "spread"])
        for c in out:
            w.writerow([int(c.start.timestamp()), c.open, c.high, c.low, c.close, round(c.spread, 6)])
    print("NAS100 1-minute", len(out), "bars", out[0].start if out else None, out[-1].start if out else None)


if __name__ == "__main__":
    main()

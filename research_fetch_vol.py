"""Same fixed window as research_fetch.py (5-minute OANDA mid candles, 2021-05-19 16:00 to 2026-11-18 16:00 UTC) but ALSO writes OANDA's tick-count volume to data/bars5v/NAME.csv.gz
(t,o,h,l,c,spread,volume). Not committed. The volume is a broker TICK COUNT, not exchange volume. Env: MARKET, OANDA_API_TOKEN_INDEX, OANDA_ACCOUNT_ID_INDEX."""
import csv, gzip, os
from agent import oanda
from forward_shadow import fetch_chunked
from research_fetch import START, END, INSTR


def main():
    name = os.environ["MARKET"].upper()
    client = oanda.OandaPractice(os.environ["OANDA_API_TOKEN_INDEX"], os.environ["OANDA_ACCOUNT_ID_INDEX"])
    cs = [c for c in fetch_chunked(client, INSTR.get(name, name + "_USD"), START, END) if c.complete]
    os.makedirs("data/bars5v", exist_ok=True)
    with gzip.open(f"data/bars5v/{name}.csv.gz", "wt", newline="") as f:
        w = csv.writer(f); w.writerow(["t", "o", "h", "l", "c", "spread", "volume"])
        for c in cs:
            w.writerow([int(c.start.timestamp()), c.open, c.high, c.low, c.close, round(c.spread, 6), c.volume])
    print(name, len(cs), "bars", cs[0].start if cs else None, cs[-1].start if cs else None)


if __name__ == "__main__":
    main()

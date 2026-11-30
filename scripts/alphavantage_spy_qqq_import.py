#!/usr/bin/env python3
"""Read-only Alpha Vantage SPY/QQQ daily data importer and validator."""
from __future__ import annotations
import argparse, csv, json, os, sys, time
from datetime import datetime, timezone, date, timedelta
from pathlib import Path
from typing import Any
import requests

API_URL = "https://www.alphavantage.co/query"
SYMBOLS = ("SPY", "QQQ")
SERIES_KEY = "Time Series (Daily)"
FIELDS = ("1. open", "2. high", "3. low", "4. close", "5. volume")

def parse_payload(symbol: str, payload: dict[str, Any]):
    for notice in ("Information", "Note", "Error Message"):
        if notice in payload:
            raise ValueError(f"{symbol}: Alpha Vantage returned {notice}: {str(payload[notice])[:350]}")
    series = payload.get(SERIES_KEY)
    if not isinstance(series, dict) or not series:
        raise ValueError(f"{symbol}: response did not contain a non-empty daily time series")
    rows, errors = [], []
    for day, values in series.items():
        try:
            date.fromisoformat(day)
            if not isinstance(values, dict):
                raise ValueError("daily row is not an object")
            if any(field not in values for field in FIELDS):
                raise ValueError("one or more OHLCV fields are missing")
            row = {"date": day, "symbol": symbol,
                   "open": float(values["1. open"]), "high": float(values["2. high"]),
                   "low": float(values["3. low"]), "close": float(values["4. close"]),
                   "volume": int(values["5. volume"])}
            if any(row[k] <= 0 for k in ("open", "high", "low", "close")):
                raise ValueError("non-positive OHLC price")
            if row["high"] < max(row["open"], row["close"], row["low"]):
                raise ValueError("high is below another OHLC value")
            if row["low"] > min(row["open"], row["close"], row["high"]):
                raise ValueError("low is above another OHLC value")
            if row["volume"] < 0:
                raise ValueError("negative volume")
            rows.append(row)
        except (TypeError, ValueError, KeyError) as exc:
            errors.append(f"{day}: {exc}")
    rows.sort(key=lambda r: r["date"])
    return rows, errors

def weekday_gaps(rows):
    present = {date.fromisoformat(r["date"]) for r in rows}
    if not present:
        return []
    day, end, gaps = min(present), max(present), []
    while day <= end:
        if day.weekday() < 5 and day not in present:
            gaps.append(day.isoformat())
        day += timedelta(days=1)
    return gaps

def self_test():
    fixture = {SERIES_KEY: {
        "2026-01-05": {"1. open":"10","2. high":"12","3. low":"9","4. close":"11","5. volume":"100"},
        "2026-01-02": {"1. open":"9","2. high":"10","3. low":"8","4. close":"9.5","5. volume":"90"}}}
    rows, errors = parse_payload("SPY", fixture)
    assert not errors and len(rows) == 2 and rows[0]["date"] == "2026-01-02"
    assert weekday_gaps(rows) == ["2026-01-05"]
    try:
        parse_payload("QQQ", {"Information": "test notice"})
    except ValueError as exc:
        assert "test notice" in str(exc)
    else:
        raise AssertionError("provider notice was not rejected")
    print("Self-test passed: parsing, sorting, validation and provider-notice handling.")

def fetch_symbol(session, symbol, key):
    response = session.get(API_URL, params={"function":"TIME_SERIES_DAILY","symbol":symbol,
        "outputsize":"compact","apikey":key}, timeout=30)
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict):
        raise ValueError(f"{symbol}: unexpected response type")
    return payload

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", default="alpha-vantage-output")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    key = os.environ.get("ALPHA_VANTAGE_API_KEY", "").strip()
    if not key:
        print("ERROR: ALPHA_VANTAGE_API_KEY environment secret is missing.", file=sys.stderr)
        return 2
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).isoformat()
    results, session = {}, requests.Session()
    all_ok = True
    for index, symbol in enumerate(SYMBOLS):
        if index:
            time.sleep(1.5)
        try:
            rows, row_errors = parse_payload(symbol, fetch_symbol(session, symbol, key))
            if not rows:
                raise ValueError(f"{symbol}: no valid rows")
            if row_errors:
                raise ValueError(f"{symbol}: invalid row(s): " + "; ".join(row_errors[:5]))
            dates = [r["date"] for r in rows]
            duplicates = len(dates) - len(set(dates))
            if duplicates:
                raise ValueError(f"{symbol}: duplicate dates detected")
            csv_path = out / f"{symbol.lower()}_daily.csv"
            with csv_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=["date","symbol","open","high","low","close","volume"])
                writer.writeheader()
                writer.writerows(rows)
            results[symbol] = {"status":"PASS","rows":len(rows),"date_from":dates[0],
                "date_to":dates[-1],"duplicate_dates":duplicates,
                "weekday_dates_not_returned":weekday_gaps(rows),"ohlcv_validation":"PASS",
                "csv_file":csv_path.name}
        except Exception as exc:
            all_ok = False
            results[symbol] = {"status":"FAIL","reason":str(exc)[:500]}
    manifest = {"source":"Alpha Vantage","endpoint":"TIME_SERIES_DAILY",
        "request_mode":"compact (latest 100 observations; not full history)",
        "retrieved_at_utc":retrieved,"frequency":"daily","symbols":results,
        "units":{"OHLC":"USD per share","volume":"shares"},
        "adjustment_note":"Prices are used as returned; this importer does not adjust for splits or dividends.",
        "limitations":["Compact response is limited to the latest 100 observations.",
        "Weekdays absent may be exchange holidays; the report does not classify holidays.",
        "SPY and QQQ are ETF proxies, not identical to OANDA US500/NAS100 CFD prices.",
        "No strategy inputs are modified and no orders are possible from this workflow.",
        "Direct overlap/correlation against BFG OANDA files is not calculated in this import-only step."]}
    (out/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    lines = ["# Alpha Vantage SPY/QQQ import report","",f"- Retrieved UTC: {retrieved}",
        "- Source: Alpha Vantage TIME_SERIES_DAILY","- Request mode: compact (latest 100 observations only)",
        "- Frequency: daily","- OHLC units: USD per share; volume: shares",
        "- Research-only export; it does not feed or change the trading runner.","",
        "| Symbol | Status | Rows | Date range | Duplicate dates | Weekdays not returned* |",
        "|---|---:|---:|---|---:|---:|"]
    for symbol in SYMBOLS:
        item = results[symbol]
        if item["status"] == "PASS":
            lines.append(f"| {symbol} | PASS | {item['rows']} | {item['date_from']} to {item['date_to']} | {item['duplicate_dates']} | {len(item['weekday_dates_not_returned'])} |")
        else:
            lines += [f"| {symbol} | FAIL | — | — | — | — |", "", f"Failure detail for {symbol}: {item['reason']}"]
    lines += ["","*Weekdays absent are flags for review; exchange holidays are not filtered out.","",
        "## Interpretation limits","",
        "- Compact data is not multi-year history and cannot support long-run validation.",
        "- SPY and QQQ are ETF proxies, not exact substitutes for OANDA CFD prices.",
        "- Prices are not adjusted for dividends or stock splits.",
        "- A date-aligned comparison with BFG OANDA US500/NAS100 data is still required before assessing overlap or incremental value.",
        "- No raw API response, API key, trading rule, order, or contest file is included.",""]
    (out/"report.md").write_text("\n".join(lines),encoding="utf-8")
    print("\n".join(lines))
    return 0 if all_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())

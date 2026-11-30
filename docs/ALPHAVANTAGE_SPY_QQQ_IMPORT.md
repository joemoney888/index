# Alpha Vantage SPY/QQQ research import

This is a manual, read-only research workflow for the BFG repository.

## Run it

1. Open the Actions tab in this repository.
2. Select **Alpha Vantage SPY QQQ research import**.
3. Select **Run workflow** and confirm.
4. Open the completed run and download the artifact named **alphavantage-spy-qqq-research**.

The existing GitHub Actions secret ALPHA_VANTAGE_API_KEY is used. Do not paste the key into code, workflow inputs, issues, or chat.

## Output

- spy_daily.csv and qqq_daily.csv: daily OHLCV rows.
- manifest.json: source, endpoint, retrieval time (UTC), frequency, units, row counts, date coverage and validation outcomes.
- report.md: readable quality report, including weekday gaps for review.

The endpoint is requested in compact mode, so each symbol contains at most the latest 100 observations. Missing weekdays are flagged, not automatically treated as missing trading sessions, because exchange holidays are not filtered. Prices are USD per share; volume is shares. Prices are not dividend/split adjusted.

## Safety boundary

The workflow is manually triggered, has read-only repository permissions, and uploads outputs as a temporary Actions artifact. It does not commit market data, modify BFG strategy logic, feed the trading runner, access broker credentials, place orders, or touch the separate contest repository.

## Next research step

Before claiming the ETF data adds information to BFG, align SPY with the existing OANDA US500 daily series and QQQ with OANDA NAS100 daily series on common dates. Compare daily returns and coverage, document price/session differences, and keep the result separate from strategy evaluation. The 100-row compact sample is not sufficient for multi-year backtesting.

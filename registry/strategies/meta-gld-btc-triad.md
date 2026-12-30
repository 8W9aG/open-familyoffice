# META, GLD, and BTC-USD uncorrelated growth-and-hard-asset triad

## In brief

- **Claim:** Combining `META` with near-uncorrelated physical gold (`GLD`) and Bitcoin (`BTC-USD`) under trend-filtered inverse-volatility sizing raises risk-adjusted return and cuts equity beta.
- **Rule:** Monthly, hold each of `META`, `GLD`, and `BTC-USD` with positive 200-day return, weighted by inverse 63-day volatility at a 16% volatility target, holding three-month bills for excluded sleeves.
- **Result:** Sharpe +0.94 and +16.1% a year, against 1/N's +24.7% a year (Sharpe +0.82), from 2005 to 2026, with a drawdown of 26%; candidate.

## Thesis

`docs/tickers/META.md` documents that `META` carries near-zero daily correlation with `GLD` (0.043) and low correlation with `BTC-USD` (0.160). Combining three distinct return engines — digital-advertising cash flows, physical bullion, and digital scarcity — through inverse-volatility risk parity and a 200-day trend filter should deliver high Sharpe at low equity market beta (`data_through: 2026-12-29`).

## Test and result

Backtested over 6,644 daily periods from 2005-10-04 to 2026-12-29 (`backtests/meta-gld-btc-triad.json`), with `GLD` active from 2005, `META` joining in 2012, and `BTC-USD` joining in 2015. Net return reached +16.11% a year at 15.88% volatility (Sharpe +0.937, Sortino +1.379), with a -26.22% maximum drawdown against 1/N's -57.49% and a market beta of +0.19 (up +0.16, down +0.21). Both the Deflated Sharpe Ratio (1.0000) and StepM passed, earning a **candidate** verdict. After the 2015-12-31 source sample end (when all three assets are live), Sharpe reached +1.03 against 1/N's +0.87.

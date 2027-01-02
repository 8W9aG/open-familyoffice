# BOTZ, GLD, and GOVT sovereign all-weather sleeve

## In brief

- **Claim:** Combining `BOTZ` with physical gold (`GLD`) and full-curve US Treasuries (`GOVT`) under a 126-day trend gate and inverse-volatility weights builds a low-drawdown, low-beta all-weather sleeve.
- **Rule:** Each month, hold each of `BOTZ`, `GLD`, and `GOVT` with positive trailing 126-day return, weighted inversely by 63-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe +0.50 and +5.0% a year, against buy and hold's +9.6% a year, from 2005 to 2026, with a drawdown of 13.9%; candidate.

## The claim

Pairing cyclical automation equities (`BOTZ`) with physical gold (`GLD`) and full-curve US Treasuries (`GOVT`) under risk-parity weights (Asness, Frazzini & Pedersen, 2012) should cut drawdowns in half while keeping equity beta near zero.

## The mechanism

Inverse-volatility sizing scales each positive-trend sleeve by trailing 63-day volatility toward an `8%` target, holding three-month Treasury bills whenever an asset's 126-day trend turns negative.

## The sources

- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- Graetz, G., & Michaels, G. (2018). Robots at Work. *The Review of Economics and Statistics*, 100(5), 753–768 (`docs/literature/robots-at-work.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`, `GOVT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `BOTZ`, `GLD`, and `GOVT`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, drawdown cut by more than half against 1/N, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or `Mkt-RF` exceeds `0.10`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-govt-all-weather` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/botz-gld-govt-all-weather.json`.

## The result

**Candidate.** Net of costs, the all-weather sleeve returned `+5.04%` a year at `6.73%` volatility for a Sharpe of `+0.50` (versus buy-and-hold's `+0.57`) and cut maximum drawdown more than in half from `-29.41%` to `-13.94%`. It cleared DSR (`0.989`) with minimal equity beta (`Mkt-RF = +0.053`, `R² = 0.066`, FF5+Mom alpha `+2.76%/yr`) and post-2010 out-of-sample Sharpe `+0.42` versus `+0.48`.

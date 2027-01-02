# HIMS and DBA credit-spread calm filter

## In brief

- **Claim:** Conditioning a `HIMS` and `DBA` inverse-volatility barbell on calm corporate credit spreads (`BAA10Y <= 252-day mean`) avoids credit-stress crashes while keeping equity beta near zero.
- **Rule:** Each month, hold `HIMS` and `DBA` sleeves with positive 126-day return when `BAA10Y` is at or below its 252-day mean, weighted inversely by 63-day volatility to a 12% target.
- **Result:** Sharpe +0.05 and +1.6% a year, against buy and hold's +2.2% a year, from 2007 to 2026, with a drawdown of 28.4%; rejected.

## The claim

High-volatility post-SPAC equities lose access to risk appetite when corporate credit spreads widen. Gating an orthogonal `HIMS` + `DBA` sleeve on calm `BAA10Y` should cut drawdowns and preserve Sharpe.

## The mechanism

Combining a 126-day price trend with a 252-day `BAA10Y` credit-spread cap exits into Treasury bills during credit widening while keeping zero exposure to gold or long-term bonds (Gahng, Ritter, & Zhang, 2023).

## The sources

- Gahng, M., Ritter, J. R., & Zhang, D. (2023). SPACs. *The Review of Financial Studies*, 36(9), 3463–3501 (`docs/literature/spac-returns-and-dilution.md`).
- `docs/tickers/HIMS.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `HIMS`, `DBA`; dataset: `fred.BAA10Y`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and series(fred.BAA10Y) <= mean(series(fred.BAA10Y), 252)`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `HIMS` and `DBA`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.15`, drawdown under `20%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.40` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 hims-dba-credit-calm`. Record: `backtests/hims-dba-credit-calm.json`.

## The result

**Rejected.** Net of costs, adding the `BAA10Y` credit-spread gate cut time in market to `33.3%` and lowered `Mkt-RF` to `+0.029` (`R² = 0.025`, drawdown `-28.41%`), but trimmed returns to `+1.63%/yr` at `7.46%` volatility (Sharpe `+0.05`, DSR `0.585`, FF5+Mom alpha `+0.64%/yr`, post-2021 OOS Sharpe `+0.54` vs `+0.63`).

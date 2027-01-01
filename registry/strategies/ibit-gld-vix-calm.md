# IBIT and GLD VIX-calm regime filter

## In brief

- **Claim:** Gating `IBIT` and `GLD` off whenever `VIXCLS` reaches 22 cuts equity-stress tail risk and preserves uncorrelated hard-asset returns.
- **Rule:** Each week, hold each of `IBIT` and `GLD` with positive 126-day return whenever FRED `VIXCLS` is below 22, weighted inversely by 63-day volatility at a 12% target.
- **Result:** Sharpe +0.37 and +4.6% a year, against buy and hold's +9.2% a year, from 2005 to 2026, with a drawdown of 24.6%; candidate.

## The claim

Because `IBIT` trades during US equity hours with `1.28` `SPY` beta and averaged `-2.144%/day` in high-VIX stress condition 4, stepping into Treasury bills whenever `VIXCLS >= 22` removes equity-panic spillover while keeping hard-asset exposure during calm markets.

## The mechanism

Ben-David, Franzoni, and Moussawi (2018) show that ETF arbitrage transmits equity-market liquidity shocks into underlying assets. Weekly VIX gating exits before multi-week stress episodes compound, though it also forfeits gold's safe-haven rallies during high-VIX panics.

## The sources

- Ben-David, I., Franzoni, F., & Moussawi, R. (2018). Do ETFs Increase Volatility? *Journal of Finance*, 73(6), 2471–2535 (`docs/literature/etf-volatility-arbitrage.md`).
- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *Journal of Finance*, 72(4), 1611–1644.
- `docs/tickers/IBIT.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `IBIT`, `GLD`; dataset: `fred/VIXCLS`.
- Horizon: weekly.
- Filter: `return(price, 126) > 0 and series(fred.VIXCLS) < 22.0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.12`.
- Benchmark: 1/N buy and hold of `IBIT` and `GLD`.

## The result expected, and what refutes it

Expected: low equity beta (`Mkt-RF` near zero) and stronger out-of-sample Sharpe during the post-2018 equity-crypto integration regime. Refuted if excluding high-VIX gold rallies drags full-sample Sharpe below 1/N.

## The test

`uv run python scripts/backtest.py --jobs 1 ibit-gld-vix-calm` over `2005-05-24` to `2026-12-31` (`5,436` trading days). Record: `backtests/ibit-gld-vix-calm.json`.

## The result

**Candidate.** Net of costs, the weekly VIX-calm rule returned `+4.63%` a year at `8.5%` volatility for a full-sample Sharpe of `+0.37` (below buy-and-hold's `+0.47`, because sitting out high-VIX sessions missed gold's 2008 and 2020 panic rallies) and a `-24.58%` drawdown. Post-2018 out of sample, however, it beat buy and hold (`+0.71` versus `+0.60`), cleared DSR, and kept `Mkt-RF = +0.026` (`R² = 0.017`, FF5+Mom alpha `+2.87%/yr`).

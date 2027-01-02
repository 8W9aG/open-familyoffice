# BOTZ, GLD, and VGIT rate-hedged barbell

## In brief

- **Claim:** Pairing `BOTZ` with `GLD` and intermediate US Treasuries (`VGIT`) under a 126-day trend gate and inverse-volatility weights delivers shallow drawdowns and near-zero equity beta.
- **Rule:** Each month, hold each of `BOTZ`, `GLD`, and `VGIT` with positive trailing 126-day return, weighted inversely by 63-day volatility and scaled to an 8% volatility target.
- **Result:** Sharpe +0.52 and +5.1% a year, against buy and hold's +9.0% a year, from 2005 to 2026, with a drawdown of 13.1%; candidate.

## The claim

Intermediate US Treasuries (`VGIT`) cushion industrial-capex downturns (Koch, Manuylov & Smolka, 2021) while physical gold (`GLD`) hedges inflationary rate shocks. Risk-parity sizing across all three sleeves should produce the tightest drawdown in the `BOTZ` cohort.

## The mechanism

Each month, assets with positive 126-day return enter weighted inversely by 63-day volatility to an `8%` annualized target, holding three-month Treasury bills for excluded sleeves (Asness, Frazzini & Pedersen, 2012).

## The sources

- Koch, M., Manuylov, I., & Smolka, M. (2021). Robots and Firms. *The Economic Journal*, 131(638), 2553–2584 (`docs/literature/robots-and-firms.md`).
- Asness, C. S., Frazzini, A., & Pedersen, L. H. (2012). Leverage Aversion and Risk Parity. *Financial Analysts Journal*, 68(1), 47–59 (`docs/literature/leverage-aversion-and-risk-parity.md`).
- `docs/tickers/BOTZ.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `BOTZ`, `GLD`, `VGIT`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.08`.
- Benchmark: 1/N buy and hold of `BOTZ`, `GLD`, and `VGIT`.

## The result expected, and what refutes it

Expected: DSR above `0.95`, drawdown under `15%`, and `Mkt-RF` below `0.10`. Refuted if DSR fails `0.95` or drawdown exceeds `20%`.

## The test

`uv run python scripts/backtest.py --jobs 1 botz-gld-vgit-rate-barbell` over `2005-06-02` to `2026-12-31` (`5,430` trading days). Record: `backtests/botz-gld-vgit-rate-barbell.json`.

## The result

**Candidate.** The sleeve achieved the shallowest maximum drawdown of all ten strategies (`-13.13%` versus buy-and-hold's `-29.41%`) and the lowest equity beta among the long-only barbells (`Mkt-RF = +0.046`, `R² = 0.066`), returning `+5.05%` a year at `6.42%` volatility for a Sharpe of `+0.52`, DSR `0.992`, and FF5+Mom alpha `+2.83%/yr` (post-2016 out-of-sample Sharpe `+0.48` versus `+0.70`).

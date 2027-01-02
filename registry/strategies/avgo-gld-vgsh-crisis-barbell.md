# AVGO, GLD, and VGSH VIX-gated crisis barbell

## In brief

- **Claim:** Gating an `AVGO`, `GLD`, and `VGSH` inverse-volatility barbell on `VIXCLS <= 25` avoids `AVGO`'s high-volatility crisis losses while keeping equity beta near zero.
- **Rule:** Each month, hold `AVGO`, `GLD`, and `VGSH` sleeves with positive 126-day return when `VIXCLS` is at or below 25, weighted inversely by 63-day volatility to a 10% target.
- **Result:** Sharpe +0.65 and +6.5% a year, against buy and hold's +29.9% a year, from 2005 to 2026, with a drawdown of 16.0%; candidate.

## The claim

`AVGO` earned strong positive daily averages in calm VIX regimes (`+0.210%` and `+0.164%`) but lost `-1.021%` and `-0.061%` per day during high-VIX regimes. Exiting when `VIXCLS` exceeds `25` should cut crash exposure sharply.

## The mechanism

Volatility management trims risk before crisis clusters compound (Moreira & Muir, 2017), while `GLD` and `VGSH` anchor portfolio volatility and suppress `Mkt-RF` beta.

## The sources

- Moreira, A., & Muir, T. (2017). Volatility-Managed Portfolios. *The Journal of Finance*, 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`).
- Baur, D. G., & Lucey, B. M. (2010). Is Gold a Hedge or a Safe Haven? *Financial Review*, 45(2), 217–229 (`docs/literature/gold-hedge-or-safe-haven.md`).
- `docs/tickers/AVGO.md` (`data_through: 2026-12-31`).

## The exact rule

- Tickers: `AVGO`, `GLD`, `VGSH`; dataset: `fred.VIXCLS`.
- Horizon: monthly.
- Filter: `return(price, 126) > 0 and series(fred.VIXCLS) <= 25`.
- Sizing: `weights: inverse_volatility`, `window: 63`, `side: long`, `target_volatility: 0.10`.
- Benchmark: 1/N buy and hold of `AVGO`, `GLD`, and `VGSH`.

## The result expected, and what refutes it

Expected: `Mkt-RF` beta below `0.10`, drawdown below `12%`, and DSR above `0.95`. Refuted if net Sharpe falls below `0.50` or fails DSR.

## The test

`uv run python scripts/backtest.py --jobs 1 avgo-gld-vgsh-crisis-barbell`. Record: `backtests/avgo-gld-vgsh-crisis-barbell.json`.

## The result

**Candidate.** Net of costs, the VIX-gated barbell returned `+6.49%` a year at `7.27%` volatility for a Sharpe of `+0.65` and cut maximum drawdown from `-44.28%` to `-15.97%` while invested `77.9%` of the time. It cleared DSR (`0.999`) with the lowest equity beta among long-only sleeves (`Mkt-RF = +0.084`, `R² = 0.082`, FF5+Mom alpha `+3.79%/yr`, post-2015 OOS Sharpe `+0.93` versus `+1.04`) but did not pass StepM.

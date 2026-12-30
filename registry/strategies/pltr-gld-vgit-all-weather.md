# PLTR, GLD, and VGIT all-weather risk-parity triad

## In brief

- **Claim:** Combining `PLTR` with near-zero-correlation gold (`GLD`) and intermediate U.S. Treasuries (`VGIT`) under trend-filtered inverse-volatility weights harvests positive alpha with effectively zero equity-market beta.
- **Rule:** Monthly, hold each of `PLTR`, `GLD`, and `VGIT` with a positive 200-day return, weighted inversely by 63-day volatility and scaled to 10% target volatility, holding T-bills otherwise.
- **Result:** 2005-10-04 to 2026-12-29: +6.39%/yr, 7.60% vol, Sharpe +0.64, max drawdown -15.43%; candidate.

## Thesis

`docs/tickers/PLTR.md` documents `PLTR`'s 0.092 daily correlation with `GLD` and 0.102 correlation with `AGG`. Grounded in Klemperer (1995) and Moreira and Muir (2017), inverse-volatility weighting assigns most capital to sovereign Treasuries and bullion while reserving a small, trend-filtered sleeve for `PLTR`'s right-tail software compounding.

## Backtest results

Over 5,342 periods from 2005-10-04 through 2026-12-29, `pltr-gld-vgit-all-weather` returned +6.39%/yr at 7.60% annualized volatility, a +0.64 Sharpe ratio, a 0.93 Sortino ratio, and a -15.43% maximum drawdown (nearly three times shallower than `1/N`'s -44.55%). Mean gross exposure was 0.63 (79.3% time in market).

- **Multiple-testing and factor checks:** Passed both DSR (0.998) and StepM on alpha. FF5 + momentum regression produced +4.63% ± 1.58% annualized alpha with a virtually zero market beta of +0.002 ± 0.010 ($R^2 = 0.032$; down-market beta -0.004, up-market beta +0.002).
- **Out-of-sample (after 2015-12-31, 2,763 periods):** Sharpe +0.89 versus +0.84 for `1/N`.
- **Excess-over-benchmark check:** Failed the one-sided monthly Sharpe gap test (-0.0564, p = 0.8320 over 255 months).

## Caveats and next steps

`VGIT` enters in late 2009 and `PLTR` in late 2020. Compared directly against the rejected `pltr-vgit-risk-parity` (no trend filter, no gold), adding the 200-day trend gate and `GLD` lifted Sharpe from +0.36 to +0.64 and cut drawdown from -21.51% to -15.43%. Status remains `prelive` (`candidate`).

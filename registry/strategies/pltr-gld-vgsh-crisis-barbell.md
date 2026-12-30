# PLTR, GLD, and VGSH ultra-defensive crisis barbell

## In brief

- **Claim:** Pairing `PLTR` with gold (`GLD`) and short-term U.S. Treasuries (`VGSH`) under trend-filtered inverse-volatility sizing targets near-zero equity beta and minimal duration risk.
- **Rule:** Monthly, hold each of `PLTR`, `GLD`, and `VGSH` with a positive 200-day return, weighted inversely by 63-day volatility and scaled to 10% target volatility, holding T-bills otherwise.
- **Result:** 2005-10-04 to 2026-12-29: +4.38%/yr, 6.63% vol, Sharpe +0.43, max drawdown -15.34%; candidate.

## Thesis

Replacing intermediate-duration `VGIT` with short-duration `VGSH` removes interest-rate duration shocks like 2022 while preserving the orthogonal `PLTR`-plus-`GLD` convexity structure motivated in `docs/tickers/PLTR.md` and Moskowitz, Ooi, and Pedersen (2012).

## Backtest results

Over 5,342 periods from 2005-10-04 through 2026-12-29, `pltr-gld-vgsh-crisis-barbell` returned +4.38%/yr at 6.63% volatility, a +0.43 Sharpe ratio, and a -15.34% maximum drawdown (versus -42.81% for `1/N`). Mean gross exposure was 0.62 (78.1% time in market).

- **Multiple-testing and factor checks:** Passed DSR (0.975), but failed StepM on alpha. FF5 + momentum alpha was +2.51% ± 1.39% with a market beta of +0.013 ± 0.008 ($R^2 = 0.025$).
- **Out-of-sample (after 2009-12-31, 4,273 periods):** Sharpe +0.55 versus +0.66 for `1/N`.
- **Excess-over-benchmark check:** Failed (-0.0984 monthly Sharpe gap, p = 0.9427).

## Caveats and next steps

Because `VGSH` has very low volatility (~1–2%), inverse-volatility weighting concentrates capital heavily in `VGSH`, starving `PLTR` and `GLD` of risk budget compared with `pltr-gld-vgit-all-weather` (+0.64 Sharpe, StepM pass). Remains `prelive` (`candidate`).

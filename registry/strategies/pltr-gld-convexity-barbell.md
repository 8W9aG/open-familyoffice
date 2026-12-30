# PLTR and GLD software-and-bullion convexity barbell

## In brief

- **Claim:** A two-asset trend-filtered inverse-volatility barbell of `PLTR` and `GLD` converts `PLTR`'s +1.12 right-tail skew into near-zero-beta alpha without needing fixed-income duration.
- **Rule:** Monthly, hold each of `PLTR` and `GLD` with a positive 200-day return, weighted inversely by 63-day volatility and scaled to 14% target volatility, holding T-bills otherwise.
- **Result:** 2005-10-04 to 2026-12-29: +9.28%/yr, 12.19% vol, Sharpe +0.65, max drawdown -35.70%; candidate.

## Thesis

`docs/tickers/PLTR.md` reports a 0.092 daily correlation between `PLTR` and `GLD`. Grounded in Klemperer (1995) and Moskowitz, Ooi, and Pedersen (2012), inverse-volatility weighting naturally allocates most capital to gold (~15% volatility) while keeping a risk-budgeted sleeve in `PLTR` (~69% volatility) during uptrends.

## Backtest results

Over 5,342 periods from 2005-10-04 through 2026-12-29, `pltr-gld-convexity-barbell` returned +9.28%/yr at 12.19% volatility, a +0.65 Sharpe ratio, a 0.94 Sortino ratio, and a -35.70% maximum drawdown versus -57.27% for `1/N`. Mean gross exposure was 0.55 (69.9% time in market).

- **Multiple-testing and factor checks:** Passed both DSR (0.999) and StepM on alpha. FF5 + momentum regression produced +7.23% ± 2.52% annualized alpha with a market beta of +0.058 ± 0.017 ($R^2 = 0.049$; down-market beta +0.047, up-market beta +0.061).
- **Out-of-sample (after 2009-12-31, 4,273 periods):** Sharpe +0.73 versus +0.68 for `1/N`.
- **Excess-over-benchmark check:** Failed the full-sample monthly Sharpe gap test (-0.0381, p = 0.7618 over 255 months).

## Caveats and next steps

Adding a third uncorrelated sleeve (`BTC-USD` in `pltr-gld-btc-triad`, `VGIT` in `pltr-gld-vgit-all-weather`, or `VHT` in `pltr-vht-gld-defensive-triad`) cuts drawdown further. Still, this pure two-asset barbell passes both DSR and StepM at 0.058 market beta and remains `prelive` (`candidate`).

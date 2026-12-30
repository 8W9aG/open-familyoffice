# PLTR versus MSFT enterprise-AI momentum duel

## In brief

- **Claim:** Trend-filtered relative-momentum rotation between Palantir (`PLTR`) and Microsoft (`MSFT`) captures enterprise-AI leadership while cutting single-name drawdowns via volatility scaling.
- **Rule:** Monthly, select the leader between `PLTR` and `MSFT` by trailing 126-day return, hold it if its 200-day return is positive at an 18% volatility target (63-day window), and hold T-bills otherwise.
- **Result:** 1987-01-05 to 2026-12-29: +13.87%/yr, 16.59% vol, Sharpe +0.70, max drawdown -44.51%; candidate.

## Thesis

Grounded in Klemperer (1995) and Jegadeesh and Titman (1993), `PLTR` and `MSFT` represent two contrasting poles of enterprise software switching costs: an agile, high-beta defense-and-AI specialist versus a mega-cap cloud incumbent. Rotating into the trailing 6-month leader with an absolute-trend gate and volatility target seeks to ride whichever regime dominates while muting bear markets.

## Backtest results

Over 40 years (10,073 periods from 1987-01-05 through 2026-12-29), `pltr-msft-enterprise-duel` returned +13.87%/yr at 16.59% volatility, a +0.70 Sharpe ratio, a 1.03 Sortino ratio, and a -44.51% maximum drawdown versus -70.25% for `1/N`. Mean gross exposure was 0.48 (74.3% time in market).

- **Multiple-testing and factor checks:** Passed DSR (1.000), but failed StepM on alpha. FF5 + momentum alpha was +6.18% ± 2.11% with a market beta of +0.452 ± 0.024 ($R^2 = 0.305$).
- **Out-of-sample (after 1995-12-31, 7,799 periods):** Sharpe +0.79 versus +0.78 for `1/N`.
- **Excess-over-benchmark check:** Failed (-0.0478 monthly Sharpe gap, p = 0.9385 over 480 months).

## Caveats and next steps

`PLTR` joins in September 2020, so the first 33 years reflect trend-filtered, volatility-managed `MSFT`. At 0.452 market beta, this strategy is far more correlated with equities than the `GLD`-anchored triads. Remains `prelive` (`candidate`).

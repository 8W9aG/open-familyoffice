# PLTR, NOC, and GLD software-defense-gold orthogonal triad

## In brief

- **Claim:** Pairing software-defined defense AI (`PLTR`) with legacy prime defense procurement (`NOC`) and bullion (`GLD`) under trend-filtered inverse-volatility sizing harvests sovereign-budget compounding at low equity beta.
- **Rule:** Monthly, hold each of `PLTR`, `NOC`, and `GLD` with a positive 200-day return, weighted inversely by 63-day volatility and scaled to 14% target volatility, holding T-bills otherwise.
- **Result:** 1982-11-02 to 2026-12-29: +11.09%/yr, 13.00% vol, Sharpe +0.57, max drawdown -38.70%; candidate.

## Thesis

Grounded in Klemperer (1995), Rogerson (1989), and Moskowitz, Ooi, and Pedersen (2012), this triad spans both halves of modern defense spending — legacy aerospace and missile-defense hardware (`NOC`) and battlefield AI software (`PLTR`) — anchored by zero-beta physical gold (`GLD`).

## Backtest results

Over 44 years (11,127 periods from 1982-11-02 through 2026-12-29), `pltr-noc-gld-defense-triad` returned +11.09%/yr at 13.00% volatility, a +0.57 Sharpe ratio (beating `1/N`'s +0.47 by +0.10), a 0.84 Sortino ratio, and a -38.70% maximum drawdown (nearly half of `1/N`'s -70.26%). Mean gross exposure was 0.58 (78.8% time in market).

- **Multiple-testing and factor checks:** Passed both DSR (1.000) and StepM on alpha. FF5 + momentum regression produced +4.20% ± 1.91% annualized alpha with a low market beta of +0.242 ± 0.015 ($R^2 = 0.108$).
- **Out-of-sample (after 2009-12-31, 4,273 periods):** Sharpe **+1.08** versus +0.86 for `1/N`, the strongest post-2009 out-of-sample Sharpe of all multi-asset `pltr-*` strategies.
- **Excess-over-benchmark check:** Virtually tied on the monthly Sharpe gap test (-0.0004, p = 0.5044 over 530 months).

## Caveats and next steps

`NOC` spans the full 44-year history, `GLD` enters in late 2004, and `PLTR` enters in September 2020. Remains `prelive` as a flagship `candidate`.

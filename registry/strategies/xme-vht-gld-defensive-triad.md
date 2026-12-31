# XME, VHT, and GLD defensive-cyclical barbell triad

## In brief

- **Claim:** Pairing cyclical `XME` with acyclical healthcare (`VHT`) and bullion (`GLD`) under inverse-volatility trend rules stabilizes compounding.
- **Rule:** Monthly hold tickers with positive 200-day return, weighted by inverse 63-day volatility to a 12% volatility target.
- **Result:** 2004-12-02 to 2026-12-30: +7.72%/yr, 11.86% vol, Sharpe +0.54, max drawdown -21.95%; candidate.

## Thesis

Grounded in Fama and French (1988), Moreira and Muir (2017), and `docs/tickers/XME.md` (`data_through: 2026-12-30`). Industrial-metal miners expand rapidly during tight-inventory booms and contract sharply in recessions. Pairing `XME` with defensive healthcare (`VHT`) and physical gold (`GLD`) offsets business-cycle contractions while trend filtering sidesteps multi-year mining busts.

## Evidence

Over 5,554 bars (`2004-12-02` to `2026-12-30`), the strategy compounded at `+7.72%/yr` with `11.86%` volatility, Sharpe `+0.54`, and max drawdown `-21.95%`, outperforming `1/N` on risk-adjusted return (`+8.88%/yr`, Sharpe `+0.46`, max drawdown `-50.87%`) while cutting drawdown by more than half. It passed DSR (`0.994` vs `0.95`) with post-2015 out-of-sample Sharpe `+0.76` (vs `+0.91` for `1/N`). Under FF5 plus momentum, market beta stayed low at `+0.340 ± 0.021` ($R^2 = 0.342$) with `+2.62% ± 2.02%` alpha and mean gross exposure `0.78` (`94.5%` in market). StepM did not reject zero alpha at 10% FWER.

## Next

Retain `xme-vht-gld-defensive-triad` as the lowest-drawdown `candidate` in the `XME` suite.

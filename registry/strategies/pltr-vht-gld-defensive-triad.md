# PLTR, VHT, and GLD software-healthcare-gold defensive triad

## In brief

- **Claim:** Combining `PLTR` with acyclical healthcare (`VHT`) and bullion (`GLD`) under trend-filtered inverse-volatility sizing delivers high risk-adjusted return with low equity-market beta and controlled drawdowns.
- **Rule:** Monthly, hold each of `PLTR`, `VHT`, and `GLD` with a positive 200-day return, weighted inversely by 63-day volatility and scaled to 14% target volatility, holding T-bills otherwise.
- **Result:** 2004-12-02 to 2026-12-29: +10.74%/yr, 12.39% vol, Sharpe +0.74, max drawdown -21.37%; candidate.

## Thesis

Grounded in Klemperer (1995), Moskowitz, Ooi, and Pedersen (2012), and `docs/tickers/PLTR.md`, pairing enterprise AI software (`PLTR`) with inelastic healthcare cash flows (`VHT`) and zero-correlation bullion (`GLD`) diversifies both growth-multiple compression and broad market drawdowns.

## Backtest results

Over 5,553 periods from 2004-12-02 through 2026-12-29, `pltr-vht-gld-defensive-triad` compounded at +10.74%/yr with 12.39% volatility, a +0.74 Sharpe ratio, a 1.06 Sortino ratio, and a -21.37% maximum drawdown (nearly half of `1/N`'s -41.02%). Mean gross exposure was 0.85 (93.4% time in market).

- **Multiple-testing and factor checks:** Passed both DSR (1.000) and StepM on alpha. FF5 + momentum regression produced +5.76% ± 2.20% annualized alpha with a market beta of +0.309 ± 0.023 ($R^2 = 0.270$).
- **Out-of-sample (after 2009-12-31, 4,273 periods):** Sharpe +0.96 versus +0.79 for `1/N`, beating the equal-weight benchmark by +0.17 Sharpe points out of sample.
- **Excess-over-benchmark check:** Failed the full-sample monthly Sharpe gap test (-0.0180, p = 0.6290 over 265 months).

## Caveats and next steps

`PLTR` joins in September 2020, so the pre-2020 record reflects `VHT` and `GLD`. Strong out-of-sample Sharpe (+0.96) and both DSR and StepM passes keep this strategy `prelive` as a core `candidate`.

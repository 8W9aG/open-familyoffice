## In brief

- **Claim:** Holding `LMT` when U.S. economic policy uncertainty (`USEPUINDXD`) is elevated and `SPY` otherwise shields equity capital during policy shocks (Baker, Bloom, and Davis, 2016).
- **Rule:** Weekly, hold `LMT` while the 30-day mean of `USEPUINDXD` exceeds its 365-day median, and hold `SPY` otherwise.
- **Result:** Sharpe +0.38 against +0.63 for 1/N from 1993 to 2026, with a drawdown of 66% against 51%; candidate.

## Thesis

Lockheed Martin derives 72% of sales from the U.S. government and carries a 0.54 market beta. Rotating from `SPY` into `LMT` during spikes in FRED's daily Economic Policy Uncertainty index tests whether sovereign defense cash flows shelter equity capital when newspaper policy uncertainty rises.

## Result

From `1993-02-02` to `2026-12-24` (8,533 trading days), `lmt-epu-policy-uncertainty-shield` returned +8.54%/yr at 23.63% volatility (Sharpe +0.376, max drawdown −65.71%, DSR 0.986), earning a `candidate` verdict but failing StepM. Static `1/N` `LMT`/`SPY` beat it on every dimension (+12.50%/yr, Sharpe +0.628, max drawdown −50.72%), both before 2015 (+0.445 vs +0.731) and after 2015 OOS (+0.580 vs +0.894; exposure null `p = 0.961`). Newspaper policy uncertainty reacts after prices move and often spikes during defense-budget sequester scares.

## Caveats

- ALFRED vintages for `USEPUINDXD` begin on 2014-03-27; earlier values rely on revised historical counts at an estimated release lag.
- Fails StepM, `after the source`, and `excess after costs and tax`; static 50/50 `LMT`/`SPY` dominates EPU switching.

## In brief

- **Claim:** Switching weekly between long-duration `VGT` and short-duration dividend equities (`SCHD`) based on 10-year Treasury yields (`DGS10`) captures equity-duration rate sensitivity (Dechow, Sloan, and Soliman, 2004).
- **Rule:** Weekly, hold `VGT` while the 21-day mean of `DGS10` is at or below its 252-day median, and hold `SCHD` otherwise.
- **Result:** Sharpe +0.90 against +0.94 for 1/N from 2011 to 2026, with a drawdown of 32% against 32%; candidate.

## Thesis

Information technology carries long implied cash-flow duration while high-dividend value equities (`SCHD`, 0.683 daily correlation with `VGT`) carry short cash-flow duration. Holding `VGT` when 10-year Treasury yields sit at or below their trailing one-year median and rotating into `SCHD` when yields break higher tests whether a simple rate-regime signal improves net risk-adjusted returns.

## Result

From `2011-10-25` to `2026-12-24` (3,814 trading days), `vgt-rates-duration-switch` returned +16.16%/yr at 18.66% volatility (Sharpe +0.897, max drawdown −31.90%, DSR 1.000), earning a `candidate` verdict and posting the highest net Sharpe of all ten `vgt-*` strategies. Stayed 100% invested and matched `1/N`'s +16.16%/yr return and −32.32% drawdown almost identically, yet trailed `1/N` Sharpe by 4.6 bps (+0.897 vs +0.943; post-2003 OOS +1.000 vs +1.035) after weekly turnover and UK offshore income tax on non-reporting `SCHD`.

## Caveats

- Fails StepM, `after the source`, and `excess after costs and tax` (exposure null `p = 0.409`).
- `SCHD` is not an HMRC approved offshore reporting fund, so realised gains on the defensive leg incur UK income tax rather than capital gains tax.

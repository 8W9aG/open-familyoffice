# ABT and VGIT defensive risk-parity pair

## In brief

- **Claim:** Pairing low-beta `ABT` with intermediate Treasuries (`VGIT`) under trend-filtered inverse-volatility sizing reduces drawdowns and equity beta.
- **Rule:** Monthly, hold each asset with positive 200-day return, inverse-volatility weighted over 63 days, scaled to 10% volatility, bills otherwise.
- **Result:** 6.60% a year, 8.29% volatility, Sharpe 0.34, Sortino 0.48, max drawdown -17.12%; candidate.

## Thesis

Because `ABT` shows 0.007 correlation with aggregate bonds and 0.64 equity beta (`docs/tickers/ABT.md`), a pure equity-bond risk-parity pair with `VGIT` tests whether Treasuries alone suffice as a hedge without gold ([medical-device-price-bargaining.md](../../docs/literature/medical-device-price-bargaining.md); [volatility-managed-portfolios.md](../../docs/literature/volatility-managed-portfolios.md)).

## Result

From `1981-01-05` to `2026-12-30` (`11,591` sessions), the pair returned 6.60% net per year with 8.29% volatility, a 0.34 Sharpe ratio, and a -17.12% maximum drawdown, trailing buy-and-hold's 0.44 Sharpe despite cutting drawdown from -45.73% and holding market beta at 0.16. FF5+Mom alpha was +0.48% per year (SE 1.09%, R² 0.158), and post-2015 out-of-sample Sharpe was +0.52 versus +0.53. Without gold, the sleeve passed DSR (0.989) for `candidate` but failed StepM.

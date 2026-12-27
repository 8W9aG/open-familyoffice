## In brief

- **Claim:** Rotating monthly between `VGT` (beta 1.11) and `VHT` (beta 0.74, 0.682 daily correlation) pairs cyclical tech growth with defensive healthcare across two UK reporting-fund Vanguard sector ETFs (Moskowitz and Grinblatt, 1999; Antonacci, 2014).
- **Rule:** Monthly, hold the stronger of `VGT` or `VHT` by 126-day return when its 200-day return is positive, scaled to 15% target vol; else bills.
- **Result:** Sharpe +0.43 against +0.70 for 1/N from 2004 to 2026, with a drawdown of 29% against 47%; candidate.

## Thesis

Both `VGT` and `VHT` launched on 2004-01-26, charge 0.09% annually, and hold HMRC reporting-fund status from 2010-09-01. Pairing high-beta information technology with defensive healthcare (0.682 daily correlation) tests whether sector momentum captures cyclical rotation cleanly under identical fee and tax rules.

## Result

From `2004-12-02` to `2026-12-24` (5,551 trading days), `vgt-vht-growth-vs-defensive-barbell` returned +6.85%/yr at 14.58% volatility (Sharpe +0.425, max drawdown −28.87%, DSR 0.977), earning a `candidate` verdict without passing StepM. It lowered maximum drawdown by 18.2 percentage points (−28.87% vs −47.02%), yet lagged static `1/N` (+12.58%/yr, Sharpe +0.698) both pre-2013 (+0.392 vs +0.599) and post-2013 OOS (+0.662 vs +0.964; exposure null `p = 1.000`).

## Caveats

- Fails StepM, `after the source`, and `excess after costs and tax`; static 50/50 `VGT`/`VHT` compounds 5.7 percentage points per year faster.
- Monthly switching rotates into defensive `VHT` after tech drawdowns have already occurred and lags re-entry into `VGT`.

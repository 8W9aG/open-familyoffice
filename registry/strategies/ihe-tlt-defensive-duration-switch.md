# IHE versus TLT defensive pharmaceuticals and long Treasury switch

## In brief

- **Claim:** Pairing low-beta `IHE` with `TLT` in a monthly dual-momentum switch hedges equity downturns using uncorrelated long-duration Treasuries.
- **Rule:** Monthly, hold the stronger of `IHE` or `TLT` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +3.64%/yr, Sharpe +0.198, DD −45.69%, DSR 0.832 over 5,930 days; rejected.

## The claim and mechanism

`IHE` has near-zero correlation to US investment-grade bonds (0.018 to `AGG` in `docs/tickers/IHE.md`). Pairing `IHE` with `TLT` tests whether Treasury duration improves defensive healthcare risk-adjusted returns.

## Results (2003-06-03 to 2026-12-24, 5,930 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +3.64% | +6.19% |
| Annualized volatility | 13.15% | — |
| Net Sharpe | +0.198 | +0.449 |
| Net Sortino | +0.278 | — |
| Max drawdown | −45.69% | −28.60% |
| Trades / Time in market | 23 / 79.7% | — |
| DSR / StepM | 0.8317 / Failed | — |
| Post-2013 OOS Sharpe | +0.193 | +0.586 |

## Caveats

- **Rejected on DSR and worse drawdown:** Switching between two non-reporting offshore funds (`IHE` and `TLT`) worsened max drawdown by 17.1 percentage points versus equal-weight 1/N (−45.69% vs −28.60%) and fell short of DSR 0.95 (0.832).

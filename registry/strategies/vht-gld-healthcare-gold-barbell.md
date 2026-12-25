# VHT versus GLD healthcare and gold orthogonal barbell

## In brief

- **Claim:** Rotating monthly between `VHT` and `GLD` pairs broad defensive US healthcare with an orthogonal gold hedge under dual HMRC reporting-fund status.
- **Rule:** Monthly, hold the stronger of `VHT` or `GLD` by 126-day return if its 200-day return is positive, scaled to 15% volatility, else Treasury bills.
- **Result:** +9.96%/yr, Sharpe +0.637, DD −26.52%, DSR 0.999 over 5,551 days; candidate.

## The claim and mechanism

`VHT` carries 16.88% annualized volatility and 0.042 daily correlation to `GLD` (`docs/tickers/VHT.md`). Both `VHT` (since 2010-09-01) and `GLD` (since 2011-10-01) hold HMRC approved reporting-fund status, avoiding UK offshore income-tax drag while testing monthly momentum across uncorrelated assets.

## Results (2004-12-02 to 2026-12-24, 5,551 days)

| Metric | Net strategy | 1/N benchmark |
| --- | ---: | ---: |
| Annualized return | +9.96% | +10.30% |
| Annualized volatility | 14.75% | — |
| Net Sharpe | +0.637 | +0.711 |
| Net Sortino | +0.892 | — |
| Max drawdown | −26.52% | −27.22% |
| Trades / Time in market | 11 / 93.4% | — |
| DSR / StepM | 0.9986 / Failed | — |
| Post-2013 OOS Sharpe | +0.730 | +0.882 |

## Caveats

- **Static barbell still wins:** Dual reporting-fund status delivered the highest net return (+9.96%/yr) and Sharpe (+0.637) of the ten `VHT` rules, with 19.4 points shallower drawdown than the non-reporting `IHE` equivalent. Even so, equal-weight 1/N still beat monthly switching in both full-sample (+0.711) and post-2013 (+0.882) Sharpe.

# TSM volatility-managed VIX regime trend

## In brief

- **Claim:** Holding `TSM` only during positive 200-day trends when `VIXCLS` is below 25 harvests its 0.261 volatility clustering and caps crash risk.
- **Rule:** Weekly, hold `TSM` scaled to 18% volatility when its 200-day return is positive and `VIXCLS` is below 25, else Treasury bills.
- **Result:** +5.95%/yr, Sharpe +0.330, DD −30.10%, DSR 0.961 over 7,143 days; candidate.

## The claim and mechanism

`TSM` displays strong absolute-return autocorrelation (0.261 at lag 1) and flat returns (+0.013%/day at 3.91% daily std) in turbulent VIX condition 4 (`docs/tickers/TSM.md`, Moreira and Muir, 2017). Gating exposure on `VIXCLS < 25` avoids crisis turbulence while holding calm uptrends.

## Results (1998-08-04 to 2026-12-24, 7,143 days)

| Metric | Net strategy | Buy-and-hold |
| --- | ---: | ---: |
| Annualized return | +5.95% | +19.81% |
| Annualized volatility | 14.57% | 43.67% |
| Net Sharpe | +0.330 | +0.608 |
| Net Sortino | +0.481 | — |
| Max drawdown | −30.10% | −84.63% |
| Trades / Time in market | 67 / 61.5% | — |
| DSR / StepM | 0.9607 / Failed | — |
| Post-2015 OOS Sharpe | +0.853 | +1.049 |

## Caveats

- **Best drawdown cap, heavy return cost:** Achieved the lowest drawdown of all seven candidates (−30.10%, a 54.5-point reduction versus buy-and-hold), but sitting in bills 38.5% of the time missed `TSM`'s high-volatility condition-3 surges (+0.237%/day), cutting full-sample Sharpe to +0.330.

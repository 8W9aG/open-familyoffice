# IHE volatility-managed VIX regime trend

## In brief

- **Claim:** Holding `IHE` only during positive 200-day trends when `VIXCLS` is below 25 avoids negative turbulent-regime returns and caps drawdowns.
- **Rule:** Weekly, hold `IHE` scaled to 15% volatility when its 200-day return is positive and `VIXCLS` is below 25, else Treasury bills.
- **Result:** +2.89%/yr, Sharpe +0.164, DD −46.56%, DSR 0.767 over 4,990 days; rejected.

## The claim and mechanism

`IHE` posted negative daily means in both turbulent VIX regimes (−0.331%/day in condition 3 and −0.076%/day in condition 4) alongside 0.232 lag-1 absolute-return autocorrelation (`docs/tickers/IHE.md`, Moreira and Muir, 2017).

## Results (2007-02-27 to 2026-12-24, 4,990 days)

| Metric | Net strategy | Buy-and-hold |
| --- | ---: | ---: |
| Annualized return | +2.89% | +10.59% |
| Annualized volatility | 11.22% | 18.70% |
| Net Sharpe | +0.164 | +0.569 |
| Net Sortino | +0.225 | — |
| Max drawdown | −46.56% | −38.41% |
| Trades / Time in market | 58 / 62.5% | — |
| DSR / StepM | 0.7667 / Failed | — |
| Post-2015 OOS Sharpe | +0.059 | +0.530 |

## Caveats

- **Tax-destroyed defensive ETF:** Executing 58 weekly trades on a UK non-reporting offshore fund triggered repeated offshore income-tax bills without CGT allowances, turning a 10.59%/yr, −38.41% drawdown ETF into +2.89%/yr with a deeper −46.56% drawdown.

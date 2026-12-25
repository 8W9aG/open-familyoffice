# VHT volatility-managed VIX regime trend

## In brief

- **Claim:** Holding `VHT` only when its 200-day trend is positive and `VIXCLS` stays below 25 avoids negative turbulent regimes while preserving UK capital gains tax status.
- **Rule:** Weekly, hold `VHT` scaled to 15% volatility when its 200-day return is positive and `VIXCLS` is below 25, else Treasury bills.
- **Result:** +4.59%/yr, Sharpe +0.300, DD −23.59%, DSR 0.921 over 5,557 days; rejected.

## The claim and mechanism

`VHT` averaged −0.402% per day in condition 3 and −0.111% in condition 4 with strong volatility clustering (`docs/tickers/VHT.md`). Unlike non-reporting `IHE`, `VHT` holds HMRC reporting-fund status since 2010-09-01, testing Moreira and Muir (2017) without offshore income-tax destruction.

## Results (2004-11-23 to 2026-12-24, 5,557 days)

| Metric | Net strategy | Buy-and-hold VHT |
| --- | ---: | ---: |
| Annualized return | +4.59% | +10.63% |
| Annualized volatility | 10.58% | — |
| Net Sharpe | +0.300 | +0.613 |
| Net Sortino | +0.414 | — |
| Max drawdown | −23.59% | −39.38% |
| Trades / Time in market | 57 / 68.3% | — |
| DSR / StepM | 0.9208 / Failed | — |
| Post-2015 OOS Sharpe | +0.417 | +0.721 |

## Caveats

- **Tax rescued drawdown, not Sharpe:** Reporting-fund status cut max drawdown nearly in half relative to `ihe-vix-vol-managed-trend` (−23.59% vs −46.56%), but sitting in cash 31.7% of the time and scaling an already low-volatility ETF (16.88%) cost 604 bps per year and failed DSR (0.921).

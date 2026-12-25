# AAPL volatility-managed VIX regime trend

## In brief

- **Claim:** Holding `AAPL` only during positive 200-day trends when `VIXCLS` is below 25 avoids negative turbulent-regime returns and cuts Apple's drawdown.
- **Rule:** Weekly, hold `AAPL` scaled to 18% volatility when its 200-day return is positive and `VIXCLS` is below 25, else Treasury bills.
- **Result:** Net Sharpe +0.55 vs +0.62 for buy-and-hold (1990–2026), +10.42%/yr, max drawdown −36.69% vs −81.80%, DSR 1.000, StepM passed; candidate.

## The claim and mechanism

`AAPL` exhibits strong volatility clustering (0.213 absolute-return autocorrelation at lag 1) and negative average daily returns (−0.066%/day) in turbulent VIX condition 4 versus +0.183%/day in calm condition 1 (`docs/tickers/AAPL.md`, Moreira and Muir, 2017). Filtering out high-VIX weeks avoids crisis volatility while keeping exposure in calm uptrends.

## Results (1990-01-09 to 2026-12-24, 9,309 days)

| Metric | Net strategy | Buy-and-hold |
| --- | ---: | ---: |
| Annualized return | +10.42% | +21.26% |
| Annualized volatility | 14.54% | 41.87% |
| Net Sharpe | +0.550 | +0.617 |
| Net Sortino | +0.811 | +0.903 |
| Max drawdown | −36.69% | −81.80% |
| Trades / Time in market | 88 / 58.8% | — |
| DSR / StepM | 0.9996 / Passed | — |
| Post-2015 OOS Sharpe | +0.677 | +1.045 |

## Caveats

- **Missed V-shaped recoveries:** Sitting in bills 41.2% of the time cut drawdown by 45.1 percentage points and earned candidate status, but missed post-crash rebounds (such as April 2025's +15.33% day) when `VIXCLS` remained above 25, dragging post-2015 OOS Sharpe to +0.677 vs +1.045.

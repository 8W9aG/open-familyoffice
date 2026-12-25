# VHT short-term weekly post-drop reversion

## In brief

- **Claim:** Buying `VHT` after 3% weekly sell-offs inside a positive 200-day trend harvests its strong negative short-term return autocorrelation.
- **Rule:** Weekly, hold `VHT` scaled to 15% volatility when its 200-day return is positive and its 5-day return is below −3%, else Treasury bills.
- **Result:** +1.29%/yr, Sharpe −0.126, DD −15.03%, DSR 0.278 over 5,557 days; rejected.

## The claim and mechanism

`VHT` exhibits statistically significant negative lag-1 daily autocorrelation (−0.067 against 0.013 SE) and 16.88% volatility (`docs/tickers/VHT.md`), motivating a short-term reversal test after Lehmann (1990).

## Results (2004-11-23 to 2026-12-24, 5,557 days)

| Metric | Net strategy | Buy-and-hold VHT |
| --- | ---: | ---: |
| Annualized return | +1.29% | +10.63% |
| Annualized volatility | 4.23% | — |
| Net Sharpe | −0.126 | +0.613 |
| Net Sortino | −0.173 | — |
| Max drawdown | −15.03% | −39.38% |
| Trades / Time in market | 37 / 3.4% | — |
| DSR / StepM | 0.2775 / Failed | — |
| Post-1986 OOS Sharpe | +0.375 | +0.729 |

## Caveats

- **Signal starvation:** Because low-volatility `VHT` rarely drops 3% in a week during an uptrend, the rule sat in Treasury bills 96.6% of the time, delivering negative net Sharpe (−0.126) and failing both DSR (0.278) and trading-speed checks.

# IHE short-term weekly post-drop reversion

## In brief

- **Claim:** Buying `IHE` after 5-day sell-offs below −3% inside a positive 200-day trend harvests its negative lag-1 autocorrelation and defensive profile.
- **Rule:** Weekly, hold `IHE` scaled to 15% volatility when its 200-day return is positive and its trailing 5-day return is below −3%, else Treasury bills.
- **Result:** +1.63%/yr, Sharpe +0.029, DD −13.53%, DSR 0.552 over 4,990 days; rejected.

## The claim and mechanism

`IHE` exhibits statistically significant negative lag-1 daily return autocorrelation (−0.046, SE 0.014) and low 18.70% volatility (`docs/tickers/IHE.md`). Following Lehmann (1990), this rule tests whether buying 3% weekly dips inside an uptrend captures defensive mean reversion.

## Results (2007-02-27 to 2026-12-24, 4,990 days)

| Metric | Net strategy | Buy-and-hold |
| --- | ---: | ---: |
| Annualized return | +1.63% | +10.59% |
| Annualized volatility | 3.93% | 18.70% |
| Net Sharpe | +0.029 | +0.569 |
| Net Sortino | +0.041 | — |
| Max drawdown | −13.53% | −38.41% |
| Trades / Time in market | 42 / 4.4% | — |
| DSR / StepM | 0.5517 / Failed | — |
| Post-1986 OOS Sharpe | +0.474 | +0.657 |

## Caveats

- **Refuted:** Spending only 4.4% of days in the market across 42 trades earned +1.63%/yr (Sharpe +0.029, DSR 0.552)—barely matching Treasury bills and failing decisively after costs and UK offshore-fund tax.

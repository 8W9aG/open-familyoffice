# The Price of Political Uncertainty — Theory and Evidence from the Option Market

## Citation

Bryan Kelly, Ľuboš Pástor and Pietro Veronesi, 12 July 2015 draft, Journal of Finance 2016. [The Price of Political Uncertainty — Theory and Evidence from the Option Market](https://www.farfe.org/2015ConferencePapers/Kelly_Pastor_Veronesi.pdf#page=1).

## Status

**Not applicable.** The strategy switches sides using a different indicator.

## Read

On 2026-12-31, AI read the draft’s model, sample and primary estimates. The journal tables may differ.

## Summary

**Claim.** Options spanning political events command higher prices for variance and downside protection.

**Method.** Compare index and country ETF options that span national elections or summits with neighbouring maturities. Examine implied volatility, skew and the premium over realised variance.

| Setting | Finding |
| --- | --- |
| 20 countries through 2012 | US S&P 500 observations start in 1990 |
| One-month at-the-money puts | About 5.1% higher prices |
| Average annual variance premium differential | 0.0107 |

## Where the claims go beyond the evidence

**Limits.** The variance comparison bears on compensation. The price difference alone includes expected jumps. The pooled effect gives no standalone US seller profit after hedging and spreads.

## Use in this repo

**Application.** `registry/strategies/option-side-policy-uncertainty.yaml` compares 30 and 365 days of news. To test a calendar, freeze the first public event date and flag expiries that span it. Keep 2012 as the draft endpoint for #1342.

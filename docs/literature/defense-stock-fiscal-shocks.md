# Using Stock Returns to Identify Government Spending Shocks

**Citation.** Jonas D. M. Fisher (Federal Reserve Bank of Chicago) and Ryan H. Peters (University of Pennsylvania). "Using Stock Returns to Identify Government Spending Shocks." *The Economic Journal*, Vol. 120, No. 544, pp. 414–436, May 2010. DOI: [10.1111/j.1468-0297.2010.02355.x](https://doi.org/10.1111/j.1468-0297.2010.02355.x).

**Status.** **used** — motivates using defense-contractor equity returns as a forward-looking fiscal-news barometer in `docs/tickers/PPA.md` and `ppa-*` strategies.

**Read.** Read bibliographic details, identification design, and headline multiplier findings via web search summaries on 2026-12-28. We did not inspect the full PDF or online appendix verbatim.

## Summary

- **Claim:** Innovations in the accumulated excess returns of large US military contractors identify unanticipated government spending shocks better than lagging national-accounts series.
- **Method:** Fisher and Peters construct a market-cap-weighted index of top US military contractors and measure its excess returns over the broad market. They enter statistical innovations to accumulated excess returns into a quarterly postwar US macroeconomic VAR. The VAR tracks GDP, hours worked, private consumption, real wages, and federal defense outlays.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Identification proxy | Top US military contractors | Accumulated excess stock returns |
| Cumulative fiscal multiplier | Five-year horizon, baseline VAR | ~1.5 |
| Output, hours, consumption | Positive defense-stock shock | Statistically significant rise |
| Real wage response | Positive defense-stock shock | Initial drop, then rise after ~1 year |
| Timing advantage | Equity prices vs NIPA outlays | Equities price fiscal news first |

## Where the claims go beyond the evidence

- **Small contractor panel.** A few large prime contractors dominate the equity index, so firm-specific commercial aerospace or execution shocks can contaminate the fiscal proxy.
- **Quarterly VAR sensitivity.** Multiplier estimates vary across sample start dates, lag orders, and working-paper vs published specifications.
- **No tradable return rule.** The authors use defense equity returns to identify macro impulses rather than to test a live trading strategy.

## Use in this repo

- **Direct link to `PPA` as a fiscal-news vehicle.** `PPA` holds the same US prime defense contractors that Fisher and Peters use to measure defense-spending expectations.
- **Supports momentum and relative-strength signals.** If defense equities capitalize multi-year procurement news ahead of federal outlays, sustained relative strength against `SPY` captures fiscal repricing in real time.
- **Grounds `docs/tickers/PPA.md` Section 5.** Complements [Identifying Government Spending Shocks](identifying-government-spending-shocks.md) and [How Does the US Government Finance Fiscal Shocks?](fiscal-shocks-debt-financing.md).

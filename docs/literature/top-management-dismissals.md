# Performance Changes Following Top Management Dismissals

**Citation.** David J. Denis (Purdue University) and Diane K. Denis (Purdue University). "Performance Changes Following Top Management Dismissals." *The Journal of Finance*, 50(4), 1029–1057, September 1995. DOI: `10.1111/j.1540-6261.1995.tb04049.x`.

**Status.** **used** — motivates section 2 and section 8 of `docs/tickers/VZ.md` by framing Verizon's October 2025 forced CEO replacement and subsequent restructuring.

**Read.** Read via journal abstract and academic summaries on 2026-12-27. We did not read the full PDF or inspect all tables verbatim, so this page reports only verified metadata, sample counts, and headline findings.

## Summary

- **Claim.** Forced resignations of top executives follow large declines in operating performance and precede significant operating improvements and downsizing. Normal retirements show much smaller operating changes.
- **Method.** The authors study 908 management changes (Chairman, CEO, or President) and 353 top-executive changes between 1985 and 1988. Using 721 general and 296 top-executive cases with full accounting data, they track operating income, downsizing, and control events before and after turnover.
- **Findings, as the source reports them.**

| Metric / Setting | Finding |
| :--- | :--- |
| Sample period | 1985–1988 US public firms |
| Sample size | 908 management changes (353 top-executive changes, 296 with full accounting data) |
| Pre-dismissal operating trend | Forced dismissals follow large, statistically significant operating declines |
| Post-dismissal operating trend | Operating performance improves significantly after forced dismissals |
| Restructuring and control | Dismissals trigger heavy downsizing and elevated corporate control activity |
| Normal retirements | Followed by small operating gains and minimal restructuring |

## Where the claims go beyond the evidence

- **Short late-1980s sample.** Four years (1985–1988) coincided with the leveraged-buyout and hostile-takeover wave. Board governance and activist dynamics differ today.
- **Mean reversion risk.** Firms experiencing deep operating declines naturally mean-revert partially even without a CEO dismissal, making causal attribution hard without a matched control group.
- **Accounting versus stock returns.** Operating-income recovery does not automatically produce abnormal equity returns if the market prices the turnaround on announcement day.

## Use in this repo

- **Contextualizes Verizon's leadership transition.** Verizon replaced CEO Hans Vestberg with Dan Schulman in October 2025 after prolonged share underperformance and subscriber churn. Headcount cuts and margin recovery followed in 2026.
- **Informs event-study ideas.** Section 8 of `docs/tickers/VZ.md` records a testable hypothesis on forced CEO turnovers using `sec-edgar` 8-K Item 5.02 filings across the S&P 100 universe.
- **Avoids single-name hindsight.** One turnaround at `VZ` is an anecdote, not an edge. Any management-turnover rule must pass cross-sectional out-of-sample testing across all registered firms.

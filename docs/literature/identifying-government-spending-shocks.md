# Identifying Government Spending Shocks: It's All in the Timing

**Citation.** Valerie A. Ramey (University of California, San Diego). "Identifying Government Spending Shocks: It's All in the Timing." *Quarterly Journal of Economics*, Vol. 126, No. 1, pp. 1–50, February 2011. DOI: [10.1093/qje/qjq008](https://doi.org/10.1093/qje/qjq008).

**Status.** **used** — informs the anticipation-timing analysis of defense budgets and contract awards in `docs/tickers/LMT.md` and `lmt-spy-low-beta-defense-switch`.

**Read.** Read bibliographic details, defense-news identification design, and headline fiscal-multiplier estimates via web search summaries on 2026-12-26. We did not inspect the full PDF or online appendix verbatim.

## Summary

- **Claim:** Markets and households anticipate defense spending buildups before outlays enter national accounts, so standard VAR models misdate fiscal shocks.
- **Method:** Ramey builds two anticipation-aware measures of government spending shocks. One is a narrative defense-news series from 1939 to 2008 based on press reports of military buildups. The other uses post-1969 Survey of Professional Forecasters defense forecast errors. She compares impulse responses against standard quarterly VAR identifications.
- **Findings, as the source reports them:**

| Metric | Setting | Reported value |
| --- | --- | ---: |
| Narrative defense-news sample | Historical military buildup news | 1939–2008 |
| SPF forecast-error sample | Professional defense spending forecasts | 1969–2008 |
| Government spending multiplier | All specifications, narrative defense news | 0.6 to 1.2 |
| Multiplier including WWII | Full narrative sample | 1.0 to 1.2 |
| Post-WWII multiplier | Post-1947 narrative sample | 0.6 to 0.8 |
| Private consumption response | Positive defense-news shock | Declines (negative wealth effect) |

## Where the claims go beyond the evidence

- **Major-war dominance.** Large twentieth-century wars (WWII, Korea, Vietnam) drive much of the variance in the narrative defense-news series.
- **Quarterly macro aggregation.** National-accounts timing does not capture daily equity repricing around individual DoD contract awards or quarterly backlog releases.
- **No equity trading rule.** Ramey estimates macroeconomic multipliers rather than tradable defense-contractor return spreads.

## Use in this repo

- **Explains why defense equities lead budget outlays.** Ramey's anticipation finding explains why `LMT` reprices on conflict headlines, multi-year contract awards, and backlog jumps long before federal outlays show up in GDP releases.
- **Supports price-trend over lagging macro filters.** Equity prices absorb defense news before quarterly fiscal data publish. Our `lmt-*` strategies therefore use daily price momentum, gold proxies, and daily `USEPUINDXD` instead of quarterly GDP series.
- **Grounds `docs/tickers/LMT.md` Section 5.** Complements [Measuring Geopolitical Risk](measuring-geopolitical-risk.md) and [Government Spending, Political Cycles, and the Cross Section of Stock Returns](government-spending-political-cycles.md).

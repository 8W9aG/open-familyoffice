# Business Cycle Variation in the Risk-Return Trade-off

**Citation.** Hanno Lustig (UCLA Anderson and NBER) and Adrien Verdelhan (MIT Sloan and NBER). [Business Cycle Variation in the Risk-Return Trade-off](https://doi.org/10.1016/j.jmoneco.2012.11.003), *Journal of Monetary Economics* 59, supplement, S35–S49, 15 December 2012. The [MIT manuscript](https://dspace.mit.edu/server/api/core/bitstreams/43d979ce-2f56-466e-8411-6db837dd1542/content) dates from 1 November 2012. I found no replication package or funding or tool disclosure.

**Status.** **Used.** The output-gap revision cites the paper for its decision to wait for a turn in output. The authors test different signals.

**Read.** On 2027-01-01 a model subagent read the abstract, introduction, sections 2–4 and Tables 1–4 in the authors' words. I checked the rules and results in the manuscript text. I did not inspect the separate online appendix, read values from figures or use summaries for missing sections.

## Summary

**Claim.** The authors find higher returns per unit of risk for US stocks after business cycle peaks than after troughs over a one-year holding period. They find a similar pattern across the G7.

**Method.** The authors subtract Global Financial Data Treasury bill returns from monthly CRSP stock returns. They group purchases into five successive three-month windows after each National Bureau of Economic Research (NBER) peak or trough. A peak starts a recession and a trough starts an expansion. They hold stocks for a quarter or a year. They estimate standard errors with 500 bootstrap samples, drawing with replacement within quarters and keeping the dates fixed.

The main US comparison runs from January 1945 through December 2009. Longer US samples start in December 1925 and January 1854 and end in December 2009. The G7 comparison uses OECD dates from January 1955 through August 2010.

**Findings, as the source reports them.** Tables 1 and 2, panel II, give these annual Sharpe ratios for US stocks from 1945 through 2009. Quarter 1 covers months 1–3 after the turn.

| Entry quarter | Hold one quarter after peak | After trough | Hold one year after peak | After trough |
| --- | ---: | ---: | ---: | ---: |
| 1 | −0.30 | 1.11 | 0.43 | 0.51 |
| 2 | 0.71 | 0.52 | 0.78 | 0.19 |
| 3 | 0.26 | 0.38 | 0.62 | 0.14 |
| 4 | 1.08 | 0.30 | 0.82 | 0.42 |
| 5 | 1.11 | 0.21 | 0.67 | 0.67 |
| All windows | 0.57 | 0.52 | 0.66 | 0.38 |

For one-year holdings the mean excess return was 11.31% after peaks and 5.28% after troughs. Both overall Sharpe estimates had a standard error of 0.14.

**When could an investor act?** NBER announcements can follow peaks by up to a year. Tables 3 and 4 instead test monthly signals from January 1967 through December 2009. They use Chauvet and Piger's recession probability and the Chicago Fed National Activity Index (CFNAI), which combines 85 indicators.

The table gives annual Sharpe ratios for one-year holdings. Each row lists entry quarters 1 through 5 in order, then the overall ratio for each side.

| Start and end of recession | After peak | After trough | Overall peak / trough |
| --- | --- | --- | --- |
| NBER benchmark | −0.26, 0.11, 0.19, 0.57, 0.79 | 0.03, −0.13, 0.08, 0.18, 0.70 | 0.25 / 0.15 |
| Probability above 80% for three months, then below 80% | 0.72, 0.95, 1.10, 0.56, 0.06 | 0.88, 0.75, 0.17, −0.15, −0.10 | 0.71 / 0.35 |
| Probability above 60%, then below 30% | 0.17, 0.26, 0.60, 0.46, 0.36 | −0.05, −0.14, 0.28, 0.08, 0.80 | 0.36 / 0.17 |
| CFNAI below −0.7 for three months, then above −0.7 | 0.46, 0.31, 0.67, 0.51, 0.13 | 0.23, 0.11, 0.32, 0.32, 0.75 | 0.42 / 0.33 |
| CFNAI below −0.7, then above 0.2 | −0.27, 0.17, 0.45, 0.59, 0.40 | 0.24, 0.15, 0.07, 0.39, 0.50 | 0.23 / 0.27 |
| Both signals meet their respective two thresholds for entry and exit | 0.47, 0.43, 0.60, 0.21, 0.14 | −0.05, −0.14, 0.28, 0.08, 0.80 | 0.39 / 0.17 |

## Where the claims go beyond the evidence

**A weak first quarter leaves the rest of the recession open.** Table 1 gives a first-quarter annual excess return of −4.64% after peaks, with a standard error of 7.87 percentage points. The second quarter earned 11.79%. The authors count time from a peak and keep the holding period fixed. Postwar contractions averaged ten months, so a one-year trade can cross the next trough. A fifth-quarter buyer may already face an expansion. These estimates cannot tell us what stocks earned only while the economy still contracted.

**Confirmation takes time.** The three-month rules require two further observations after the first crossing, plus time for publication. The other rules can act on the first qualifying release. None implies a fixed delay from the actual peak. Section 2.3 omits the three-month wait for the single CFNAI threshold. The table above follows the explicit captions. The authors use historical releases of CFNAI only from January 2001 onward.

**The signal matters.** With two CFNAI thresholds the overall Sharpe ratio was higher after troughs. The longest sample, January 1854 through December 2009, covers only 32 cycles. Table 2 gives 0.25 after peaks and 0.55 after troughs for that sample. Even the NBER comparison changes from 0.66 versus 0.38 to 0.25 versus 0.15 when the sample starts in 1967.

## Use in this repo

**The entry rules answer different questions.** The [parent strategy](../../registry/strategies/index-futures-output-gap.md) buys ES and NQ when two-year industrial production growth falls below its ten-year mean. The [revision](../../registry/strategies/index-futures-output-gap-turn.md) uses the median and requires production to rise over three months. The paper's probability rule can trigger while production still falls. It gives no evidence that buying should wait for production to rise.

**Two changes prevent a clean comparison.** From 2000 through 2026 the parent earned a Sharpe ratio of 0.28 and the revision earned 0.31. Holding both futures earned 0.41. Maximum drawdowns were 56%, 39% and 66%, respectively. Both rules failed. To isolate the effect of waiting, keep the trend measure fixed and vary only the requirement for rising production. The existing results cannot attribute the smaller drawdown to that requirement alone.

# Can Agentic AI Predict Stock Returns in Real Time?

**Citation.** Zefeng Chen and Darcy Pu (Guanghua School of Management, Peking University). "Can Agentic AI Predict Stock Returns in Real Time?" Working paper, December 2026, marked preliminary. [SSRN 6134446](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=6134446). Preprint, no venue given. The PDF, the portfolio returns and the 2025 scores are in [mapledust0/AI-Stock-Nowcasting](https://github.com/mapledust0/AI-Stock-Nowcasting) (MIT). The written reports, the 2026 scores and the daily holdings are private. An earlier title was "Autonomous Market Intelligence: Agentic AI Nowcasting Predicts Stock Returns". The paper gives no funding disclosure.

**Status.** **Used.** `docs/soundness.md` O10 counts only the evidence after a model's release for a strategy that calls a language model. This paper is a public record of that kind, and it shows how little 19 months can prove. It doesn't change the rule.

**Read.** Read on 2026-12-29 from the PDF in the repository, 54 pages, dated 16 December 2026, through its text layer. A language model read it for this page. It read Sections 1 to 5 and Appendices A to D in the source's own text, and the figures only as captions and labels. It skimmed Appendix E and the industry tables of Appendix D. It also read the abstract, the introduction and Section 4.2 of the version of 20 November 2026, and the repository's README at six dates. The recomputed numbers below come from the repository's `data.json` at commit `c577d31`, and are marked as such.

## Summary

**Claim.** A language model with web search rates large US stocks before the market opens. Its one-month and one-quarter ratings line up with later returns, and the authors call the predictability "modest". Its one-day ratings don't predict direction.

**Method.**

- **Forecasts.** Since 14 April 2025, one fixed prompt asks for a report on each Russell 1000 stock while the market is closed. The model chooses its own searches. Each report gives a rating from −5 to +5 and a price target at six horizons, from one day to one year.
- **Models.** Grok 3, 4 and 4.1 to 18 December 2025, then Gemini 3 to 3.8 Flash. The authors infer the changes within each platform from release news and from the reports' format.
- **Sample.** 349,667 fresh reports on 379 dates, to 6 November 2026. Ratings carry forward on days with no new report.
- **Portfolios.** The 20 highest-rated and 20 lowest-rated stocks, weighted by market value with a 20% cap. A new portfolio forms each day and is held for 1, 5, 22 or 66 sessions. Ties go to the larger company.
- **Returns.** Price returns from open to open, before trading costs.
- **Measures.** Return over the Russell 1000, alpha on five Fama–French factors plus momentum (FF6), rating deciles and rank correlations. The errors are Newey–West with five lags. Factors end on 30 September 2026.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Monthly top 20, to 6 November 2026 | return, against the index | 43.4%, 24.2% |
| The same, README, to 24 December 2026 | return, against the index | 52.32%, 24.79% |
| Monthly top 20 | mean return over the index, bp a day | 4.52 (t = 1.16) |
| Monthly top 20 | FF6 alpha, bp a day | 8.19 (t = 1.77) |
| Monthly top 20 | Sharpe ratio | 1.48 |
| Monthly bottom 20 | FF6 alpha, bp a day | 0.10 (t = 0.02) |
| Monthly deciles, highest less lowest | FF6 alpha, bp a day | 6.01 (t = 1.19) |
| Daily top 20, daily bottom 20 | return, index 35.1% | 71.1%, 85.6% |
| Daily top 20 | FF6 alpha, bp a day | 11.28 (t = 1.82) |
| The same, with the previous day's factors added | FF6 alpha, bp a day | 5.19 (t = 0.98) |
| Russell 1000 index | FF6 alpha, bp a day | 6.46 (t = 2.25) |
| The same, with the previous day's factors added | FF6 alpha, bp a day | −0.41 (t = −0.40) |
| 24 decile spreads, six ratings by four holding periods | significant after Holm | 0 |
| Turnover of holding slots a day | daily, monthly | 75.0%, 4.0% |
| Quoted half-spread of the stocks traded | daily, monthly, bp | 2.18, 2.30 |
| Spread of Gemini's one-day ratings, April to October 2026 | fall in standard deviation | 62.6% |

## Where the claims go beyond the evidence

**The headline alpha has a timing fault, and the paper's own appendix shows it.** The portfolio returns run from open to open, and the factors run from close to close. So each return overlaps only part of its factor day. With that mismatch, the index itself earns a significant alpha of 6.46 bp a day. A passive index has no skill to pick stocks, so that alpha is an artefact. With the previous day's factors added, the index's alpha falls to about zero, and the daily top 20's falls by half. The abstract gives the monthly alpha of 8.19 bp with no word of this. The paper gives no FF6 figure with the previous day's factors for the monthly portfolio.

**The monthly alphas with better timing disagree.** With the previous day's factors added, the monthly top 20's alpha is 3.53 bp on eight AP-tree portfolios (t = 0.95). It is 11.67 bp on five IPCA factors (t = 2.27). The second result supports the authors. On that model, the index still has an alpha of 3.12 bp (t = 1.38).

**The headline portfolio changed after the results were known.** The README of January 2026 led with the daily top 20: an alpha of 18.4 bp a day and a Sharpe ratio of 2.43. The version of 20 November 2026 still led with it, at 69.9%. The version of December leads with the monthly top 20. From July to 6 November 2026, the daily top 20 lost 11.7%. Over the whole record, the daily bottom 20 beat it. The November version already reported all four holding periods. Every version that I read leads with 20 stocks. But no registration before April 2025 fixes the size or the holding period.

**The first headline faded after it was public.** I recomputed the daily top 20 from the data file of November. From 12 January to 6 November 2026, it returned 9.0% against 5.9% for the index. That is 2.3 bp a day over the index (t = 0.28).

**Few independent bets.** The record has one market path of 19 months, mostly rising. Technology is 53.0% of the daily top 20's weight, and semiconductors are 20.5%.

**No costs in the headline.** The paper reports turnover and spreads, but no return after costs.

**Credit.** The authors call the predictability modest. They report the timing problem, the failed one-day ratings, the Holm test and the change in Gemini's scale themselves. They leave gaps in the record where collection failed, and don't fill them later. Few papers publish a live record that can be recomputed.

## Use in this repo

The recomputed numbers in this section use the 406 daily returns to 24 December 2026. The t-statistics are Newey–West with 22 lags, the holding period (`metrics.long_run_variance`).

**Was the top 20 chosen first (point 1 of #4776)?** Nobody can show it, as said above. The choice matters less than expected here. All 39 sizes beat the index, by 1.6 to 6.2 bp a day, but none passes a two-sided 5% test. The largest t-statistic is 1.66, at 25 stocks. That just passes the one-sided line of 1.645 that our paper trades use, but it is the best of 39 sizes.

**How long the record must run (point 2).** The top 20's return over the index has an annual Sharpe ratio of 0.79. By the method of [`papers/paper-trading-length/`](../../papers/paper-trading-length/README.md), a test planned for that edge needs 6.18/0.79², or about 9.9 years. The minimum track record is 4.3 years (`metrics.min_track_record`). The record has 1.6 years. These lengths take the observed edge as the true one, and a smaller true edge needs longer.

**Costs (point 3).** At the monthly portfolio's turnover, spreads cost little: 4.0% a day, bought and sold at 2.30 bp, is about 0.2 bp a day. The daily portfolio pays about 3.3 bp a day, half of its 6.79 bp over the index. Both sums are mine. They count holding slots, not value, and leave out price impact and tax.

**Exposure and each model alone (point 4).** I regressed the monthly top 20 on the Russell 1000's returns over the same open-to-open periods, which removes the timing fault.

| Period | Days | Return over the index, bp a day | Beta | Alpha, bp a day |
| --- | --- | --- | --- | --- |
| Whole record | 406 | 5.73 (t = 1.65) | 1.25 | 4.30 (t = 1.22) |
| Grok, to 18 December 2025 | 151 | 6.94 (t = 2.22) | 1.49 | 2.49 (t = 0.72) |
| Gemini, after that | 255 | 5.01 (t = 0.95) | 1.16 | 4.41 (t = 0.85) |

A quarter of the return over the index is market exposure. In Grok's period it is almost two thirds. Neither model's alpha is significant alone. The first weeks of Gemini's period still hold stocks that Grok chose. The paper's FF6 fit also shows a tilt to large companies: SMB is −0.44 (t = −2.90), in Table 4 of the November version. The tie rule adds to that tilt. In the public 2025 scores, a median of 14 stocks a day rate above the 20th, and 13 tie with it. The fit shows no momentum tilt (0.03).

**Were the 2026 scores frozen in time (point 5)?** Only in small part can an outsider check it. The repository published 15 daily top-20 lists between 12 January and 23 February 2026. GitHub's own log of pushes, which the authors can't edit, dates 14 of them before the 09:30 open in New York, one by three seconds. The list of 10 February came 28 minutes after it. The lists give names without scores or horizons. No other 2026 score is public. The 2025 scores appeared on 27 December 2026, after their outcomes. A hash of each day's file, published before the open, would have settled the question.

**What it means for O10.** The paper and its companion ([`real-time-versus-replay.md`](real-time-versus-replay.md)) make two halves of one argument. A replay overstates a model's skill, so only live evidence counts. Live evidence then takes years. A language-model strategy also changes under the test: this record spans eight model versions, and Gemini's scale shrank by 62.6% with the same prompt. A rule on such scores should use ranks, not fixed levels, and should record the model's version with each forecast.

**Our own factor fits (#4784).** `open_familyoffice/evaluation/factors.py` fits each strategy on the same close-to-close factors. US stock strategies fit well: `spy-vol-target-hourly` has an R² of 0.81. The module also fits crypto and FX strategies, whose days don't end at the New York close. The paper's fault could be there too, and nobody has checked. #4784 fits passive holdings as controls, as the paper does with its index. The factor fits change no verdict.

**For the maintainer.** None.

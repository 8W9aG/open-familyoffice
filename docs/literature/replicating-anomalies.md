# Replicating Anomalies

**Citation.** Kewei Hou (Ohio State University), Chen Xue (University of Cincinnati) and Lu Zhang (Ohio State University and NBER). "Replicating Anomalies." *The Review of Financial Studies* 33(5), May 2020, pp. 2019–2133. [doi.org/10.1093/rfs/hhy131](https://doi.org/10.1093/rfs/hhy131). Received June 2017, accepted October 2018. Working paper: [NBER w23394](https://www.nber.org/papers/w23394), May 2017. No code or data: the returns and accounting data come from CRSP and Compustat, which aren't free. The working paper states no funding. The authors test their own q-factor model on the anomalies.

**Status.** **Planned.** #11 holds the evaluator's sensitivity report, and this paper shows how much one implementation choice moves a result. No code in the repo uses it yet.

**Read.** Read on 2026-11-27. The journal version is behind a paywall. I read the authors' NBER working paper of May 2017 (130 pages), which has 447 anomalies, against the published version's 452. The published numbers below come only from the journal's abstract, which Crossref holds. A subagent extracted the working paper with `pdftotext`. It read the main text and Tables 1 to 4 and 6, three of them as page images. It skimmed the appendix of variable definitions. I checked the quotes and the category counts below against the text. The two versions may differ in more than the counts.

## Summary

**Claim.** Most published anomalies in U.S. stock returns don't survive a common, careful replication. Equal weights and breakpoints that include NASDAQ give microcaps a large weight, and microcaps drive the original results. Microcaps are hard to trade.

**Method.**

- **The library.** The working paper has 447 anomaly variables in six categories. They are momentum (57), value against growth (68), investment (38), profitability (79), intangibles (103) and trading frictions (102). Each holding period counts as its own anomaly, so one signal held for 1, 6 and 12 months is three.
- **One procedure for all.** Deciles with NYSE breakpoints, value-weighted returns, January 1967 to December 2014. Annual sorts use the last fiscal year's data from July. Quarterly items wait four months after the quarter ends, and earnings wait for their announcement date. Financial firms and negative book equity are excluded. There is no price screen.
- **The test.** An anomaly replicates if its high-minus-low decile return has |t| ≥ 1.96, with t-values adjusted for heteroskedasticity and autocorrelation. A stricter hurdle follows Harvey, Liu & Zhu (2016): t = 3 in the working paper, 2.78 in the journal.
- **The model.** The authors' q-factor model (market, size, investment and profitability) is tested on the anomalies that replicate.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Journal: 452 anomalies, NYSE breakpoints, value weights | share with \|t\| < 1.96 | 65% |
| The same, trading frictions | share with \|t\| < 1.96 | 96% |
| The same, hurdle 2.78 | share that fail | 82% |
| Working paper: 447 anomalies | number with \|t\| < 1.96 | 286 (64%) |
| The same, by category | failures | momentum 20, value 37, investment 11, profitability 46, intangibles 77, frictions 95 |
| The same, hurdle 3 | number that fail | 380 (85%) |
| Working paper: 161 that replicate | q-factor alphas significant at 5% | 46 |
| The same | mean absolute high-minus-low alpha | 0.26% a month |
| The same | GRS rejections at 5% and 1% | 107 and 72 |
| 1967–2014, all stocks | microcaps' share of firms | 61% |
| The same | microcaps' share of market value | 3.28% |
| Short-term reversal, this paper against the original | high-minus-low return a month | −0.26% (t = −1.31) against −1.99% (t = −12.55) |
| Idiosyncratic volatility, 1-month hold | the same | −0.51% (t = −1.62) against −1.06% (t = −3.1) |

Even the anomalies that replicate are smaller than reported. For example, 6-month momentum earns 0.82% a month (t = 3.49) here, against 1.1% (t = 3.61) originally.

## Where the claims go beyond the evidence

**"Widespread p-hacking" is an inference, not a measurement.** The paper shows that the anomalies fail under a different procedure. It doesn't show that the original authors searched over procedures. Some failures come from other choices or periods. The authors find that idiosyncratic volatility replicates with NASDAQ breakpoints. Two anomalies fade or reverse after their original samples.

**The count inflates with variants.** Each holding period is a separate anomaly, and the tests are strongly dependent. The paper applies no correction for this beyond the single t-hurdle. "95 of 102" trading-friction failures counts many signals three times.

**Costs are argued, not measured.** The case against microcaps is that they are costly to trade. The paper computes no turnover, trading costs or net returns, for microcaps or for the replicating anomalies.

**The authors judge their own model.** The q-factor model is the authors'. The working paper tests no other factor model on the anomalies, such as Fama and French's five factors.

**"Markets are more efficient than previously recognized" is wider than the test.** The evidence covers value-weighted portfolios with NYSE breakpoints in U.S. stocks. It says little about microcaps, which may hold real but costly mispricing.

**Errors in the working paper.**

- The headline says the q-factor model leaves 46 alphas significant, "11 with t ≥ 3". The category sections say 2, 0, 3, 3, 4 and 1, which sum to 13. So the abstract's "150 with t < 3" would be 148.
- Table 1 titles the profitability panel "(78)", but it lists 79 variables, as the text says.
- The text gives tail risk's 12-month return as 0.19% (t = 1.13). Table 3 shows 0.05% (t = 0.16). The 0.19% belongs to another variable.
- Every table caption says "576 Months", but many anomalies start later than 1967.

**Credit.** The authors apply one stated procedure to every anomaly, and state the timing rules that avoid look-ahead. They show where the original choices differ, and rerun some anomalies under those choices. They admit that their own q-factors are "not entirely immune to data mining".

## Use in this repo

**Fix the benchmark method before testing.** The paper's main point is that an implementation choice can decide the result. For an equity strategy, #11 should report the result under one stated benchmark method. It should also report the main variants: NYSE breakpoints, value weights, and a microcap filter. The nonstandard-errors review (`docs/literature/nonstandard-errors.md`) makes the same point.

**Weight by what can be traded.** An equal-weighted backtest gives microcaps most of its weight. The cost models (#9) should price those trades, or the strategy should exclude stocks below a size or liquidity floor. That decision belongs in the registry entry, not in the analysis.

**Copy the timing rules.** The four-month lag on quarterly data, the announcement dates for earnings and the delisting returns guard against look-ahead and survivorship. A registry dataset of company fundamentals needs each value with the date it became public. The hourly tick already records when it first saw each value.

**Count variants as trials.** A signal at three holding periods is three trials. The trial ledger (#7) should count them so, and DSR (`docs/literature/deflated-sharpe-ratio.md`) and the haircut (`docs/literature/backtesting-haircut-sharpe.md`) should use that count.

**Publication isn't evidence.** A published anomaly is a hypothesis, not a result. The repo's strategies based on published signals should pass the same harness (#87) as any other, from their own backtest.

**A question for the maintainer.** Should the registry set one benchmark method for equity sorts, such as NYSE breakpoints and value weights, that every equity strategy uses by default?

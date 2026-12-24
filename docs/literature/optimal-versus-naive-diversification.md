# Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?

**Citation.** Victor DeMiguel (London Business School), Lorenzo Garlappi (McCombs School of Business, University of Texas at Austin) and Raman Uppal (London Business School and CEPR). "Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?" *Review of Financial Studies* 22(5), May 2009, pp. 1915–1953, [DOI 10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075). The journal put it online on 3 December 2007, behind a paywall. I read an earlier draft, "How Inefficient is the 1/N Asset-Allocation Strategy?", dated 1 December 2005. The [University of Warwick](https://warwick.ac.uk/fac/soc/wbs/subjects/finance/events/recentevents/pastevents/behaviouralfinance1day/uppal_paper_06.pdf) hosts it for a 2006 conference. The draft names no funding. It thanks John Campbell and Luis Viceira for data and code, and Roberto Wessels for the sector data. It releases no code or data.

**Status.** **Planned.** The soundness checklist (`docs/soundness.md`, M7) already names 1/N as a benchmark for every strategy, beside buy-and-hold of its own universe. #238 will test a strategy's Sharpe ratio against it, and SPA_c (`open_familyoffice/evaluation/stats/selection.py`, #11) can take it as the benchmark. No code builds the 1/N series yet, and #261 holds that work.

**Read.** I read it on 2026-11-28. I read the December 2005 draft's whole text with `pdftotext`: Sections 1 to 7, Tables 1 to 6 and 11 to 13. I read the equations as extracted text, which loses some symbols. I didn't read Appendices A and B in detail, or Tables 7 to 10. I didn't see the published RFS version. Its abstract gives a different design: 14 models, seven datasets, and critical windows of about 3,000 months for 25 assets and 6,000 for 50. So the numbers below are the draft's, and the RFS paper's can differ. I recomputed each Sharpe ratio and CEQ in the table below from the reported means and variances.

## Summary

**Claim.** Out of sample, the 1/N rule usually has a higher Sharpe ratio and certainty-equivalent return than optimised portfolios, and always a lower turnover. The gain from optimal diversification is smaller than the loss from estimating its inputs with error.

**Method.**

- **The strategies.** Thirteen: the market alone, and 1/N with and without rebalancing. The others are mean-variance and minimum-variance, each with and without short-sale and borrowing limits, and Bayes-Stein shrinkage, with and without limits. Pástor's Data-and-Model approach, Kan and Zhou's three-fund rule and two dynamic models complete the list. 1/N with rebalancing is the benchmark.
- **The data.** Nine datasets. Two are 10 S&P sector portfolios (January 1981 to December 2002) and 10 industry portfolios (July 1963 to November 2004). A third is nine international indices (January 1970 to July 2001). Others combine the Fama–French factors with 20 size and book-to-market portfolios. Two quarterly datasets of a stock index and a bond serve the dynamic models. A simulation gives a tenth.
- **The scheme.** A rolling estimation window of M = 120 periods, then a one-period hold out of sample, repeated to the end of the data.
- **The measures.** The out-of-sample Sharpe ratio of the fund of risky assets, and the CEQ, μ − (γ/2)σ², with γ = 1. Turnover is the mean of the summed absolute trades per period.
- **The tests.** Jobson and Korkie's test with Memmel's correction for the Sharpe ratios, and a delta-method test for the CEQs. The p-values are one-sided: 1/N against itself has 0.5.
- **The simulation.** A one-factor model with an annual factor mean of 8% and volatility of 16%, and zero alpha. Three assets have betas from 0.5 to 1.5, and idiosyncratic volatility drawn from 15% to 25%. It runs one path of 24,000 months, with windows of 10, 100, 250 and 500 years.

**Findings, as the source reports them.**

| Setting | Statistic | 1/N, rebalanced | Mean-variance | Best other |
| --- | --- | --- | --- | --- |
| Table 3: 10 sectors and the S&P 500, 264 months, in sample | Sharpe ratio, monthly | 0.188 | 0.385 | |
| The same, out of sample | Sharpe ratio | 0.188 | 0.079 | 0.144 (the market) |
| The same | CEQ | 0.00693 | 0.00315 | |
| The same | turnover per month | 0.031 | 1.189 | 0.075 (constrained minimum variance) |
| Table 4: 10 industries, 497 months, out of sample | Sharpe ratio | 0.135 | −0.036 | 0.155 (minimum variance, p = 0.30) |
| Table 5: nine international indices, 379 months, out of sample | Sharpe ratio | 0.128 | −0.072 | 0.150 (constrained minimum variance, p = 0.16) |
| Table 11: simulated, 4 assets, 10-year window | Sharpe ratio | 0.130 | 0.013 | 0.133 (constrained minimum variance, p = 0.17) |
| Table 12: the same, 100-year window | Sharpe ratio | 0.130 | 0.138 (p = 0.02) | 0.146 (Data-and-Model) |
| Table 13: simulated, 100 assets, 100-year window | Sharpe ratio | 0.146 | 0.048 | 0.134 (constrained minimum variance) |

The text's other window lengths come with no table. A 10% idiosyncratic volatility needs 500 years. With 100 assets, the window is "more than 1,000 years". Out of sample, the constrained minimum-variance portfolio beat 1/N significantly on only one dataset. Even there, its turnover was two to six times higher.

## Where the claims go beyond the evidence

**1/N and the market seem to be scored on more months.** In Tables 3 to 6, the out-of-sample mean and variance of 1/N with rebalancing match its in-sample values to five places. The market alone matches the same way. The paper scores the optimised strategies on the last T − M months only, and 1/N without rebalancing differs too. The text says the sector 1/N Sharpe ratio is 0.18762, "just as it was in-sample". So the benchmark seems to cover 120 more months than the strategies it beats. A paired test such as Jobson and Korkie's needs the same months for both. The simulated tables don't show this, because there the two values differ.

**The abstract's 50 years is not in the tables.** The abstract and the conclusion say mean-variance needs 50 years to beat 1/N with four assets. Section 5.3 says "about 100 years", and the simulation grid has no 50-year window. The 500-year and 1,000-year figures come from tables that the draft doesn't report.

**One simulated path.** Each simulated result comes from one path of 24,000 months. The p-values measure the error within that path, not over draws of the model's parameters. The idiosyncratic volatilities are drawn once.

**Many specifications, one reported.** Section 6 says the authors had "more than 360 tables" and report the setting "least favorable to the 1/N strategy". That choice works against their own claim, which the authors deserve credit for. But a reader can't check it, and the rule isn't the same for every step.

**The Sharpe test assumes Normal, independent returns.** Jobson and Korkie's test with Memmel's correction assumes IID Normal returns. Monthly equity returns are fat-tailed and their volatility clusters. The test's p-values, down to 0.01, may be too small (see the next section).

**No costs.** The paper reports turnover but charges no costs for it. A mean-variance turnover of 1.19 a month, or 12.7 in the simulation, would be ruinous at any cost. Charging it would only widen 1/N's lead, but the size of the lead in net terms is unknown.

## Use in this repo

**1/N is already in the checklist.** `docs/soundness.md` M7 compares each strategy with buy-and-hold of its universe and with 1/N, over the same window. This paper is the reason that 1/N belongs there. Optimised weights rarely beat 1/N with 10 years of monthly data. A strategy that claims to beat 1/N with less data needs a test that allows for that.

**The same window, for every series.** The draft's apparent mismatch of windows is the error that M7's "over the same window" rules out. #261 builds the 1/N and buy-and-hold series on the strategy's own out-of-sample times, so the paired tests in #238 and `selection.py` see the same periods.

**Not the paper's test.** The paper uses the Jobson–Korkie–Memmel test. `docs/literature/sharpe-ratio-difference-test.md` found that it rejects a true null up to 14.5% of the time at a nominal 5%. #238 uses Ledoit and Wolf's studentized bootstrap instead.

**Charge costs before the comparison.** 1/N rebalanced monthly turned over about 3% of wealth a month here. An optimised book turned over 40 times more. The verdict (#12) should compare net returns, with the cost model applied to both the strategy and the benchmark.

**The critical window as a check.** The simulation's lesson carries over: estimation error grows with the number of assets and with how close the covariance matrix is to singular. A portfolio strategy in the registry should state its estimation window and asset count. #5 could then compare them with the windows here as a warning, not a rule.

**A question for the maintainer.** For a strategy that trades one asset, 1/N is just that asset, so it adds nothing to buy-and-hold. Should M7 require 1/N only for strategies that hold two or more assets?

# Does Peer-Reviewed Research Help Predict Stock Returns?

**Citation.** Andrew Y. Chen (Federal Reserve Board), Alejandro Lopez-Lira (University of Florida) and Tom Zimmermann (University of Cologne and Centre for Financial Research). "Does peer-reviewed research help predict stock returns?" [arXiv:2212.10317](https://arxiv.org/abs/2212.10317) v7, 29 December 2025, first posted 20 December 2022. An earlier title was "Peer-reviewed theory does not help predict the cross-section of stock returns". Preprint, no venue given: Crossref lists only the SSRN version, [doi.org/10.2139/ssrn.4308069](https://doi.org/10.2139/ssrn.4308069). The code is on [GitHub](https://github.com/chenandrewy/flex-mining), and the data on Chen's site. The published predictors come from Chen and Zimmermann's open-source dataset (#492), and the accounting data from Compustat and CRSP. The views are not necessarily the Federal Reserve's. No funding is disclosed.

**Status.** **Planned.** #425 builds strategies from the literature, and this paper sets how much a published source should count for them. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the arXiv PDF, v7, 56 pages. I extracted the text. I read the abstract, the introduction with its implications, and Sections 2 to 4 in the source's own text. They cover the mining, the average predictor and theory. I didn't read Section 5 or the appendices closely, and didn't see the figures.

## Summary

**Claim.** Mining 29,000 accounting ratios for t-statistics above 2.0 finds predictors that do as well after their sample as published ones. Both keep about half their return after the original sample ends. Research that names a theory, risk or mispricing, does no better than mining. Only research agnostic about the cause shows a small, uncertain edge.

**Method.**

- **Mined ratios.** 242 variables (241 Compustat annual items and CRSP market equity), each over one of 65 denominators, as a ratio or a growth rate. That gives about 29,000 ratios after dropping duplicates.
- **Strategies.** Each signal is lagged 6 months from the fiscal year end and sorted each June into long-short deciles, equal- or value-weighted.
- **Published predictors.** The Chen and Zimmermann dataset's predictors, built to each original paper's specification, kept if their original-sample t-statistic is above 2.0.
- **The benchmark.** For each published predictor, every mined ratio with a t-statistic above 2.0 over the same sample and weighting. That is about 6,000 mined strategies for each. All are signed and scaled to 100 basis points a month in sample.
- **Theory.** The authors read 173 predictor-papers and classed each by its explanation: 34 risk, 105 mispricing and 34 agnostic.
- **Tests.** Post-sample returns, CAPM and FF3 plus momentum alphas, with errors clustered by month and predictor.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Published and mined predictors, after the sample | share of in-sample return kept | about 50% each |
| CAPM alpha after the sample | share kept, published and mined | 60% and 52% |
| FF3 plus momentum alpha after the sample | which does better | mining, slightly |
| Mispricing papers against mining | long-short return, FF3 plus momentum alpha | +4 bp, −17 bp a month |
| Risk papers against mining | by most measures | underperform |
| Agnostic papers against mining | edge a month | 9 to 31 bp |
| Papers with a model of any kind | share of predictor-papers | 14.5% |
| Book-to-market, momentum and size | after the sample, against mining | similar |

## Where the claims go beyond the evidence

**The best category is the largest of 33 estimates.** The agnostic edge of up to 31 points is the biggest of 33 comparisons. The authors say it "should be shrunk toward the average of about zero". So the only category that beats mining may not beat it.

**The benchmark is a large average.** Each published predictor is compared with about 6,000 mined ratios. The average of thousands of strategies is a smooth line, and one published predictor isn't. The test compares their means, which is the right question for a prior, but it says little about any single strategy.

**The classing of theory is manual.** The authors read each paper and chose its category, and they publish the quotes that justify each one. That is open, but the categories are their judgement.

**US stocks only, and no costs.** The predictors are cross-sectional US stock strategies, with returns before costs. The result says nothing directly about other markets, or about strategies from books and practitioners.

**Credit.** The authors share code and the classification quotes. They match sample periods and weightings for each comparison, check several factor models, and report where mining does better. They name the multiple-comparisons problem in their own best result.

## Use in this repo

**How much a published source counts (point 1).** For the mean, very little. A published US stock predictor should be expected to keep about half its in-sample return, and a mined one about the same. The repo's other decay reviews agree on the size: `post-publication-decay.md` (58% less after publication) and `strategy-decay.md` (about half). So the advice of those reviews stands: halve a published strategy's in-sample return before it is the expected return in a verdict. Being published earns no further credit.

**Each published strategy tried is a trial (point 2, #7).** If peer review adds little over mining, the literature is a search, and the project's own choice among papers is a further search. So each published strategy the project tries goes in the ledger as a trial, whether or not its paper is famous. The project's plan to build ten strategies from the literature (#425) is then at least ten trials, plus their variants. The ledger already records every trial, so this needs no new code.

**A stated reason shouldn't raise the prior (point 3).** On this paper's evidence, a risk story or a mispricing story doesn't predict better post-sample returns, and risk stories did worse. So the decision rule shouldn't raise a strategy's prior for its stated reason. A reason still helps a reader judge whether a result is plausible. Changing the prior by category would change the decision rule, which is the maintainer's to decide. So this page only records that the evidence doesn't support it.

**The data, against JKP and HXZ (point 4, #492).** The paper's published predictors come from Chen and Zimmermann's open dataset (#492), which keeps each original paper's specification.

- **`jkp-replication-crisis.md`** finds that most factors replicate, in the US and in 93 countries. That agrees with this paper's "half survives".
- **`replicating-anomalies.md`** (Hou, Xue and Zhang) finds that most anomalies fail once microcaps get less weight.

In my reading, the three differ mainly in how they treat microcaps and what counts as success. This paper's equal-weighted results include microcaps. So I'd expect its post-sample returns to be higher than a tradable version's.

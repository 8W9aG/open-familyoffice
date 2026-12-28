# Gaussian Approximation of Maxima of Wiener Functionals and Its Application to High-Frequency Data

**Citation.** Yuta Koike (University of Tokyo, Tokyo Metropolitan University, the Institute of Statistical Mathematics, and CREST of the Japan Science and Technology Agency). "Gaussian approximation of maxima of Wiener functionals and its application to high-frequency data." *The Annals of Statistics* 47(3), 1663–1687, June 2019 ([doi.org/10.1214/18-aos1731](https://doi.org/10.1214/18-aos1731), [arXiv:1709.00353](https://arxiv.org/abs/1709.00353)). The review uses version 5 on arXiv, of 6 February 2019. The test is the function `llag.test` in the R package `yuima`, since version 1.7.2. Crossref lists a supplement, and no correction or retraction.

**Status.** **Not applicable.** The test asks whether two prices are related at any shift. Two markets that move at the same moment, with no lead, fail its null too. So it can't answer the question of `papers/cdx-lead-credit-funds/`.

**Read.** Read on 2026-12-28 by an AI agent, from the text of the arXiv PDF. It read the Introduction, Section 2, Section 4.1 on the lead-lag test, and Section 5 with Table 1 in full. It did not read Section 3 or Section 4.2 in full, and it did not check the proofs in the Appendix. It did not see the journal's version or its supplement.

## Summary

**Claim.** The largest of many statistics of a Gaussian process has almost the same distribution as the largest of matching normal variables. This gives a valid test of whether two prices, traded at different times, are correlated at any shift.

**Method.**

- **Model.** Two prices follow Brownian motions that are correlated at one or more fixed shifts. Volatility can change over time, but it is not random. The times of the trades are fixed, and can differ between the two markets.
- **Hypotheses.** The null is that the correlation is zero at every shift. The alternative is that it isn't zero at one shift or more (equation 4.2).
- **Statistic.** The largest absolute value, over a grid of trial shifts, of the covariance estimator of Hoffmann, Rosenbaum and Yoshida (2013).
- **Critical value.** A wild bootstrap. Each price move of each market is multiplied by its own random sign, and the statistic is computed again. The author recommends signs of plus or minus one with equal odds.
- **Theory.** The test has the right size in the limit, and its power goes to one (Proposition 4.2). The largest gap between trades must shrink fast enough.
- **Simulation.** A true shift of 0.1 on a period of length 1, 10,000 samples a setting, and 999 bootstrap draws. With different times, each market has 300 trades and the grid has 601 shifts.

**Findings, as the source reports them.** The share of samples in which the test rejects at the 5% level (Table 1):

| Setting | Correlation 0 | 0.25 | 0.50 | 0.75 |
| --- | --- | --- | --- | --- |
| Same times, a gap of 0.001 | 0.050 | 1.000 | 1.000 | 1.000 |
| Same times, a gap of 0.003 | 0.051 | 0.281 | 0.993 | 1.000 |
| Same times, a gap of 0.006 | 0.050 | 0.131 | 0.802 | 1.000 |
| Different times, 300 trades each | 0.051 | 0.152 | 0.879 | 1.000 |

The paper also builds confidence bands for volatility at each moment. That part has no bearing on a lead.

## Where the claims go beyond the evidence

**"The absence of lead-lag effects" means no correlation at all.** The abstract and the title of Section 4.1 use that name. But a shift of zero is one of the shifts that the null covers. A rejection can therefore come from markets that move together with no lead. The equations are clear about this, and the name is not.

**Every simulation has a lead or no relation.** None has two markets that are correlated at the same moment only. That is the usual case for two related markets.

**Noise in single prices is outside the model.** The paper doesn't discuss it for this test, and no simulation has it.

**Equal numbers of trades.** With different times, both markets have 300 trades. No simulation has one market that trades much less often.

**Volatility that depends on the prices is left out.** The author says so, and leaves it to future research. In real markets, volatility often rises when prices fall.

**No real data.** The lead-lag test runs on simulated prices only.

## Use in this repo

The simulations in this section are ours. They are diagnostics for this review. Except where stated, each market has 300 trades at random times on a grid of 1,000 steps. The trial shifts run from −0.3 to 0.3 in steps of 0.02, which is 31 shifts and not the source's 601. The bootstrap has 199 draws. A row has 1,000 samples at a correlation of zero, and 400 otherwise.

| Setting | Rejects at 5% |
| --- | --- |
| No relation | 0.053 |
| Correlation 0.5, true lead of 0.1 | 0.973 |
| Correlation 0.5, **no lead** | 0.983 |
| Correlation 0.8, **no lead** | 1.000 |
| No relation, one market with 30 trades | 0.039 |
| Correlation 0.5, true lead of 0.1, one market with 30 trades | 0.108 |
| No relation, noise of 0.05 in each price | 0.002 |
| Correlation 0.5, true lead of 0.1, noise of 0.05 in each price | 0.093 |

The noise has a standard deviation of 0.05. The price itself moves by about 0.058 between two trades, so this noise is large.

**The null is the wrong one for the CDX paper.** The test rejects as often with no lead as with one. The index and the funds of `papers/cdx-lead-credit-funds/` move together within five minutes, so a rejection there would tell us nothing about a lead. The paper needs no change.

**Noise makes the test cautious, and it costs most of the power.** In our runs, it did not produce false rejections. It cut the rejections of a real relation from 97% to 9%. The bootstrap flips each move alone, so it loses the link that noise creates between one move and the next. This is our explanation, and the source has no result on it.

**A market that trades rarely also costs power.** The theory lets the times differ, and the size stayed near 5% with 30 trades against 300. The power fell from 97% to 11%.

**A bootstrap over whole sessions answers the right question.** `early_share` in `scripts/cdx_lead_measures.py` draws whole sessions. The same draws can judge the covariance at a shift less that at the opposite shift, which is zero when there is no lead. We simulated 100 sessions a sample, 400 samples a row, with a shift of 0.02:

| Setting | 95% interval excludes zero |
| --- | --- |
| No relation | 0.058 |
| Correlation 0.5, no lead | 0.068 |
| Correlation 0.5, no lead, one market with 30 trades | 0.053 |
| Correlation 0.5, no lead, 30 trades and noise of 0.05 | 0.068 |
| Correlation 0.5, true lead of 0.02 | 1.000 |

- **It keeps close to its level when the markets move together.** The standard error of these shares is about 0.011.
- **It needs less of the model.** Whole sessions keep the noise and the changes in volatility inside each day. It assumes only that the sessions are roughly independent.
- **It needs many sessions.** The test of Koike works on one long period, and this is its one advantage.
- **The two tables don't compare power.** The second uses 100 times as much data, and we gave it the true shift.

**It has one possible use, as a first check.** Before anyone reports the shift that the estimator finds, the pair must be related at some shift. The test checks that on a single event, such as one contract listed on two prediction markets. A rejection permits the question of a lead, and doesn't answer it. No open issue needs this now, so the review opens none.

**The missing test is still missing from this source.** `lead-lag-non-synchronous-data.md` pointed here for a test of a lead. Its rule stands: compare the two opposite shifts, and draw whole days or events.

**No qualitative rule to test.** The paper has no judgement or forecast that a checklist or a scored probability would fit.

# Estimation of the Lead-Lag Parameter from Non-Synchronous Data

**Citation.** Marc Hoffmann (ENSAE and CREST), Mathieu Rosenbaum (Université Pierre et Marie Curie) and Nakahiro Yoshida (University of Tokyo). "Estimation of the lead-lag parameter from non-synchronous data." *Bernoulli* 19(2), 426–461, 2013 ([doi.org/10.3150/11-BEJ407](https://doi.org/10.3150/11-BEJ407), [arXiv:1303.4871](https://arxiv.org/abs/1303.4871)). The arXiv version of 20 March 2013 is a reprint of the journal's text. The Japan Science and Technology Agency and several Japanese grants supported the work. It began in talks with a trading research team at BNP Paribas. QuantHouse provided the data. The authors name no code. Crossref lists no correction or retraction.

**Status.** **Used.** `papers/cdx-lead-credit-funds/` cites it for the form of the problem and for an estimator that needs no alignment of prices. Both citations hold. The review adds one follow-up, #4618.

**Read.** Read on 2026-12-28 by an AI agent, from the text of the arXiv PDF. It read Sections 1 to 3, 5 and 6 in full, and looked at the page with Table 1 and Figure 1 as an image. It skimmed the proofs in Section 4 and the Appendix, and did not check them. It knows the other figures only from their captions and the text.

## Summary

**Claim.** When one price follows another after a fixed delay, the delay can be estimated from trades at irregular and different times. The error is close to the largest gap between two trades.

**Method.**

- **Model.** Two prices move together once one of them is shifted in time by $\vartheta$. That shift is the *lead-lag parameter*. The prices are continuous, and the shift is constant over the sample.
- **Estimator.** For each trial shift, take every pair of intervals between trades, one from each market, that overlap after the shift. Multiply the two price moves, and add the products. This is the covariance estimator of Hayashi and Yoshida with a shift. The estimate is the trial shift at which the absolute sum is largest.
- **What it needs.** The two prices must be correlated at the true shift. The gaps between trades must shrink, and the grid of trial shifts must be finer than those gaps. Nobody has to put the prices on a common clock first.
- **Simulation.** Two correlated Brownian motions with a true shift of 0.1 on a period of length 1, 300 samples a setting.
- **Real data.** Trades of the DAX and Euro-Bund futures on 20 days of October 2010. The authors keep one trade in 20 to reduce the noise of single prices.

**Findings, as the source reports them.**

| Setting | Result |
| --- | --- |
| Theorem 1 | The error is almost as small as the largest gap between trades, if the shifted prices have a covariation that isn't zero |
| Proposition 2 | The scaled error has no limit distribution |
| Same times, grid holds the true shift, correlation 0.25 to 0.75 | Exact in 300 of 300 samples at each correlation |
| Same times, middle grid, correlation 0.25 | Nearest grid point in 152 of 300, and none of the listed ones in 137 |
| Different times, 300 trades each, correlation 0.75 | Exact in 106 of 300, and within 0.001 in 229 |
| DAX and Bund futures, 20 days | Estimates from −2.1 to −0.0 seconds, so the DAX future leads |

The 20 daily estimates have a mean of −0.79 seconds, which is our arithmetic.

## Where the claims go beyond the evidence

**It estimates a lead and doesn't test for one.** The introduction says that the authors "will content ourselves with detecting whether the lead-lag effect is present or not". The paper then gives no test, no standard error and no interval. Proposition 2 shows why the usual ones fail.

**It says nothing about unrelated prices.** Theorem 1 holds only where the covariation isn't zero. The authors do warn that with a very small correlation the largest sum "does not locate the true value". No simulation has a correlation of zero.

**A lead of a second is read off trades 20 seconds apart.** After the authors drop 19 trades in 20, the Bund trades 2,142 times a day on average. That is one trade each 24 seconds by our arithmetic, and the theorem's error is of the order of the largest gap. The sign is the same on all 20 days, which is good evidence of a direction. The size is much less certain, and the authors ask for care.

**The noise of single prices is outside the theory.** The model has none. The rule of one trade in 20 comes from a look at one day's plot.

**One shift for all.** The model has no part of the movement that is shared at the same moment. The authors say that adding one would be "more reasonable", and leave it for later. Most pairs of real markets have it.

**A slip in Table 1.** The last row, for the coarse grid with a correlation of 0.25, adds up to 200 samples and not to 300. The text doesn't say why.

## Use in this repo

The numbers in this section are ours. They come from short runs for this review, and they are diagnostics.

**With no relation, it still names a lead.** We repeated the design with trades at different times, 1,000 samples a row, and trial shifts from −0.5 to 0.5:

| Correlation | Within 0.001 of the true 0.1 | Middle 90% of the estimates |
| --- | --- | --- |
| 0 | 0.2% | −0.45 to 0.45 |
| 0.1 | 2.0% | −0.46 to 0.45 |
| 0.25 | 21.9% | −0.45 to 0.45 |
| 0.5 | 92.6% | 0.099 to 0.101 |
| 0.75 | 99.8% | 0.099 to 0.101 |

So with 300 trades a side, a correlation of 0.25 or less gives an estimate that is often noise. Nothing in the estimate itself shows this. Our error at 0.75 is smaller than in the source's Table 2, and we did not find the reason. Our code matches the definition of the estimator on random data.

**It removes the artefact that the CDX paper had to control for.** `lag_curve` in `scripts/cdx_lead_measures.py` puts both markets on a five-minute grid. A market that trades rarely then looks late. We simulated two markets that move at the same moment, with a correlation of 0.4 and 573 sessions. One has a price each minute, and the other trades at random:

| Mean gap between trades | Grid: busy market first, over same time | Grid: rare market first | Estimator: one minute either side, over zero |
| --- | --- | --- | --- |
| 1.35 minutes | 0.31 | 0.03 | 0.66 and 0.66 |
| 2.6 minutes | 0.64 | 0.03 | 0.81 and 0.82 |

The grid shows a false lead that grows with the gap. The estimator stays even on both sides and peaks at zero.

**On the real index, it peaks at zero and leans towards the funds.** We ran it on the paper's inputs, 573 sessions, with shifts of whole minutes up to 30. The peak is at zero for HYG, JNK and SPY, and in all of the 95% intervals from draws of whole sessions. One minute out, the two sides differ:

| Fund, without April 2025 | Fund one minute first, over zero | Index one minute first, over zero | 95% interval of the second less the first |
| --- | --- | --- | --- |
| HYG | 0.78 | 0.60 | −0.24 to −0.12 |
| JNK | 0.79 | 0.62 | −0.24 to −0.09 |
| SPY | 0.89 | 0.54 | −0.38 to −0.31 |

- **The control has no such lean.** It is the fund's own price at the times of the index's trades. Outside April 2025, its two sides differ by 0.03 or less, and in the other direction.
- **All sessions agree.** With April 2025 included, each fund's interval still lies below zero.
- **It fits the paper.** The paper found that a small part of the funds' lead remains after its control, and could not settle it. This run suggests that the lead is real and shorter than a minute or two.
- **A late clock could explain it.** If the reported time of an index trade is later than the moment its price was agreed, the index would look late. We can't check that.

**The published paper needs no change.** Its main tests need fixed windows that a trader can use, and this estimator doesn't give them. Nothing it says about the source or about its lag curve is wrong. A fund that leads the index by a minute gives us no trade either, because CDX tickers here can't be held.

**Use it for the next pair with irregular trades.** Prediction markets are the clear case: two venues can list the same event and trade at different times. The rules for such a study follow from the above:

- Compare the sum at a shift with the sum at the opposite shift, and draw whole days or events for the interval. The place of the peak alone is not evidence.
- Add a control that has no lead by construction.
- Report the correlation. Below about 0.25 with a few hundred trades, don't report a shift.
- Pool the days. On single days, the peak for HYG lay more than 10 minutes from zero on 14% of days outside April 2025.

**A later work doesn't fill the gap.** The abstract of Koike (2019) names a test for the absence of a lead. [Its review](maxima-wiener-functionals-lead-lag-test.md) finds that the null is no correlation at any shift. Two markets that move together with no lead are rejected too, so the rules above stand.

**No qualitative rule to test.** The paper has no judgement or forecast that a checklist or a scored probability would fit.

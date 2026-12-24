# FinRegimeBench: Evaluation Protocols Change Conclusions in Self-Supervised Market Regime Identification

**Citation.** Weijia Han and Lisha Qu (University of Washington). "FinRegimeBench: Evaluation Protocols Change Conclusions in Self-Supervised Market Regime Identification". [arXiv:2611.39172](https://arxiv.org/abs/2611.39172), version 1 of 29 November 2026, subjects cs.LG and q-fin.ST. Preprint, no venue given, and the DOI is pending. The paper gives no code repository. It says Appendix R lists its public data sources and licences: Binance for crypto and Yahoo Finance for the other prices. An AI use statement says generative AI tools helped with the software, the experiments, the statistical checks and the prose. The authors say they checked all of it. I saw no funding statement. The issue's title came from a digest, and it agrees with the arXiv record.

**Status.** **Planned.** The paper's protocol points go into the design of the regime study in #1532, before that study runs. The paper doesn't test a trading rule, so no code here depends on its numbers.

**Read.** Read on 2026-12-08 by a model, through a web-fetch subagent, from the arXiv abstract page and the HTML of version 1. I have the paper's own text for the abstract, Sections 1–6, Table 2, Table 4, the reproducibility and AI statements, and Appendices A–D. Appendix E came back verbatim only in part. Appendices F–R and Tables 25, 28 and 30 came back only as a summary, so no number here comes from them. I didn't see the figures, including the period heatmap (Figure 3) and the intervals (Figure 4), or the PDF.

## Summary

**Claim.** Self-supervised encoders trained on one asset class show modest gains over simple volatility and correlation features when they cluster another asset class into regimes. These gains depend on evaluation choices, and they "do not persist across the available periods".

**Method.**

- **Question.** Does a frozen encoder, trained on one asset class, cluster a second asset class into regimes better than raw features do? Six transfer directions among crypto, equities and FX.
- **Features.** One 30-number vector per day from the last 30 days. It holds cross-asset means of 5-day realised volatility, and the mean, spread and percentiles of pairwise return correlations.
- **Data.** 20 crypto pairs, 50 equities and 30 FX series. The primary evaluation is 2023–24. Training is 2019–22 for crypto and 2015–22 for equities and FX. Features are standardised with training statistics.
- **Encoders.** Six joint-embedding objectives on one residual MLP, plus TNC-, TS2Vec-, TS-TCC- and CoST-style models and a VAE. Each has 20 training seeds.
- **References.** Raw features, a source-fitted PCA, an untrained backbone, an HMM with 3 states, a statistical jump model, PELT and binary segmentation. The HMM and the jump model are fitted on the scored block itself.
- **Labels.** Proxy regimes: author-dated phases for crypto, VIX bands (below 15, 15–25, 25 or more) for equities, and realised-volatility quartiles fitted on training data for FX.
- **Metric.** The adjusted Rand index (ARI) of k-means clusters (k = 3) against the proxy labels. The main effect is an encoder's seed-mean ARI minus the raw features' seed-mean ARI, averaged over the six directions.
- **Statistics.** A one-sided Welch test per direction on 20 seeds, combined by Fisher's method with a dependence correction. Holm correction over the seven primary encoders, for each clustering selector. Circular block bootstrap, block length 60, 5,000 resamples.
- **Protocol variants.** The paper keeps or removes the boundary windows. It fits the label thresholds on training data or on the full sample. It uses a fixed k = 3, a grid chosen by an internal index, or a grid chosen by ARI against the labels. Equities and FX have four evaluation periods.

**Findings, as the paper reports them.** Primary setting: 2023–24, fixed k = 3 k-means, boundary windows removed. Raw features score a mean ARI of 0.070.

| Setting | Mean ARI | Effect against raw | Directions won | Where |
| --- | --- | --- | --- | --- |
| VICReg-TN | 0.092 | +0.022 | 4 of 6 | Table 2 |
| SimCLR+VC | 0.088 | +0.018 | 4 of 6 | Table 2 |
| TS2Vec-style (sensitivity row) | 0.082 | +0.012 | 4 of 6 | Table 2 |
| Barlow Twins | 0.046 | −0.024 | 2 of 6 | Table 2 |
| VAE | 0.051 | −0.019 | 2 of 6 | Table 2 |
| BYOL | 0.003 | −0.067 | 1 of 6 | Table 2 |
| VICReg-Hard | 0.004 | −0.066 | 0 of 6 | Table 2 |

Barlow Twins has a negative effect and a combined p below 0.001 after Holm. The paper explains this: the combined p "can be small because of a favourable direction even when the average effect is negative".

The paper also reports these effects of the protocol, in its own words:

- **Boundary windows.** "Positive average effects in the primary period appear only after this exclusion."
- **Periods.** "The positive primary-period effects do not persist across the available blocks." Several methods change sign between periods.
- **Selector.** "Label-aware selection generally produces more rejections." The clustering choice can also change the apparent gain "through movement in the raw baseline".
- **Label thresholds.** Fitting them on the full sample changes the scores more than the direction of the comparison.
- **Segment labels.** An earlier version numbered change-point segments modulo three, so "a recurring regime received a new label at every occurrence". The paper now maps segments to states with k-means, and keeps the old way as a sensitivity row.

The paper gives no checklist. Its Discussion says "Temporal replication is especially important for interpreting transfer", and asks for "matched extraction and information-access policies".

## Where the claims go beyond the evidence

**The labels are proxies.** Each target is scored against labels that the authors chose. Two of the three primary label sets come from the same prices as the features: VIX bands and volatility quartiles. A high ARI then partly measures how well a method recovers volatility, not a regime.

**The effects are small.** The best gain is 0.022 in ARI, on a base of 0.070. The paper says so: "some methods show modest average gains".

**Few regimes in the evaluation.** The summary of Table 25 gives crypto 2 regime episodes in the evaluation block, and an effective sample of 43. I have that table only as a summary. The authors state the point about crypto themselves.

**No random baseline.** In the parts I read, no method is scored against random labels or a chance ARI. The untrained backbone is the nearest control.

**The classical detectors see the scored block.** The HMM and the jump model are fitted on the evaluation block (Algorithm 1). The VAE picks its epoch by loss on evaluation windows, and the sequence models read the whole block. The authors separate these as a sensitivity group, which is to their credit.

**Seeds are not periods.** The tests use 20 training seeds as the sample. Seeds measure how stable the training is, not whether the effect holds in another market history. The authors say: "Inference for the cross-direction mean across market histories calls for further analysis."

**No code.** The paper names its data sources but gives no code link.

**Credit.** The authors report their own changes of protocol, and keep the earlier settings as sensitivity rows. They adjust for multiple tests within each selector. They state that the periods "are not exchangeable market samples", and that the equity panel is a convenience panel with survivorship effects.

## Use in this repo

**The bearing is on protocol, not on models.** The paper studies learned encoders scored by ARI. It doesn't test a regime model that drives a trade, or volatility targeting. It fits its HMM on the scored block, so it can't say whether the out-of-sample results in `hmm-vs-hsmm-regimes.md` survive. The issue's tag names those reviews. What carries over is how a regime result is evaluated.

**`conditions.py` already avoids the paper's worst leaks.** `open_familyoffice/evaluation/conditions.py` (#328) refits on an expanding window: the first fit at 252 rows (`FIRST`), then a refit every 63 (`REFIT`). It returns filtered probabilities only, never smoothed ones. Its number of conditions is fixed at 4 (`STATES`) before any run, so no selector chooses k from the results. Each of these matches the paper's advice on information access.

**Label order is the repo's form of the segment-label problem.** The paper found that a bad map from segments to states gave a recurring regime a new label each time. Here, each refit sorts its conditions by relative variance, so condition 0 should stay the calmest across refits. #2230 shows that the sort can still put a crisis day (2008-10-15, VIX 69) in the mixture's condition 1. A label is only as stable as its order rule.

**The #1532 study should adopt five of the paper's points.** The study (#1532) compares, for each strategy, A as it is, B gated on `regime(markov) <= 1`, C scaled by `calm(markov)` and D with a volatility target.

1. **Fix the primary protocol before the run, and keep sensitivity rows apart.** Record now the model, `FIRST`, `REFIT`, the factors (VIXCLS, T10Y2Y), the threshold of B and the target of D. Any other setting is a sensitivity row and a new trial in the ledger, never the headline.
2. **Replicate in time.** Report B − D and C − D in each calendar block, for example each decade since the first fit, as well as over the whole span. The paper's gains held in one period and not the others. A regime variant counts as better only if the gain is in most blocks.
3. **Report the average effect, not only a count of wins.** For each variant, give the mean and median of the difference from D across strategies, with a block-bootstrap interval. Give the count of strategies where B or C beats D beside it, never in place of it. The paper shows a small combined p with a negative mean.
4. **Use one fixed window for all variants, and state what it leaves out.** The paper's gains appeared only after boundary windows were removed. All four variants start at the first regime fit, as the plan in #1532 says. Report also the result with the first refit period dropped, as a sensitivity row, so that the warm-up can't drive the result.
5. **Check the labels themselves, apart from returns.** Report how the Markov and mixture labels agree (ARI), and how often a refit changes the order of conditions on the shared history. Fix any change of label order (#2230) before the study, or the regime variants are rerun as new trials.

The paper has no random baseline, and this repo should add one. For B, a gate open on the same share of days, at random dates, gives the null of the exposure cut alone. D already covers most of that, which is why #1532 asks B and C to beat D.

**Some points don't carry over.** ARI against proxy labels has no direct use here. The repo judges a regime by what it adds to a strategy's verdict, not by how it matches a label. A VIX-band label would also be circular, because VIXCLS is one of the factors.

**Follow-up.** A label-agreement diagnostic for `conditions.py`, which point 5 needs, is #2232.

# Temporal Validity as Meta-Science

**Citation.** Kevin Munger (Political Science, Penn State University, per Crossref, with no affiliation printed in the working paper). "Temporal Validity as Meta-Science." Working paper, 20 March 2023, 22 pages ([kevinmunger.com/pdfs/tv.pdf](https://kevinmunger.com/pdfs/tv.pdf)). Published as "Temporal validity as meta-science," *Research & Politics* 10(3), July–September 2023, article 20531680231187271, published online 25 September 2023, Gold Open Access (CC BY 4.0) ([doi.org/10.1177/20531680231187271](https://doi.org/10.1177/20531680231187271)). No code or data accompany the paper. Neither the working paper nor Crossref metadata lists funding or conflicts of interest.

**Status.** **Planned.** The paper gives conceptual grounding for treating strategy validity as time-decaying rather than permanent. It supports `#3046` (live invalidation playbook and continuous post-registration monitoring) and `docs/soundness.md` (§3), though it provides no estimator that code can implement directly.

**Read.** Read on 2026-12-28. A reading subagent downloaded the 22-page March 20, 2023 working paper and read every page verbatim. That covers Sections 1, 2, 2.1, 2.2, 3, and 4, all 12 footnotes, and all 66 references. The paper contains no figures, tables, or appendices. I verified pages 3 to 9 verbatim myself. The published *Research & Politics* full text on SAGE returned a Cloudflare challenge (HTTP 403). I verified only its Crossref and OpenAlex metadata and published abstract. The published abstract makes two minor wording edits and lists 65 references instead of 66.

## Summary

**Claim.** Empirical knowledge always comes from the past, whereas every target setting for prediction lies in the future. Because the world changes over time at some rate r, assumption-free ("agnostic") external validity to the future is impossible. Treating research as binary ("published or not") hides this continuous decay and misallocates scientific effort.

**Method.**

- **Conceptual argument.** Munger critiques the causal-empiricism paradigm (Samii 2016, Egami & Hartman 2022). He argues it over-invests in internal validity on the "training dataset" of the past and neglects temporal shift in the "test dataset" of the future.
- **Three sketches of knowledge decay r.** First is an informal accuracy drop: if a predictor gains 2% accuracy at time T and 1% at T + 1, then r = 1 (p. 3). Second is an expanding covariate space: X_{t<0} ⊆ X_{t>0}, where r is the minimum time lag until X_t ∪ X_{t+r} ≠ X_t (p. 7). Third is a temporal contextual exclusion restriction extending Egami & Hartman (2022): Y_i(D = d, M = m, c_t) = Y_i(D = d, M = m, c_{t+r}). That restriction holds only if every future moderator is already measured today (p. 9).
- **Case illustrations.** No new empirical analysis. Munger illustrates temporal shift with the Arab Spring and smartphones (pp. 7–9) and a hypothetical pair of 2014 and 2022 Facebook desistance experiments (pp. 14–15). He also cites published meta-analyses on site selection and external validity (Allcott 2015, Vivalt 2020, Paluck et al. 2018, Dehejia et al. 2021).
- **Meta-scientific reforms.** Reallocate effort from single-study internal validity toward meta-science and resource allocation. Drop binary publication and non-decaying citation norms, and abandon the word "replication." Match methods to r, using qualitative and descriptive work when r is high. Make explicit predictions about the future through expert forecasts, prediction surveys, and prediction markets. Study how researchers update priors empirically.

**Findings, as the source reports them.** The paper runs no experiments. Every number in the text is a toy example or comes from a cited study.

| Setting | Number | Value |
| --- | --- | --- |
| Toy ML predictor (p. 3) | accuracy gain at T, then T + 1 | 2%, then 1% (r = 1) |
| Allcott (2015), site selection (p. 11) | sample size and replications | 508,000 households, 10 sites |
| Allcott (2015), cited (p. 11) | extrapolation bias vs. SE | an order of magnitude larger |
| Vivalt (2020), development studies (p. 11) | published papers aggregated | 635 |
| Pettigrew & Tropp (2006) vs. Paluck et al. (2018) (fn. 11) | all studies vs. randomized field studies | >500 vs. 27 (0 with adults >25) |
| Dehejia et al. (2021), IPUMS fertility (p. 12) | country-years and aggregate sample | 142 country-years, 10 million |

## Where the claims go beyond the evidence

**Two definitions of r point in opposite directions.** On page 3, r is a loss of accuracy per period, so faster change means a larger r. On page 7, r is the minimum time lag until a new covariate appears, so faster change means a smaller r. Yet pages 8, 14, and 15 still call r "high" when change is fast. Section 2.1 (p. 9) then uses r as an arbitrary future horizon.

**A set-notation error in footnote 4.** Footnote 4 (p. 7) states that the novel covariate x_{ij} belongs to the intersection X_t ∩ X_{t+r}, meaning it already existed at time t. The intended set is the difference X_{t+r} \ X_t.

**No measurement protocol for r.** The paper argues that knowledge accumulation must outpace decay (p. 3) and that methods should match r (p. 14). It never estimates r in any domain, never defines how to measure accumulation against decay, and never specifies a statistical test for temporal shift.

**No concrete design for continuous validity.** Munger criticizes binary publication gates and non-decaying citations (pp. 1, 6), but proposes no concrete replacement. He does not specify versioned estimates, decay-weighted citations, proper scoring rules, or sequential updating rules. He cites prediction markets and forecasting platforms (p. 15) without mentioning proper scoring rules or calibration.

**Thin engagement with formal time-series and online methods.** The paper mentions time-series econometrics (p. 3) and DAGs (fn. 2) in passing, and skips concept drift, regime-switching models, and sequential testing. Its dismissal of implicit Bayesian updating across studies (p. 16) rests on an asserted personal prior rather than data.

**No finance or trading evidence.** The paper does not mention financial markets, backtesting, transaction costs, or return decay. Its only market reference is a brief citation to prediction markets (Arrow et al. 2008, p. 15).

**Credit.** Munger states plainly that the paper does not solve the problem of induction (p. 13) and claims no novel statistical method (p. 4). He concedes that his priors on r are "extremely diffuse" outside online behavior (p. 14), that temporal validity is a minor error source in slow-moving domains (pp. 5, 14), and that his call for empirical meta-science is a research agenda rather than finished evidence (p. 16).

## Use in this repo

**Conceptual grounding for out-of-sample and post-publication decay.** Munger's framing matches what the repo's financial literature already measures. Published stock predictors lose 26% of their return out of sample and 58% after publication (`docs/literature/post-publication-decay.md`). Rebuilt U.S. equity anomalies keep about half their Sharpe ratio after publication (`docs/literature/strategy-decay.md`). Across 285 registry rules with a source-date split, median Sharpe ratios fall by 0.14 to 0.32 after the source's date (`papers/strategy-families/README.md`). In finance, arbitrage and crowding add an adversarial decay channel on top of the exogenous world change Munger describes.

**Historical backtests share Dehejia et al.'s "counterfactual history" limit.** Munger notes (pp. 12–13) that out-of-sample tests on past data still use observed historical covariates and miss future regime shocks. Our harness splits backtests at the source's sample end or publication date (`open_familyoffice/evaluation/out_of_sample.py`, #1342) and checks look-ahead leakage (`docs/soundness.md` O10). Even so, a long historical backtest trades higher statistical power against higher temporal-decay risk. Only forward paper trading under "the veil of the future" (p. 6) tests temporal validity directly.

**Three-state verdict gates already sit beside continuous diagnostics.** `open_familyoffice/evaluation/verdict.py` (protocol version 18) uses a three-state gate (`rejected`, `candidate`, `paper trade`) to decide whether a strategy advances to paper trading. Unlike a binary journal acceptance, every record also stores continuous metrics: DSR, PSR, StepM p-value, monthly Sharpe gap p-value, PBO, and the post-source split. Keeping a clear gate for capital and compute allocation while reporting continuous scores avoids the "permanent validity" illusion Munger warns against.

**Continuous post-registration validity belongs in `#3046`, not in Munger's informal r.** Because Munger offers no estimator for r, code cannot implement his notation directly. Instead, `#3046` (live invalidation playbook) operationalizes continuous temporal validity for live units using formal sequential tests. Those tests are Wald's SPRT (`papers/paper-trading-length/README.md`, #32), live PSR break checks (`docs/soundness.md` P1), e-values (`#2921`), and Bayesian updating (`#3033`). They handle peeking properly, whereas naive repeated checks inflate false confirmations to 22.7%–38.2% (`papers/paper-trading-length/README.md`).

**Quarterly ticker renewal already matches Munger's high-r prescription.** For fast-changing settings where causal estimates go stale quickly, Munger recommends recurring descriptive and qualitative work ("What *is* Facebook? How has it changed over time?", p. 15). The repo's `research-ticker` skill (`.claude/skills/research-ticker/SKILL.md`, #1706) applies that exact pattern: each ticker report carries a UTC calendar quarter and expires for renewal when the quarter ends.

**A question for the maintainer.** Once `#3046` adds continuous live-invalidation monitoring for `live` strategies and portfolios, should `candidate` or `paper trade` strategies also carry a periodic re-validation cadence? That cadence would mirror quarterly renewal in `research-ticker`. Alternatively, are event-driven rejudging on protocol bumps and live SPRT monitoring enough? Keeping the three-state gate in `verdict.py` needs no `PROTOCOL_VERSION` change. Replacing the gate with a continuous score would.

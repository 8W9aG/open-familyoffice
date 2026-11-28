# Thinking, Fast and Slow

**Citation.** Daniel Kahneman (Princeton University). *Thinking, Fast and Slow*. Farrar, Straus and Giroux, 2011. The copy read is the Penguin ebook of 2012, ISBN 978-0-141-91892-1. A book for general readers on the psychology of judgement and choice. It covers the two systems of thought, heuristics and biases, overconfidence, prospect theory, and the experiencing and remembering selves. It reports the author's and others' experiments, without data or code.

**Status.** **Planned.** #12 is the verdict, #11 the selection tests, and #87 the harness. The book describes the errors of whoever designs and judges a backtest. It also gives remedies: base rates, regression toward them, formulas over holistic judgement, and the premortem. No code in the repo uses it yet.

**Read.** Read on 2026-11-28 from a copy of the book that the maintainer posted on #134, 533 pages. Two subagents read Parts I to IV in full with `pdftotext`, and skimmed Part V and the conclusions. Figures were seen only through their text, except one table checked on the page image. I checked four passages and two calculations, and checked the replication record of the claims the page relies on against the sources linked below. The copy is not in the repo.

## Summary

**Claim.** Fast, intuitive thinking (System 1) answers by substituting an easier question, and slow thinking (System 2) checks it lazily. So people neglect base rates, see patterns in noise and read regression to the mean as cause. They trust their own judgement in fields where it has no validity, and plan from the best case. They weigh losses about twice as heavily as gains.

**Method.** Argument from experiments, many of them the author's with Amos Tversky, and from field studies.

**Findings, as the source reports them, with their record since.**

| Claim | The book's evidence | Its record, as checked here |
| --- | --- | --- |
| Behavioural priming (ch. 4) | Bargh's slow walking, money priming and others, with "disbelief is not an option" | Failed. Kahneman wrote in 2017 that he had "placed too much faith in underpowered studies". |
| Ego depletion (ch. 3) | Self-control draws on a limited resource | Failed: a 23-lab replication found d = 0.04, with a 95% interval from −0.07 to 0.15 |
| The "hot hand" is an illusion (ch. 10) | Gilovich, Vallone & Tversky | Reversed: the original test was biased, and the corrected data show a hot hand |
| Formulas beat experts (ch. 21) | About 200 studies, about 60% for the formula, "no exception" | The direction holds. The meta-analysis the book cites found the formula clearly ahead in 33% to 47% of 136 studies, the clinician in 6% to 16% |
| Regression to the mean (ch. 17–18) | Flight instructors, *Sports Illustrated* | A statistical fact, not an experiment |
| Stock pickers' skill (ch. 20) | 25 advisers over 8 years: year-to-year rank correlation 0.01 | Unpublished, and has no interval. Not checked here |
| CFOs' forecasts (ch. 24) | 11,600 forecasts, correlation with outcomes "slightly less than zero", 67% outside 80% intervals | Not checked here |
| Loss aversion (ch. 26) | A ratio "usually in the range of 1.5 to 2.5" | Not checked here. Later work finds that it depends on context |
| Decision weights (ch. 29) | 1% weighted as 5.5, 2% as 8.1, 99% as 91.2 | A fitted curve from Tversky & Kahneman (1992), not a measure at each probability |

The book's base-rate arithmetic checks. A 3% base rate with a likelihood ratio of 4 gives 11%. The cab problem's answer is 41%.

## Where the claims go beyond the evidence

**Its own warning applies to it.** Chapter 10 warns that researchers run underpowered studies and trust small samples. Chapter 4 rests on such studies, and they failed. Critics found 11 of the 12 articles cited in chapter 4 had a replicability index below 50.

**Single, unpublished cases carry key claims.** The 0.01 correlation of advisers' ranks comes from about 25 people, with no interval. The book's account of the outside view is one curriculum project, whose outcome Kahneman calls "surely a fluke". The premortem's evidence is an anecdote from Davos.

**"No exception" overstates the case for formulas.** The book's own army interview found that a holistic rating, made after structured scoring, did as well as the formula.

**Errors in the text.**

- A correlation coefficient "varies between 0 and 1". It runs from −1 to 1.
- The wheel-of-fortune anchoring study gives estimates of 25% and 45% for anchors of 10 and 65, an anchoring index of 36%. A later chapter calls it 44%.
- The Gandhi anchor is 114 in one place and 144 in another.

**Credit.** Kahneman retracted chapter 4 in public. The book states its own limits: it calls the planning example a fluke and the premortem "not a panacea". It says expert intuition can be trusted where the environment is regular and feedback is fast.

## Use in this repo

**Shrink a selected backtest toward its base rate.** The book's rule for a prediction is to start from the base rate and move toward the evidence by the correlation between evidence and outcome. For the best of N backtests, the base rate is how such strategies do out of sample. Published anomalies lost 26% out of sample and 58% after publication (`docs/literature/post-publication-decay.md`). The correlation is the in-sample to out-of-sample one. For the Sharpe ratio in 888 strategies its R² was 0.02, so the correlation was about 0.14 (`docs/literature/all-that-glitters.md`). DSR (#11) does this with a formula, and the book explains why a judge won't do it by eye.

**Score with a set rubric, then judge.** The verdict (#12) should score each check independently and combine them by a set rule. Only then should it allow a human or agent judgement, with a set weight. An override is a "broken leg": rare, decisive, and recorded. This is the book's interview procedure.

**Run a premortem before a paper trade.** Before #12 promotes a strategy, its reviewer writes, in a few minutes, how it failed a year later. The book gives no evidence that this works, so the repo should record premortems and check them against what happened.

**Use the outside view for paper-trade length.** A forward test's length and its expected result should start from the record of similar strategies, not from the strategy's own story (#32).

**Ask whether the judging task has feedback.** Expert intuition is valid only in regular environments with fast feedback. Judging a strategy's backtest has neither, so the rubric should carry the weight.

**Don't build on retracted results.** A qualitative strategy that rests on priming, ego depletion or the hot-hand fallacy rests on results that failed. Loss aversion and probability weighting have firmer support, and the favourite–longshot review covers the second (`docs/literature/favourite-longshot-bias.md`).

**A question for the maintainer.** Should #12's verdict use a set scoring rubric, with any human or agent override recorded as a reason? And should a written premortem come before a strategy goes to paper trading?

**Sources for the replication record:** [Kahneman's 2017 comment](https://replicationindex.com/2017/02/02/reconstruction-of-a-train-wreck-how-priming-research-went-of-the-rails/comment-page-1/) on [Schimmack, Heene & Kesavan](https://replicationindex.com/2017/02/02/reconstruction-of-a-train-wreck-how-priming-research-went-of-the-rails/). [Hagger et al. (2016)](https://www.psychologicalscience.org/journals/perspectives/1745691616652873/). [Miller & Sanjurjo (2018)](https://econometricsociety.org/publications/econometrica/2018/11/01/surprised-hot-hand-fallacy-truth-law-small-numbers). [Grove et al. (2000)](https://experts.umn.edu/en/publications/clinical-versus-mechanical-prediction-a-meta-analysis/).

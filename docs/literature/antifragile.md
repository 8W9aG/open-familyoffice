# Antifragile: Things That Gain from Disorder

**Citation.** Nassim Nicholas Taleb. *Antifragile: Things That Gain from Disorder*. Random House, New York, 2012. ISBN 978-1-4000-6782-4, e-book ISBN 978-0-679-64527-6. An essay of 25 chapters in seven books, with a glossary, two appendices and notes. Its fragility test comes from Nassim N. Taleb (NYU-Poly) and Raphaël Douady (CNRS, Risk Data), "Mathematical Definition, Mapping, and Detection of (Anti)Fragility", [arXiv:1208.1189](https://arxiv.org/abs/1208.1189), first version, August 2012, 19 pages. The issue gives it as *Quantitative Finance* 13(11), 2013. Neither the arXiv page nor the preprint shows that reference, so this page cites the preprint, and the journal reference is unverified.

**Status.** **Planned.** The book's one idea that the harness could run is its fragility test. A stress, repeated a step smaller and a step larger, shows whether the harm accelerates. #448 would add that probe to the stress report. The barbell, optionality and the Lindy effect stay as background: the book gives no evidence for them in markets.

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, with a text layer. Two subagents read:

- **Reader 1:** chapter 7 (naive intervention), chapters 10–12 (Seneca's asymmetry, the barbell, Thales' option) and chapter 20 (time and fragility).
- **Reader 2:** chapters 18–19 (convexity and the fragility test) and Appendices I and II.

I read the Taleb–Douady preprint's heuristic section myself, from its arXiv PDF, and checked the quotes below against both texts.

The extraction lost Appendix II's equations and the book's figures. Not read: chapters 1–6, 8–9, 13–17 and 21–25, and the notes, which hold the book's own formal definition of fragility.

## Summary

**Claim.** Some things are harmed by shocks, some are not, and some gain from them. The difference is the shape of their response: harm that accelerates as the shock grows is fragility. Systems should be built, and risks taken, so that losses are bounded and gains are not.

**Method.** An essay that argues by stories, history and thought experiments. Appendix II and the Taleb–Douady preprint give the mathematics. Fragility is a negative sensitivity of the left tail, below a threshold, to the scale of a distribution.

**The ideas, as the sources state them.**

| Idea | The statement | Where |
| --- | --- | --- |
| Fragility | "If you double the exposure to something, do you more than double the harm it will cause? If so, then this is a situation of fragility." | Ch. 18 |
| The test | rerun a stress of −15% at "-10% and -20%". If the loss worsens more than it improves, the risk "increases in the tails" | Taleb–Douady, Example 1 |
| No model needed | "The method does not require a good model for risk measurement." | Ch. 19 |
| The barbell | "90 percent of your funds in boring cash" and "10 percent in very risky, maximally risky, securities" | Ch. 11 |
| Optionality | its edge "is in the larger payoff when you are right, which makes it unnecessary to be right too often" | Ch. 12 |
| Over-intervention | signal and noise are 1:1 over a year. Then "on a daily basis, the composition would change to 95 percent noise, 5 percent signal" | Ch. 7 |
| The Lindy effect | "the longer a technology lives, the longer it can be expected to live" | Ch. 20 |

## Where the claims go beyond the evidence

**The test's worked examples are made up.** Traffic, a deficit at ±1% unemployment, and a die illustrate the heuristic. The preprint says the heuristic "outperforms all other commonly used measures of risk", and that CVaR is "totally ineffective". It shows no comparison of either.

**The test needs a revaluation.** To probe a strategy at a larger shock, something must say what it would have lost there: a model, or a rerun. Appendix II's formal version starts "Assume we have the right model (which is a very generous assumption)". And the estimate fails where it matters most: "If the probability gets close to 1/ sample size, the error explodes."

**A small probe can mislead.** "Local antifragility, global fragility." A step that is too small may miss a curve that bends further out.

**The barbell has no test.** The 90/10 rule is offered as "an idea of insurance of survival", not as a strategy with returns. No comparison with mean–variance or 1/N appears in the chapters read.

**The noise percentages are an assumption.** The 1:1 yearly split is assumed. The daily 95% follows from signal growing with time and noise with its square root. The hourly figure is only roughly consistent with that.

**Lindy is asserted for strategies by no one.** The book applies it to technologies, books and ideas. It calls it "a noisy estimator that should work on average, not in every case", and says it "does not need to be tested explicitly". Trading strategies aren't mentioned.

**Credit.** The fragility test is simple, model-light and falsifiable: a stress that worsens faster than it grows is a warning that anyone can compute. The author states the limits above himself.

## Use in this repo

**The fragility probe fits the stress report.** `stress.py` already runs each strategy through the crises it reaches (`stress.crises`, #219). The Taleb–Douady test adds a second difference: rerun each crisis with its moves scaled down and up, and see whether the loss accelerates. A backtest can rerun itself on scaled prices, so no model is needed. #448 asks for that metric, beside drawdown and CVaR, reported but not judged. It is the repo's answer to "the stress test passed, but at what size?".

**Convex or concave should be visible.** The book's distinction between long and short optionality is a property of a strategy's payoff. A short-volatility strategy earns small gains often and loses rarely and big, as in `fooled-by-randomness.md`. The probe of #448 would mark it concave. PSR, DSR and the minimum track record length already penalise the negative skew that such a strategy shows (`metrics.py`).

**Over-intervention is costs and trials.** Trading too often pays the spread and fees each time, which the cost model charges by venue (`costs.py`, #9). Retuning too often is a search, which the ledger counts (`trials.py`, #7). The book's noise-by-frequency figures are the same arithmetic as *Fooled by Randomness*'s dentist. They argue for judging a paper trade at long intervals (#32).

**The barbell is a portfolio to test, not to adopt.** A strategy could hold 90% in bills and 10% in a convex bet. The harness would judge it like any other: costs, its benchmarks and the verdict. Its claim is about ruin, so #445's alternative paths would be the fitting report. 1/N stays the default benchmark (#25).

**Lindy for strategies runs against the evidence.** Published anomalies lose about a quarter of their returns out of sample and more after publication (`post-publication-decay.md`, `strategy-decay.md`). That is decay, not Lindy. A strategy that others can copy is perishable in the book's own sense. Its age is no reason to trust it more.

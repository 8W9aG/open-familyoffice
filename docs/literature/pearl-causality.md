# Causality, through Pearl's Overview

**Citation.** The book: Judea Pearl. *Causality: Models, Reasoning, and Inference*, 2nd edition. Cambridge University Press, 2009. It is closed, and this page didn't read it. The source read: Judea Pearl (Computer Science Department, University of California, Los Angeles). "Causal inference in statistics: An overview". *Statistics Surveys* 3, 2009, pp. 96–146. [doi.org/10.1214/09-SS057](https://doi.org/10.1214/09-SS057). Open access, as UCLA technical report [R-350](https://ftp.cs.ucla.edu/pub/stat_ser/r350.pdf), September 2009. Its first footnote says that "Portions of this paper are based on my book Causality (Pearl, 2000, 2nd edition 2009)". An ONR grant supported it. No licence statement appears in the text.

**Status.** **Planned.** The dependency graph (#187) needs to say what an edge means and when an effect can be estimated. This is the theory for that. No code in the repo uses it.

**Read.** Read on 2026-11-28. The book and the issue's fallback, the *Primer* (Wiley, 2016), are both closed, so this page reads Pearl's own survey of the book's core. I extracted its text from the PDF, and a subagent read all 51 pages, with the footnotes and references. The formulas came through garbled and were rebuilt from context, and the figures survived only as node labels. I checked the quotes below against the text. The book's chapters on causal discovery and on time aren't covered by the survey, so this page can't speak for them.

## Summary

**Claim.** Causal and statistical concepts "do not mix". A causal claim can't come from data alone: "behind every causal conclusion there must lie some causal assumption that is not testable in observational studies." A structural causal model states those assumptions as a graph, and then says which effects can be estimated from data and how.

**Method.**

- **The model.** Each variable is a function of its parents and of a background factor. "Causal assumptions are encoded not in the links but, rather, in the missing links." An arrow allows an effect, and a missing arrow claims there is none.
- **d-separation.** A set S blocks a path if the path holds a non-collider in S. It also blocks it if the path holds a collider that isn't in S and has no descendant in S. Two variables that S separates are independent given S. These independences are the part of a model that data can test.
- **The do-operator.** $do(x)$ "simulates physical interventions by deleting certain functions from the model, replacing them by a constant X = x". $P(y \mid do(x))$, the effect of setting $x$, differs from $P(y \mid x)$, what $x$ predicts.
- **The back-door criterion.** A set S is enough to adjust for if two things hold. "No element of S is a descendant of X", and S blocks every path into X from behind. Then $P(y \mid do(x)) = \sum_s P(y \mid x, s) P(s)$.
- **Effects through a mediator.** When the treatment's effect runs through a measured variable, the effect can be found even with a hidden common cause. This is the "front-door" estimand, though the survey doesn't use the name.
- **Instruments and bounds.** An instrument affects the outcome only through the treatment, and is independent of the hidden causes. Without further assumptions, an effect isn't identified, and bounds are "a range of possible values … that cannot be improved with increasing sample size."
- **Counterfactuals and mediation.** Direct and indirect effects are defined, with a "Mediation Formula" for the indirect one.

**Findings, as the source reports them.** A theory, so the findings are results, not numbers.

| Setting | Result |
| --- | --- |
| A Markovian model: acyclic, with independent background factors | every causal effect is identifiable |
| Adjusting for more pre-treatment covariates | can raise bias, so "should be approached with great caution" |
| A variable related to both treatment and outcome | may need to be left out of the adjustment |
| Propensity-score matching | "merely efficient estimators" of the adjustment, with no protection if the set is wrong |
| An instrument with non-compliance, with no further assumptions | no point estimate, only bounds |

## Where the claims go beyond the evidence

**The survey is a polemic as well as a review.** Pearl argues that the potential-outcome framework is "subsumed by the structural theory". He adds that its assumption of ignorability "cannot be comprehended or ascertained by ordinary mortals." Those are his views in a long debate, and its other side isn't presented.

**Little on discovery and nothing on cycles.** One footnote covers causal discovery: it rests on "faithfulness". The survey's main result needs a graph that "is acyclic". Time enters only as treatments in sequence. So the survey doesn't say what data alone can find, or how feedback is handled. Those are the questions #187 most needs answered.

**The assumptions carry the conclusion.** The method makes the assumptions explicit, but it doesn't supply them. A graph drawn wrongly gives a wrong effect, with all the authority of the formulas. The testable implications are partial: "each causal assumption in isolation cannot be tested".

**Inconsistencies.** The definition of identifiability prints "P(M1) = P(M1)" where it means M2. A covariate that raises bias is placed in "Fig. 3" in one paragraph and "Fig. 4" in a footnote. The list of sets that suffice for adjustment leaves out {Z2, Z3}, and then names it later.

**Credit.** Pearl states the "golden rule" that every causal conclusion rests on an untested assumption. He separates what data can test from what they can't. He gives a rule, the back-door criterion, that settles which variables to adjust for.

## Use in this repo

**What an edge in #187 must mean.** An edge drawn from predictive importance (`economic-causality.md`) or from a Granger test (`time-series-analysis.md`) says that A helps predict B: a statement about $P(b \mid a)$. A causal edge says what happens to B if A is set: $P(b \mid do(a))$. #187 should keep the two kinds apart, as `economic-causality.md` already asks. In Pearl's terms, the absent edges are the claims, so the graph should record which edges were tested and found absent.

**Seeing and doing in the project.** Most of the project's questions are about prediction: does a feature forecast a return? Some are about interventions: what a rate rise, a tariff or an export control does to prices. Only the second kind needs the do-operator. A strategy that trades on a prediction needs no causal claim. A thesis that says "this drives that" does, and the verdict (#12) shouldn't let a strategy claim a cause that the evidence doesn't support.

**The common drivers, and what not to adjust for.** Rates, the dollar and risk appetite drive many series at once. They are confounders, and an edge between two series needs them blocked. Two warnings from the survey:

- **Don't adjust for a collider.** Conditioning on a common effect of two series creates a link between them. A filter on "risk-off days", defined by moves in both series, is that mistake.
- **Don't adjust for a mediator.** If the dollar moves commodities through the rate differential, adjusting for the differential hides the effect.

So the graph's adjustment set must come from a stated graph, by the back-door criterion, not from "as many as possible".

**Scheduled releases as natural experiments.** A data release or a central-bank decision is a dated shock, and its surprise against the consensus is close to random. That makes it a candidate instrument: it moves the series it surprises, and should affect others only through that series. `event-studies.md` and `good-economics-hard-times.md` give the method. The instrument's conditions can't be tested in full, so each use states them.

**Discovery: PCMCI and VAR-LiNGAM fill the gap.** The survey says almost nothing on learning a graph from data. PCMCI (`pcmci.md`) learns a time-lagged graph under faithfulness and causal sufficiency. VAR-LiNGAM (`var-lingam.md`) orders effects within a period from non-Gaussian shocks. Each rests on its own assumptions, which are Pearl's untested causal premises in another form. #187 should state each method's assumptions beside its edges.

**Feedback through time.** Pearl's graphs are acyclic, and markets have feedback. A graph indexed by time, with each series at each lag as its own node, turns a loop into a chain. A today affects B tomorrow, which affects A the day after. That is how PCMCI works. What is lost is feedback within one period, such as prices that move each other on the same day. PCMCI+ and VAR-LiNGAM address that, each with its own assumptions.

**#187 is no longer blocked by this review.** The theory for an edge, an intervention and an adjustment is now on a page. The book itself remains unread. If the maintainer adds it, its chapters on discovery (chapter 2) and on time can extend this page.

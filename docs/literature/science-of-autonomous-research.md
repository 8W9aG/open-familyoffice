# On the science of autonomous research and discovery I

**Citation.** Tianze Jiang (Meta Superintelligence Labs, Princeton University), Dayal Kalra, Dhruva Karkada, Ethan Lake, Noam Levi, Boris Shigida, Sanae Lotfi and Andrey Gromov (Meta Superintelligence Labs). "On the science of autonomous research and discovery I". Preprint, [arXiv:2612.15488](https://arxiv.org/abs/2612.15488) (`v1`, `cs.AI`, 9 December 2026, 124 pages). No venue given. The title page gives 10 December 2026. I found no link to code or data, and no funding statement. Jiang did the work as an intern at Meta.

**Status.** **Planned.** #2089 would report how different our strategies are from each other, and this paper says what to compare that with. #1840 would draw how new each idea must be. The paper's advice on how to climb a score faster does not transfer. Our score is noisy, and each look at it has a cost.

**Read.** Read on 20 December 2026. A model, Claude, read the PDF's text layer (`pdftotext -layout`) and wrote this page. It has these parts in the source's own words: Sections 1 to 5, and Appendices B.3, B.4, C.1.1 and E.1. It has only parts of Appendices A, C.1.2, C.5 to C.8 and F.1. It did not read Appendices B.1, B.2, C.2 to C.4, D and G, except for lines that a search found. It saw Figures 6 and 27 as images, and no others.

## Summary

**Claim.** An agent that improves its own work beats the same number of fresh attempts, but only over a range of compute. More agents buy speed. In the theoretical model they never save compute against one well-tuned agent.

**Method.**

- **Theory.** The NK model gives each string of N bits a reward. K sets how rugged the landscape is. A walker flips one bit at a time. It accepts a worse result with a probability that a temperature sets.
- **Experiments.** A program gets a score in each of eight tasks. They are bin packing, circle packing, matrix multiplication, function minimization, loop lines, competitive programming, network pruning and protein design. None is about finance.
- **Models.** Muse Spark 1.3, GPT-6 Luna, Claude Opus 5.5 and Claude Sonnet 5.5, at several levels of effort. Not every model ran on every task.
- **Harness.** The *Metropolis* harness shows the model its current program and score, and asks for the next one. The baseline sends the same prompt afresh each time (IID sampling).
- **Two prompts.** The *Direct* prompt states the task. The *Diversity* prompt also names the model's favourite solution and forbids it.
- **Measures.** Best reward against compute, and the compute that each method needs for the same reward. Two distances between programs: one from descriptions of the code, and one from what the programs do.
- **Repeats.** Most tasks use 32 runs for each setting of up to 1,024 steps. Competitive programming uses 8. Intervals are bootstraps over runs, or one standard error.

**Findings, as the source reports them.**

Teams of independent agents, at the highest target, against one agent:

| Setting | Agents | Speedup | Compute used |
| --- | --- | --- | --- |
| Theory, K = 4 (smooth) | 256 | 5.4 times | 48 times |
| Theory, K = 64 (rugged) | 256 | 40 times | 6.3 times |
| Bin packing | 32 | 38 times | 0.84 times |
| Circle packing | 32 | 48 times | 0.67 times |
| Function minimization | 32 | 70 times | 0.45 times |
| Network pruning | 32 | 7.5 times | 4.3 times |
| Matrix multiplication | 32 | not given | 2.6 times |

One agent, and the two prompts:

| Setting | Measure | Value |
| --- | --- | --- |
| Network pruning | Fresh attempts needed for the harness's reward | about 160 times as many |
| Protein design | Gain of the harness over fresh attempts | none in most settings |
| Bin packing, Claude Opus 5.5, Direct prompt | Share of programs in the main family | 91% |
| The same, Diversity prompt | Share in that family | 10% |
| The same, Diversity prompt | Share in the new main family | 80% |
| Codeforces 2239F, Muse Spark 1.3, plain prompt | Mean best reward after 1,024 answers | 0.17 |
| The same, one habit forbidden | Mean best reward after 1,024 answers | 0.78 |
| The same, Metropolis harness | Gain in mean best reward over the plain prompt | 1.42 to 1.69 |
| Bin packing on one fixed stream (Figure 27) | Effect of more steps | the gap between training and test grows, and so does the code |

## Where the claims go beyond the evidence

**"Teams don't save compute" holds in the theory, not in most of the experiments.** The paper says that its theoretical result "largely transfers". But 32 agents used less compute than one agent in three of the five tasks tested: 0.84, 0.67 and 0.45 times. The paper explains this: some single runs get stuck, so the fastest of several runs saves more than the others cost. It also says that the intervals are wide. The takeaway still tells readers not to expect a saving.

**The largest teams rest on few runs.** The note to Figure 15 gives 32 walkers at each temperature. A team of 32 therefore uses as many walkers as there are. Each curve also takes the best temperature at each team size and time, from the same runs. The paper's bootstrap chooses the temperature again for Figure 15 only, as far as the text says.

**Forbidding the favourite idea has mixed results.** The paper's summary names two tasks, matrix multiplication and circle packing, where it matched the step-by-step harness. In protein design it gave 6 to 10 times as many distinct sequences with Muse Spark 1.3, and no better best result. In function minimization it helped "at most early on". On the two Codeforces problems it helped a lot, and still ended below the harness. A wider spread of ideas is not a better best idea.

**"Generic prompts don't work" has no numbers in the parts I read.** The text says that asking for diverse solutions "does not work". I found no table or figure for that comparison.

**The overfitting test is one setting.** Figure 27 uses one task, one model at low effort and one temperature. The text calls overfitting with fresh streams "impossible", which is too strong. The best of many noisy scores is still lucky, even when each score uses new data.

**Two statements disagree.** Section 1.2 calls network pruning the task where step-by-step work "helps most", at about 160 times. Appendix C.8 reports more than 1,024 times on one Codeforces problem.

**"Communication collapses diversity" is a citation.** The paper's own tests of agents that communicate are "initial examples" in an appendix.

**Credit.** The authors state the main limit for us: they study a regime where "each evaluation is basically free and very fast". They list where the theory fails, and give an appendix to a case that did not work. They compare with the stronger baseline, and report curves rather than one budget.

## Use in this repo

**How strong is the evidence?** This answers the issue's fifth point.

| Claim | Theory | Experiments |
| --- | --- | --- |
| Teams buy speed | Yes | Five tasks, one model each |
| Teams never save compute | Yes, at the best temperature | Two of five tasks |
| Step-by-step work beats fresh attempts, over a range | Yes | Most tasks. Not protein design, nor circle packing with Muse Spark 1.3 |
| Forbid the favourite idea | Not in the model | Helps in some tasks, not in others |
| A fixed test is overfitted | Not studied | One task, one model |

**Our agents don't keep having the same idea, except in two markets.** I measured this from the committed records at `db0414ed`, with no new backtest. The sample is the 794 strategies with at least 104 weeks of returns, in 373 families. Each return is net of costs, less bills, and summed by week. The two measures are the correlation of each pair of strategies from different families, and each strategy's closest match in another family.

| Market | Strategies | Families | Median correlation | Closest match at 0.8 or more | At 0.95 or more |
| --- | --- | --- | --- | --- | --- |
| Crypto | 108 | 49 | 0.49 | 55% | 12% |
| Equities | 105 | 46 | 0.34 | 50% | 11% |
| Commodities | 80 | 42 | 0.10 | 21% | 2% |
| Bonds | 82 | 39 | 0.08 | 11% | 0% |
| FX | 84 | 47 | 0.00 | 7% | 0% |
| Futures | 110 | 60 | 0.02 | 3% | 0% |
| Prediction markets | 85 | 43 | 0.00 | 2% | 0% |
| Sports betting | 101 | 50 | 0.00 | 0% | 0% |

- **Much of it is the market, not the idea.** Crypto and equity strategies are mostly long, so they share the market's moves. Less each strategy's benchmark, the medians fall to 0.29 and 0.04. The shares at 0.8 or more fall to 42% and 22%.
- **Crypto is the weak spot.** Few coins are allowed, so rules have little to differ on. The word trend, momentum or a near synonym is in the name or description of 22 of its 50 explore strategies. In each other market it is at most 26%.
- **The whole registry is less varied than its size.** I took one strategy from each family with full data over 260 weeks, which gives 292. Their effective rank, from the entropy of the correlation matrix's eigenvalues, is 72. Independent noise of the same shape gives 166, so 292 is the wrong yardstick.
- **Limits.** Returns show what a rule did, not why. Two different ideas can earn the same return, and bets on rare events correlate little whatever the idea. The paper's other distance, from descriptions, needs a language model and an embedding model. Its own noise there was about a third of the distance between unrelated programs.

I added this to #2089, with the noise baseline and the split by market. No new issue is needed.

**The draw already does part of the steering.** `draw.py` sets the market and horizon, and puts the least used tickers and datasets first. So it steers what a rule reads, but not what kind of rule it is. The paper suggests one more step: name the most common kinds of rule in the drawn market, and rule them out.

- **The case for it is weak in most markets**, where families already differ. It is better in crypto.
- **More variety is not more edge.** Protein design shows that in the paper, and `autoalphabench.md` shows quality falling as diversity rises.
- **It fits inside #1840.** An `original` draw could carry the list. The list should be drawn at random for some of those draws, so that its effect can be measured. I added this to #1840.

**A revision climbs a fixed test.** This is the case in Appendix C.1.1. In Figure 27, the gap between training and test grows with the steps. As I read the plot, the test score gains little after about 32 steps. Our families are shorter: 222 of 381 have one member, and the largest has 35. Three things follow:

- **It supports a charge for each try, not a number for the limit.** The paper has no noise like ours, and no result at which revisions should stop. The family's trial count in the deflated Sharpe ratio already makes each revision harder to pass.
- **Its cure is not open to us.** The paper draws new data for each score. We have one history. A holdout is fresh once, and the next revision has seen it. Only paper trading gives new data, and it is slow.
- **The split at the source's date does not help a revision.** `out_of_sample.py` reports the window after the source (#1342). But an agent that revises has read the earlier result, which includes that window.
- **Longer rules are a warning sign.** In the paper, overfitted programs grew. #2089 could report a rule's size by its place in the family, which costs nothing.

**Parallel agents buy us speed, and each one adds trials.** Our agents are close to the paper's independent teams. They share results through the registry, and a recent claim halves the weight of its market and horizon. Nothing here argues for agents that talk to each other more. The paper counts only compute, but for us each extra try also raises the chance of a lucky pass. Our deflated Sharpe ratio counts a family's trials, not the project's. #877 covers that.

**Making the judgement testable.** The paper's qualitative step is the choice of the next idea. A checklist fits it: does the idea use a kind of rule that is already common in its market? The registry has the data, because each rule is a spec. What stays untestable is whether a new idea is also a good one before its backtest.

**Questions for the maintainer.**

1. Should a revise draw skip a family that already has many members? `draw.py` chooses among all units that fit, so a large family is drawn more often.
2. Should some `original` draws in #1840 name the common kinds of rule and forbid them?

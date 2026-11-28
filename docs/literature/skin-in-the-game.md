# Skin in the Game: Hidden Asymmetries in Daily Life

**Citation.** Nassim Nicholas Taleb. *Skin in the Game: Hidden Asymmetries in Daily Life*. Random House, New York, 2018. ISBN 9780425284629, e-book ISBN 9780425284636. An essay of 19 chapters in eight books, with a glossary, a technical appendix and notes. The issue asks to read it with Ole Peters, "The ergodicity problem in economics", *Nature Physics* 15, 1216–1221 (2019), [DOI 10.1038/s41567-019-0732-0](https://doi.org/10.1038/s41567-019-0732-0). Nature's page asked for a sign-in, and a search found no open copy. So that paper wasn't read, and this page relies on the book's own account of it.

**Status.** **Planned.** The book's ergodicity argument says that one account earns the time average, not the average across accounts. The repo's metrics have no time-average growth rate, so #451 would add the mean log return with its error. Ruin, the book's other point, is what #445's resampled paths would report.

**Read.** Read on 2026-11-28 from a PDF of the book that the maintainer supplied, with a text layer.

- **Me:** chapter 19 ("The Logic of Risk Taking") in full, the end of chapter 18, and the passage that defines the Bob Rubin trade.
- **A subagent:** the prologue (Book 1), chapters 3–4 (up to "Finding Hidden Vulnerabilities") and chapter 8 ("An Expert Called Lindy").

I checked the quotes below against the text. Not read: chapters 1–2, 5–7, 9–17, the rest of chapter 18, the glossary, the technical appendix and the notes.

## Summary

**Claim.** Those who make decisions should bear their costs. Systems where they don't build up hidden risks until they blow up. And for anyone exposed to ruin, the average across many people says nothing about what one person earns through time.

**Method.** An essay, argued by stories, maxims and thought experiments. Its technical claims point to the author's other work and to Peters and Gell-Mann.

**The arguments, as the book states them.**

| Argument | The statement | Where |
| --- | --- | --- |
| Ensemble and time | 100 people at a casino once, against one person 100 times. "The probabilities of success from a collection of people do not apply to" the one | Ch. 19 |
| The market's return | "no individual can get the same returns as the market unless he has infinite pockets and no uncle points" | Ch. 19 |
| Ruin | "if there is a possibility of ruin, cost-benefit analyses are no longer possible" | Ch. 19 |
| Repeated small risks | "the probability of ruin approaches 1 as the number of exposures to individually small risks" increases | Ch. 19 |
| Sizing | "agents increase their risks as they are winning, but contract after losses" | Ch. 19 |
| The Bob Rubin trade | "when these people make money, they keep the profits". When they lose, "someone else bears the costs" | Prologue |
| Advice | "Avoid taking advice from someone who gives advice for a living, unless there is a penalty for their advice." | Prologue |
| A stake as evidence | "The most convincing statements are those in which one stands to lose" | Ch. 8 |

## Where the claims go beyond the evidence

**The claims about economics are larger than the argument.** The book says that "just about everything in social science having to do with probability is flawed", on the strength of one thought experiment. Kelly, Thorp and Shannon, whom it credits, are themselves the mainstream treatment of log growth in finance. Peters' work drew published replies from economists, which this page didn't read.

**"Ruin is certain" needs a ruin that can't be shrunk.** Repeated exposure to a fixed small chance of ruin ends in ruin. But a strategy that cuts its size after losses, as the book itself recommends, doesn't face the same chance each time.

**A stake shows commitment, not skill.** The book's own fool "takes risks he doesn't understand, mistaking his own past luck for skills". A proposer's stake filters out cheap talk. It doesn't show an edge, and "we may not know beforehand if an action is foolish".

**Evidence is mostly anecdote.** The numbers are illustrations, such as the 1% of gamblers who go bust and the yearly bonus against a blowup every "say, ten years". The cited studies are few: zero-intelligence traders, and a replication rate of 39 in 100. Lindy is supported by theatre folklore and a formal paper that isn't shown.

**Credit.** The casino example is a clear statement of a real point, and it is the one that the Kelly criterion formalises. The author limits the book's scope himself: don't apply skin in the game "to everything in sight", particularly when the consequences are contained.

## Use in this repo

**The growth rate is the metric one account earns.** The verdict judges a strategy's Sharpe ratio and alpha, and the metrics add Sortino, drawdown and CVaR (`metrics.py`, #8). None is the time-average growth rate, the mean of log(1 + r), which is what compounds and what Kelly sizing maximises (`kelly-criterion.md`). A return series that alternates +50% and −40% has an arithmetic mean of +5% and a growth rate of about −5.3%. #451 would report the growth rate with its error, beside the mean. RQ3 (#30) may use it for capital efficiency.

**Ruin must be visible, not averaged.** A backtest is one path. #445 would report the share of resampled paths that end in ruin, and the 5% worst drawdown. The stress report already gives leverage (`stress.leverage`, #219), and LTCM shows how leverage turns a small loss into ruin (`when-genius-failed.md`). Making ruin a hard fail in the verdict would change the decision rule, so it would be the maintainer's decision.

**The agents that propose strategies have no skin in the game.** An AI agent or a person who proposes a strategy here doesn't bear its losses. The repo answers that with what the book asks of advice: a penalty for being wrong. Every variant tried is counted (`trials.py`, #7), the verdict deflates for the count (`verdict.py`), and a strategy must survive a paper trade before it is trusted. A proposer's confidence counts for nothing. That is right by the book's own caveat that a stake shows commitment, not skill.

**Fees that reward hidden tails.** The Bob Rubin trade is a fee that pays on steady gains and passes on rare losses. A fund's record with such a fee looks like a short-volatility strategy: high Sharpe and negative skew. PSR, DSR and the minimum track record length already penalise that shape (`metrics.py`). #448's fragility probe would show it in a crisis.

**Lindy, again.** The book's Lindy is for nonperishable things, and needs exposure to harm. A published anomaly is perishable, because others can trade it away (`post-publication-decay.md`). The review of *Antifragile* reaches the same view (`antifragile.md`).

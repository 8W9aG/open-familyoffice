# Grounding Beats Evolution: Literature-Grounded LLM Agents for Alpha Factor Research

**Citation.** Luca Würker (Department of Mathematics, Imperial College London). "Grounding Beats Evolution: An Ablation Study of Literature-Grounded LLM Agents for Alpha Factor Research". Preprint, [arXiv:2612.25399](https://arxiv.org/abs/2612.25399) (`v1`, `cs.AI`, 18 pages). No venue given. The code is at [lucawuerker/alpha-factor-agents](https://github.com/lucawuerker/alpha-factor-agents) (MIT, tag `v0.1.0`).

The paper condenses the author's MSc thesis, which is in the repository. Tom Hadfield supervised it. The paper states no funding. The thesis says that parts of the agents' prompts came from Claude Opus 4.6.

The dates disagree. The identifier's prefix means December 2026, but arXiv gives 2 September 2026 for `v1`, and the title page says August 2026.

**Status.** **Planned.** #1840 would draw at random how new each idea must be. That is a cleaner test of grounding than this paper's, and the paper says what to measure. The paper's own evidence for grounding has a hindsight problem that it doesn't mention.

**Read.** Read on 19 December 2026. I have the whole paper in its own words, from the PDF's text layer (`pdftotext -layout`). A web-fetch subagent read the HTML version and the README apart from me, and its numbers agree with mine. I did not see the three figures as images. I read only parts of the thesis: the date gate, the deflation, the contamination probe and the results. I also read the released code, run plans and frozen graph where a claim rests on them. I did not run the code.

## Summary

**Claim.** Agents that take their ideas from a map of the literature build better collections of signals than agents that work from the model's memory. Once ideas are grounded, twenty generations of evolution add little, and an adversarial review adds nothing.

**Method.**

- **Task.** Forecast the return over the next 6 trading days for Nasdaq-100 members, on daily bars from January 2010 to July 2026. The panel holds 232 names, each only while it was in the index. The vendor is Financial Modeling Prep. The agents see 55 fields, with fundamentals stamped at their filing dates.
- **Score.** The information coefficient (IC) is a Pearson correlation between signal and return over time, for each stock, averaged across stocks. A fixed program scores each candidate. No model grades its own idea.
- **Grounding.** Claude Haiku 4.5 read 1,723 arXiv papers and extracted 2,296 mechanisms: short causal stories for a return pattern. A graph joins papers, mechanisms, data fields and existing signals. A *gap* is a documented mechanism that no signal uses and that the data can test. Each group of agents receives a brief on a thinly covered part of the graph and its gaps. It also receives the four most similar papers.
- **Arms.** Nine configurations switch grounding, evolution and review on and off. GPT-5.6 Terra is the model in all of them except the genetic-programming arm, which has no model. The benchmark is the 101 formulaic alphas of Kakushadze (2016).
- **Walk-forward record.** Evolution first sees data up to July 2021, in steps. Then it scores its collection on the next 126 trading days before it sees them, ten times, up to July 2026. A Lasso that combines the signals is refitted before each block. Its mean IC over the ten blocks is the main measure.
- **Correction for the search.** Each candidate with a completed evaluation counts as a trial. The deflated IC subtracts a luck term, √(2 ln(2N))·σ, where N is the trials and σ the record's standard error. The correction applies to the collection's record, not to each candidate.

**Findings, as the source reports them.** The means of three runs (Table 2):

| Collection | Lasso IC | Deflated | Signals | Effective signals | Mean absolute correlation | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| Ungrounded | 0.018 | 0.012 | 25 | 9.1 | 0.18 | $6.30 |
| Grounded ideas | 0.062 | 0.054 | 24 | 14.0 | 0.09 | $9.18 |
| Full system | 0.067 | 0.057 | 43 | 18.7 | 0.10 | $77.28 |
| 101 alphas (one record) | 0.067 | – | 101 | 7.6 | 0.26 | – |

One run of each arm (Table 3), with the combiner that each run used itself (LightGBM) beside the Lasso:

| Arm | LightGBM IC | Deflated | Lasso IC | Deflated | Share of signals that flip sign | Trials |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Ungrounded | 0.0070 | 0.0000 | 0.0138 | 0.0055 | 0.33 | 86 |
| 2. 24 random papers | 0.0455 | 0.0374 | 0.0472 | 0.0391 | 0.44 | 69 |
| 3. Graph briefs only | 0.0754 | 0.0671 | 0.0591 | 0.0508 | 0.14 | 85 |
| 4. Graph briefs and papers | 0.0491 | 0.0408 | 0.0653 | 0.0570 | 0.24 | 86 |
| 5. Ungrounded, with evolution | 0.0286 | 0.0183 | 0.0383 | 0.0280 | 0.48 | 856 |
| 6. Full system | 0.0352 | 0.0249 | 0.0717 | 0.0614 | 0.21 | 890 |
| 7. Full system and review | 0.0335 | 0.0233 | 0.0546 | 0.0444 | 0.37 | 732 |
| 8. Grounded and review | 0.0246 | 0.0159 | 0.0337 | 0.0250 | 0.50 | 128 |
| 9b. Genetic programming, cleaned | 0.0415 | 0.0313 | 0.0515 | 0.0413 | 0.60 | 813 |
| 101 alphas | 0.0721 | – | 0.0670 | – | 0.11 | – |

Other results:

- **A second market.** The same collections, unchanged, on the S&P/TSX 60: ungrounded 0.0086, grounded 0.0559, full system 0.0534, the 101 alphas 0.0509 (Table 4).
- **A metric that the search gamed.** Genetic programming first scored 0.2624, with signals that follow the price level. The correlation subtracts each block's mean, which holds later values. A random walk scores −0.31 against its own changes. Row 9b removes those signals.
- **A look-ahead bug.** One run with GPT-4o-mini scored 0.2468, because a signal shifted returns backward through a negated variable. The static check missed it. A new check computes each signal again on a shortened panel, and refuses it if an earlier value changes.

## Where the claims go beyond the evidence

**The literature carries hindsight, and the paper doesn't say so.** This is the main problem. The frozen graph holds papers dated up to 24 July 2026. Of its 1,723 papers, 820 (48%) are dated on or after 20 July 2021, when the walk-forward record starts. The grounded agents could read what researchers found in the test period. The ungrounded agents could not read it, so the bias favours the paper's main result.

- The thesis says that a "date gate excludes papers published after the current frontier". The released code has a gate, but nothing turns it on. `run_factor_research.py` passes `cutoff_date=None` with the comment "whole library (per decision)". The evolution runner's default is none, and no released run plan sets a date. The one released run records `"cutoff_date": null`.
- The graph's briefs have no date filter at all, and gaps are ranked by how many papers support them.
- The test with GPT-4o-mini doesn't cover this, because it uses the same graph.

**The model's memory covers most of the test.** The thesis says that GPT-5.6 Terra's training data covers nine of the ten blocks. The paper leaves that number out. It says only that the corpus "contains most of the evaluation period". The check against GPT-4o-mini compares two models that also differ in strength, as the thesis states. The arm with briefs and no papers, which leans most on the model's memory, has the best LightGBM record.

**"No better than chance" rests on one column.** No arm searched with signals that have no content. The null is the luck term. It takes the ungrounded LightGBM record to zero. But the Lasso record, which the paper calls primary, stays above it: 0.0055 in one run and 0.012 on average.

**The luck term is too small.** σ is 1/√127,911, as if each stock-day were independent. But returns over 6 days overlap, and Nasdaq-100 stocks move together. Counting only every sixth day makes the term about 2.4 times larger. The ungrounded Lasso record then falls to zero, which helps the paper's claim. The grounded ones stay positive. The table also uses √(2 ln N), not the √(2 ln(2N)) that the text states: every row matches the first to four decimals.

**Blind search did about as well as some grounded arms.** The text says that cleaned genetic programming is "clearly below every grounded arm". On the Lasso record it has 0.0515. The random-papers arm has 0.0472, and the arm with grounding and review has 0.0337. It also beats both ungrounded arms. So the gap between a blind search and a grounded one is smaller than the text says. The cleaning was chosen after the first result.

**Few runs, and no intervals in the tables.** Only arms 1, 4 and 6 ran three times. The claims about the graph against papers, and about review, rest on one run each. Block-level errors appear only in a figure.

**The ungrounded row may not be like the others.** The README says that its ungrounded IC "excludes near-integrated signals, which the metric mis-scores". The paper doesn't say this in Table 2. Its limitations say that the ungrounded collections "ride partly on" that flaw.

**The second market is not a clean test.** It covers the same five years, so it shares the hindsight. Its members are those of August 2026, so it has survivorship bias. The author states the second point.

**The runs behind the tables are not released.** The repository has one run, `L4_terra_s0`, which the README calls "the paper's main evolution run". But it has 798 trials, and the paper's full system has 890. Its reveal schedule starts scoring in 2015. The vendor's data can't be shared.

**Credit.** The paper makes no claim about returns after costs. It reports its look-ahead bug and the search that gamed its metric, which many papers would leave out. It counts rejected candidates, and charges each arm for its own search. It says that the model's memory is "bounded rather than closed".

## Use in this repo

**Most of our drawn strategies are grounded already.** I split the 302 explore strategies that have a draw and a recorded verdict, at commit `6aad3234` on 19 December 2026. A strategy counts as *sourced* when its spec sets `source`. It counts as *reviewed* when the thesis, without the result, links a page in `docs/literature/`.

| Explore strategies | Number | Candidate or paper trade | Share, with a 95% Wilson interval |
| --- | --- | --- | --- |
| Sourced | 232 | 39 | 16.8% (12.5% to 22.2%) |
| Not sourced | 70 | 7 | 10.0% (4.9% to 19.2%) |
| Reviewed | 173 | 27 | 15.6% (11.0% to 21.8%) |
| Not reviewed | 129 | 19 | 14.7% (9.6% to 21.9%) |
| Neither | 21 | 4 | 19.0% (7.7% to 40.0%) |

The split shows no clear gain from grounding. The sourced strategies do better by 6.8 points. A bootstrap over the 278 families gives −2.9 to +15.0 points. The split can't show a cause, for three reasons:

- **The agents chose.** No draw assigned a strategy to a group, and the markets differ. Of the 70 strategies with no source, 44 are in sports betting or prediction markets.
- **"Neither" is not ungrounded.** Their theses still name papers for the mechanism, such as `football-outcome-bias-persistence`. They say that the rule is the unit's own.
- **A verdict is not an IC.** It needs an edge after costs over a benchmark, with a correction for the family's trials. Most strategies fail it, so the shares say little about the ideas' raw quality.

**#1840 is the right experiment.** It draws `replicate`, `transplant` or `original` at random, so the levels can be compared fairly. `original` is close to the paper's ungrounded arm. But the answer will be slow. At the shares above, with 15% of draws `original`, a test with 80% power needs about 1,300 explore draws. A continuous measure, such as the net Sharpe ratio less the benchmark's, needs fewer draws than a verdict does. I added both points to #1840.

**Our split at the source's date is the gate that this paper lacks.** A spec's `source` gives the sample end or the publication date, and `out_of_sample.py` reports the window after it (#1342). So a strategy built from a 2023 paper is not credited with 2010 to 2023 as if it were new evidence. This paper shows why the date matters as much as the citation. 70 of the 302 strategies have no `source`, and so no such window. #1840's holdout for `original` ideas covers future ones.

**A cited source should not be required.** The thesis step already asks for "the sources it rests on", and its `source` field records the main one. Requiring a source would remove the ungrounded group, which is the control that #1840 needs. It could also push an agent to cite a paper that it didn't use. The paper removes citations that its retrieval did not return, which is a cheap check on invented ones. Our pages in `docs/literature/` do the same job.

**How its trial count compares with ours.** Both count each completed trial, rejected ones included, and neither lets the author type the number (`docs/soundness.md` O1). Three things differ:

- The paper subtracts a luck term from an IC. `verdict.py` gives a deflated Sharpe ratio, a probability, from the spread of the family's trials.
- The paper counts every candidate in a run. Our ledger counts the trials in a family, so a search across families isn't charged. #877 covers the project's count.
- The paper's σ assumes independent observations. Ours allows for autocorrelation in a Sharpe ratio (#2745).

**Its walk-forward record is a backtest, and paper trading isn't.** The ten blocks protect against code that adapts to seen data. They don't protect against a model, or a library, that already knows the period. `docs/soundness.md` O10 counts only evidence after a model's release. The hourly tick is our record of that kind. The same caution goes for our agents: they write rules in 2026 with knowledge of the whole sample, as `autoalphabench.md` discusses.

**More search is not the bottleneck here either.** The paper's full system cost about eight times as much as grounded ideas, for an IC of 0.067 against 0.062. In our draws, revisions do no better than first tries: 32 of 302 revise strategies passed (10.6%), against 46 of 302 explore strategies (15.2%). A revision starts from a unit that failed and carries more trials, so the two are not matched. Issue #2089 would report draw outcomes by mode, and I added the split by source there.

**The planted bug is worth copying, and we have it.** A static check missed a shift by a negated variable. Our specs use a fixed grammar, and the harness gives a rule only the bars closed by its decision time. `verdict.py` also plants a look-ahead oracle. So this route is closed for specs.

**The open reviews.** #2215 (QBX) also finds that a later period is not enough, because gains failed on stocks the search never saw. This paper's transfer test passes, on a biased universe. #3185 (QuantCrew) withholds a verdict when the sample dates don't match. That rule would have flagged this paper's library.

**Making the judgement testable.** The qualitative step is the choice of which mechanism to test. A language model's reading of dated text fits it, if each paper is read only after its own date. The graph is a checklist of that kind: is the mechanism documented, is it unused here, and do we have the data? Our literature pages and `registry/` could answer the last two. What stays untestable is whether the agent's story is the true cause.

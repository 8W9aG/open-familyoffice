# Pitfalls in Evaluating Language Model Forecasters

**Citation.** Daniel Paleka (ETH Zurich), Shashwat Goel (ELLIS Institute and MPI Tübingen), Jonas Geiping (ELLIS Institute and MPI Tübingen) and Florian Tramèr (ETH Zurich). "Pitfalls in Evaluating Language Model Forecasters." Preprint, [arXiv 2506.00723](https://arxiv.org/abs/2506.00723), v1, 31 May 2025. No venue given. No code or data, and no funding is stated. Paleka and Tramèr wrote one of the benchmarks the paper criticises, and the paper treats it critically.

**Status.** **Planned.** #12 sets the verdict and RQ5 (#32) the length of a forward test. This paper lists the ways a backtest of a forecaster leaks the future, and how to score one. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from arXiv v1, 20 pages. A subagent extracted the whole text with `pdftotext` and read it, including Appendices A to F. It read Figures 1 to 7 and Table 1 as page images. I recomputed the Brier example. Nobody read the benchmarks the paper cites.

## Summary

**Claim.** Evaluations of language-model forecasters have two kinds of problem. Backtests on past questions leak the answers, through the choice of questions, search engines and unreliable knowledge cutoffs. And good scores may not mean good forecasting, because of skewed questions, correlated outcomes and weak metrics.

**Method.** A position paper. It argues each pitfall with examples from published benchmarks, screenshots of search results, a few experiments and two toy derivations.

- **Logical leakage.** Choosing questions that have resolved by the evaluation date reveals answers. For example, "Will Sudan experience a civil war before 2036?" can only have resolved early if it happened. Questions generated from news after the fact favour events that happened.
- **Date-restricted search fails.** Search engines restricted to a past date still return pages updated later, with later comments, ads or rankings. Screenshots show Google, restricted to January to September 2024, returning a page about the 2024 Nobel Peace Prize, which was announced in October.
- **Knowledge cutoffs leak.** A model's stated cutoff isn't a guarantee. Later fine-tuning data and system prompts can carry later facts. The model's release date is a strict upper bound.
- **Piggybacking.** Questions taken from prediction markets let a model retrieve the crowd's forecast.
- **Correlated outcomes.** Questions in one period share drivers, such as an election. A forecaster can rank first by betting on one outcome of the driver, a winner's curse.
- **Metrics.** Calibration can penalise a useful forecaster. Accuracy is not a proper score. Brier scores don't compare across base rates. Label noise makes proper scores improper.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Halawi et al. (2024) benchmark | questions resolved early, so no forecast needed | at least 3.8% |
| Tao et al. (2025) benchmark | questions trivial given their resolution date | at least 10% |
| Dai et al. (2025) four-choice questions, a 2021 DeBERTa with no retrieval | accuracy, chance 25% | up to 80% |
| The same pipeline rerun with better prompts | accuracy | 55% |
| Metaculus and Manifold questions, the same classifier | accuracy | 55% and 59% |
| Brier example: 50 coin flips and 50 rare events at 5% | perfect on rare events, coin flips improved to 0.15 | 0.125 and about 0.1 |
| Question resolution by Perplexity-based retrieval | error rate (Paleka et al. 2024) | 1–5% |
| Manifold, second half of 2024 | questions per month with fewer than 12 forecasters | over 50% |
| ForecastBench questions (Table 1) | share from ACLED conflict data | 3,220 of 6,402 |

The Brier example is right. The baseline is (50 × 0.25 + 50 × 0.0475) / 100 ≈ 0.149. Perfect rare-event forecasts give 0.125, and coin flips improved from 0.25 to 0.15 give 0.099.

## Where the claims go beyond the evidence

**Most pitfalls rest on anecdotes.** The search leaks are a handful of screenshots, with no measure of how often they happen. The cutoff leak is one prompt to one model, and the paper's footnote says it "cannot ... confirm this as a leakage". The piggybacking case is one Manifold question. The winner's-curse argument is a toy model and one human quote, and the authors say it "remains unclear" whether language models behave that way.

**No error bars, no sample sizes.** The prevalence figures and the classifier's accuracies come without question counts, splits or variance. The "over 90%" of overly specific questions in one benchmark is, in the authors' words, "inherently subjective".

**The authors admit the main gap.** They write that they "do not have proof that the benchmark issues we uncover would lower the performance claims of LLM forecasters".

**Inconsistencies.**

- Section 2.1 says a classifier reaches "over 80% on binary questions" from Dai et al. Appendix C says "up to 80%" on Dai et al.'s four-choice questions, and gives no binary figure.
- The text says Manifold produced 1,000 to 6,000 questions a month in the second half of 2024. Figure 6's peak near 5,800 is in January 2025.
- The paper cites Sharpe (1964), the CAPM paper, for risk-adjusted returns.

**Credit.** The authors criticise their own earlier benchmark. They give concrete fixes, and state their costs, such as weaker retrieval. They note that one benchmark, ForecastBench, has fewer of these problems.

## Use in this repo

**Backtests of LLM strategies leak.** A strategy that asks a language model about the past can't be backtested at face value. The model knows the outcome, or retrieves a page that does. The LLM strategy review (`docs/literature/llm-strategy-honest-evaluation.md`) makes the same point. For any strategy that uses a language model, the verdict (#12) should rest on forward results after the model's release date.

**Use only data with a reliable first-seen date.** The hourly tick records when it first saw each value. A backtest should use only such records, or sources with reliable dates, never a date-filtered web search. The same holds for restated financial data, such as Enron's.

**Choose questions before they resolve.** For betting and prediction-market strategies, the test set should be every market open at a given time. The set of markets that later resolved, or that the news later covered, is biased.

**Score with proper rules and report several.** The paper recommends at least the Brier score, calibration and the log score, then the edge over the market. That matches #109 and the proper-scoring-rules review (`docs/literature/proper-scoring-rules.md`). Brier scores from sets with different base rates shouldn't be averaged without care.

**Test across several periods.** Correlated outcomes in one period can crown a lucky forecaster. RQ5 (#32) should require forward tests across disjoint periods, not one long window with a shared driver.

**A question for the maintainer.** Should any strategy that calls a language model be barred from backtest evidence before the model's release date, so that only its forward record counts?

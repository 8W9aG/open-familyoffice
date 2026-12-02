# QuantCortex: Auditing Financial ML Backtests with Evaluation Contracts and Executable Checks

**Citation.** Jimmy Chan (Pepperdine University) and Kevin Lee (University of California, Los Angeles), equal contribution. "QuantCortex: Auditing Financial ML Backtests with Evaluation Contracts and Executable Checks." Preprint, [arXiv 2611.39297](https://arxiv.org/abs/2611.39297), v1, 29 November 2026, cs.LG, q-fin.PM and q-fin.ST, CC BY 4.0. The abstract page says it was accepted at the NeurIPS 2026 workshop "TAE (Trust-AI-Eval): Can We Trust AI Evaluation?". Code: [github.com/magnaprog/quantcortex](https://github.com/magnaprog/quantcortex). The prices are from Yahoo Finance through yfinance, and are not distributed. The authors funded the work themselves. Parts of it "were assessed and supported under a contract with micro1". They used the ARES agentic platform and CLI, which the coauthor Kevin Lee developed. They state no competing interests.

**Status.** **Planned.** Three open issues would act on it:

- Issue #1001 states the execution timing, which the paper's contract fixes.
- Issue #1190 makes a gap in the cash rate fail a run.
- Issue #1191 rejects invalid weights.

The harness already has the paper's other checks.

**Read.** Read on 2026-12-02 through a web-fetch subagent, from the arXiv abstract page and the full HTML of v1. The HTML came in three parts by offset, and every section, table, appendix and reference was read in the source's own text. I did not see the PDF, the TeX source or the code repository.

## Summary

**Claim.** A backtest's accounting choices are part of its result: when trades execute, what idle cash earns and what trading costs. Stating them as an evaluation contract, with executable checks, makes the result auditable. Changing one of them "can improve or worsen apparent performance and reverse strategy rankings".

**Method.**

- **The contract.** It is "the timing, cash, cost, and accounting rules under which those decisions earn returns, together with checks on their implementation". A run stops when a condition fails.
- **Timing.** A decision at close $d$ executes at "the first available execution bar strictly after d". New holdings "first earn returns over the interval following the execution close".
- **Costs.** Each rebalance costs 0.0013 of the value bought plus the value sold.
- **The checks.** The paper doesn't number them. It describes:
  - checks of each allocation record's fields, its sums, its limits and its weights.
  - checks that each feature and label was available at the decision.
  - a test that changes prices after a cutoff and checks that the target at the cutoff doesn't change.
  - a rule that rejects gaps in the cash return series, or a missing cost model.
  - a daily reconciliation of the returns, and examples checked against answers calculated by hand.
  - for orders, a record of intent before submission, and no retry after an uncertain outcome.

- **The cases.**
  - A retrospective case: a weekly rotation strategy on six ETFs, from 2018 to 2025.
  - Two expansion sets: nine sector ETFs and ten country ETFs, with SHV as cash, over 2,011 sessions.
  - Four rules on each set: time-series momentum, cross-sectional momentum, short-term reversal, and gradient boosting over five seeds.

- **The variants.** Each case is run under the contract and under three variants. The first is a retroactive timing, which credits each allocation to the interval ending at its decision close. The others are zero cash and zero cost. The intervals are pointwise 95% intervals from 5,000 circular block-bootstrap resamples, with blocks of 21 sessions.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Sector ETFs, retroactive timing (Table 3) | Sharpe and rank, gradient boosting against time-series momentum | 0.529 (2) and 0.494 (3) become 0.409 (3) and 0.526 (2) |
| Country ETFs, retroactive timing (Table 3) | Sharpe and rank, reversal against time-series momentum | 0.197 (3) and −0.018 (4) become −0.186 (4) and 0.044 (3) |
| Both sets, retroactive timing | reversal's mean return | falls "by about seven percentage points in each ETF set" |
| Both sets, cash set to zero | pointwise intervals | "Five of the eight pointwise intervals lie below zero" |
| Both sets, zero trading cost | mean return | rises "by 0.57 to 1.81 percentage points", with all eight intervals above zero |
| Retrospective case, after costs (Table 4) | CAGR, Sharpe and drawdown | 2.05%, −0.04 and −9.25%, against 6.10% and 0.67 for the comparison portfolio |
| Retrospective case (Table 4) | mean gap to the comparison, a year | −3.86%, 95% interval −6.40% to −1.35% |
| Two engines on the same rules | largest final-wealth difference | 3.89% of initial capital |
| Retrospective case, cost grid | Sharpe from 5 to 13 bp | 0.14 to −0.04 |

## Where the claims go beyond the evidence

**Two small, surviving ETF sets.** The expansion uses 19 funds, and the authors say both sets "consist of surviving funds". A ranking flip among four rules on two sets shows that flips can happen. It doesn't show how often they happen.

**No null and no multiple-testing correction.** The paper has no random or shuffled-signal baseline. It doesn't apply the deflated Sharpe ratio or White's Reality Check, since the trial records "are incomplete here". Its intervals are pointwise, and the authors say simultaneous coverage "involves multiplicity", which they don't address.

**Not registered.** Both histories were available while the work was developed. The second protocol was written before the data was downloaded, but "did not register it externally".

**Checks without a list.** The checks are described in prose, and are not numbered or listed with their tests. Survivorship, leakage beyond the cutoff test, and multiple testing have no executable check. One error, in the QQQ self-residual (Appendix B.2), was found by inspection, not by a check.

**Credit.** The authors state each of these limits themselves. They report pointwise intervals, block-length sensitivity, an engine comparison and a cost grid, which few backtest papers do.

## Use in this repo

**Each check, and the harness.**

| QuantCortex's check | The harness | Where |
| --- | --- | --- |
| No data after the decision | Passes. The feed cuts each ticker's data at `now`, and the planted oracle fails the verdict if a bar after `now` ever reaches a strategy | `oracle.py`, `verdict._oracle`, `pointintime` |
| Execution strictly after the decision | Between the two. A policy trades at the close it decided on, which is neither the contract nor the retroactive error | `harness.simulate`, #1001 |
| No gaps in the cash return series | Fails. A period with no known bill rate earns 0, and `cash.check` passes when any period had one | `cash.py`, #1190 |
| A cost model must exist | Passes. `simulate` takes a cost model, and each strategy names its venue | `harness.simulate`, `costs.VENUES` |
| Valid weights in each allocation | Partly. Gross exposure is checked after the run, but not a weight's value or ticker | `harness_checks._leverage_check`, #1191 |
| Accounting checked against hand-computed answers | Passes. `tests/test_harness.py` checks returns and turnover against values calculated by hand | `tests/test_harness.py` |
| Engine against engine | Not done. The repo has one engine. `implementation-risk-backtesting.md` reports a similar gap between engines | none |
| Order intent and retries | Not applicable. The repo trades on paper, with no orders to a broker | none |

**Where the argument applies.** The timing result matters most here. The paper's retroactive timing swapped ranks in both ETF sets. The harness's same-close trading is less optimistic than that error, but more optimistic than the contract. #1001 should say which the harness does, and test a strategy under both. The cash result applies too: the project's verdict compares strategies with cash and with SPY. An unknown rate quietly set to 0 changes that comparison, which #1190 fixes.

**Where it doesn't.** The repo already does the things the paper leaves out:

- every trial is recorded in a ledger (`trials.py`), so its count is known.
- the verdict uses the deflated Sharpe ratio across that count.
- the experiments' papers record their designs before any run, such as `papers/congress-trades/`.

**For the maintainer.** A gap in the cash rate could fail the verdict, or only warn as now. That is a change to the decision rule, with a `PROTOCOL_VERSION` bump. #1190 leaves the choice to the maintainer.

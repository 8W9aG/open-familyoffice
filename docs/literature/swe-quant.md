# SWE-Quant: Benchmarking Coding Agents on Real-World Quantitative Finance Tasks

**Citation.** Yifei Li (MAYU Lab), Zhehao Yin and Jie Yan (SenseTime Research), and Zhensu Sun (Singapore Management University). "SWE-Quant: Benchmarking Coding Agents on Real-World Quantitative Finance Tasks". [arXiv:2612.21946](https://arxiv.org/abs/2612.21946) v1, submitted 14 December 2026, cs.CL with cs.AI and cs.SE, under arXiv's non-exclusive licence. Preprint, no venue given. The paper gives no code or data link, no funding statement and no disclosure of tools or models used to write it. The abstract says that "The SWE-Quant dataset will be publicly released upon acceptance." Mismatches that we found:

- The abstract says the strongest models resolve "under 60%" of tasks. The best result in Table 2 is 53.5%.
- Section 3 gives a 90 s timeout for each command. Appendix E gives "up to 120 s".
- For mid-tier models, Section 5.1 gives budget exhaustion as 15.2% to 56.1% of failures. Appendix C gives 22.9% to 56.1%.
- The introduction calls the build pipeline "three-pillar" with one set of names. Section 2.2 calls it "three-stage" with other names.
- The paper calls all 12 repositories "institutional". They include community projects such as freqtrade and jesse.
- The newest task merged on 6 December 2026, eight days before submission.

**Status.** **Used.** `tests/test_accounting.py` holds property tests of the harness's accounting invariants, as the authors recommend (#3647). They found two defects in the harness (#4243, #4244). The paper also supports #869, which checks the harness against an independent reference engine.

**Read.** Read on 2026-12-19 through a `web-fetch` subagent, which downloaded the v1 HTML and the arXiv API record. A model read the source for me. The abstract, Sections 1 to 7 and Appendices A to E came back verbatim, with Tables 1 to 5 as data and every figure caption. I checked the numbers below against that text. I did not see the figures, which are images. So I don't have the medium-size tier (Figure 5a) or the middle difficulty tier (Figure 6a). I also don't have the exact share of budget exhaustion (Figure 7) or the heatmap by repository (Figure 8). I did not read the PDF.

## Summary

**Claim.** Coding agents resolve about half of real 2026 changes to quantitative-finance libraries at best. Most of their failures are silent: the patch runs and keeps the old tests passing, but it breaks a mathematical, statistical or accounting invariant. So passing local and regression tests "provides no guarantee of quantitative faithfulness or capital safety".

**Method.**

- **Tasks.** 200 merged pull requests from 2026 in 12 Python repositories, in five groups:
  - portfolio optimisation: skfolio and OptimalPortfolios.
  - factors and attribution: QuantInvestStrats, alphalens-reloaded, empyrical-reloaded, pyfolio-reloaded and qlib.
  - backtesting and execution: freqtrade, jesse and alpaca-py.
  - econometrics: arch.
  - stochastic-volatility pricing: StochVolModels.

  Practitioners with over three years of quantitative experience screened the candidates. The paper doesn't say how many candidates there were.
- **Tests.** Each task has the upstream tests: fail-to-pass (F2P), which the fix makes pass, and pass-to-pass (P2P), which must keep passing. In all, 6,932 F2P and 19,915 P2P, or 26,847. A task enters only when the old commit fails every F2P test and passes every P2P test, and the upstream fix passes both.
- **Audited contracts.** Practitioners write a specification of each task from the pull request and its issue, with no step of the solution. A four-point checklist (Appendix B) requires that it names every public signature, field, return schema and exception that the hidden tests assert. When frontier models failed on an interface detail that the specification left out, the authors changed only the specification.
- **Fail-closed grading.** The agent works in an offline container, with the hidden tests and the future history removed. A second, clean container applies its patch and runs pytest. The grader counts a task as resolved only when the patch applies and 100% of F2P and P2P tests pass. No collection, import or timeout error may occur.
- **Agents.** 19 models from 8 families (OpenAI, Anthropic, ByteDance Seed, Alibaba Qwen, DeepSeek, MiniMax, Moonshot Kimi and Zhipu GLM), all in one shell-only harness. Each run has 50 tool calls and 1,200 s. One run for each model and task (Pass@1).
- **Failure taxonomy.** Rules that read the logs, with no LLM judge, sort the 2,157 failed runs into five classes. The classes are silent mathematical and numerical errors, silent financial and temporal errors, P2P regressions, budget exhaustion and general software errors.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| All 200 tasks, Table 2 | Best Pass@1 (GPT-6.2-Sol) | 53.5% (107/200) |
| Table 2 | Claude Opus 5.5 / Claude Fable 5.1 | 52.0% / 48.5% |
| Table 2 | Weakest (Qwen3.5-27B-A3B) | 31.0% |
| Union of 19 models, Section 4.1 | Tasks that any model resolves | 129/200 (64.5%) |
| Single-file (n = 119) to multi-file (n = 81), Section 4.2 | Fall in Pass@1, top models | 20.6 to 21.4 points |
| Fixes of 25 lines or fewer (n = 67) | Pass@1, twelve of nineteen models | 80.6% to 88.1% |
| Fixes over 150 lines (n = 41) | Best Pass@1 | 19.5% |
| Portfolio optimisation (n = 66), Table 3 | Pass@1 range | 19.7% to 37.9% |
| 2,157 failures, Section 5.1 | General software errors | 9.7% |
| The same | Silent mathematical or numerical | 29.8% |
| The same | Silent financial or temporal | 17.5% (of which time-series and panel alignment 7.2%, fees and PnL 7.7%) |
| The same | P2P regressions | 24.7% (8.5% pass every new test) |
| The same | Quantitative and state defects in all | 72.0% |
| jesse position sizing, Section 5.2 | Models that drop the fee buffer under a capital cap | 19 of 19 ($10,010 ordered against $10,000) |
| StochVolModels calibration, Section 5.2 | Models that fail, and the leaders' repricing error | 18 of 19, and 39.17 bps against a 35 bps limit |
| Task dates, Section 2 | Merged | 3 February to 6 December 2026, 95.5% from September |

The paper names these defects, among others:

- look-ahead window misalignment, and off-by-one candle alignment.
- a quantile spread that doubles factor returns, because it uses 200% gross leverage.
- centred against uncentred degrees of freedom in adjusted R².
- non-PSD covariance shrinkage, and the wrong sign of a jump compensator.

 The paper doesn't name wrong annualisation or survivorship.

## Where the claims go beyond the evidence

**One run, no intervals.** Each model runs once on each task. The paper gives no seeds, no intervals and no tests. With 200 tasks, a Pass@1 near 50% has a standard error of about 3.5 points. The top six models, 47.5% to 53.5%, are within two errors of one another. The econometrics pillar has 19 tasks, so one task moves its score by 5.3 points.

**The authors tuned the specifications on the models' failures.** The authors refined a specification after they saw frontier models fail on it. That is selection on the test results. It can favour the models whose logs they read.

**No baseline, no human.** The empty patch scores 0% by construction. The paper has no human score and no simple agent to compare with.

**The silent-defect share rests on unchecked rules.** The taxonomy is a set of rules over the logs, and the paper gives neither the rules nor a check by hand. The budget-exhaustion share is only in a figure. The subtotals add to 29.7 and 9.8, not the stated 29.8 and 9.7.

**The case against contamination rests on dates only.** The fixes are public on GitHub. The paper doesn't give the models' training cutoffs, so the 2026 dates show recency, not absence from training.

**Unreleased data.** The authors promise the tasks, tests and logs "upon acceptance". Until then no one can repeat the results.

**No limitations section.** The paper states no limits of its own.

**Credit.** The grading design is strict and sound. The hidden tests are the maintainers' own. Two containers keep the agent from the tests. The authors checked that every task fails before the fix and passes after it. The paper reports cost and steps beside accuracy, and it shows concrete defects with their numbers.

## Use in this repo

**Our agents write the code and its tests, so we have no hidden F2P suite.** In SWE-Quant, the people who know the invariant write the tests, and the agent never sees them. Here the agent that changes the harness or writes a coded rule also writes the tests that `test-new-paths` asks for. `make test` is our P2P suite. `make mutation` (`scripts/mutation.py`) shows that some test fails on each mutant. It cannot show that a test asserts the right convention. A test written to the 200% gross-leverage convention kills every mutant of the 200% code. The paper's 8.5% of failures that pass every new test and break an old one is the case that our P2P suite does catch.

**Each named defect, and what here would catch it:**

- *Look-ahead and time alignment* (7.2% of failures): the harness gives a rule only the bars closed by t and fills one bar later (`open_familyoffice/evaluation/harness.py`, `docs/soundness.md` O10). A planted look-ahead oracle runs through the loop, and `verdict.py` rejects a run that it passes. The harness checks precomputed features for look-ahead (#370). A rule's own code can't see the future, so the design stops this class, not a test.
- *Fees and capital* (7.7%): the harness, not the rule, charges costs on each rebalance (`harness.py`, `costs.py`). Tests check named cases (`tests/test_harness.py`, for example `test_the_evaluation_charges_costs_on_its_own_capital`). `tests/test_accounting.py` checks over random markets that the orders after costs stay within the equity (#3647). That holds only where the volume cap cuts no sale (#4243).
- *Leverage and scale*: gross exposure sums the absolute weights (`tests/test_capital.py`), and the verdict reports mean gross exposure and capital efficiency. A rule's weights pass through the harness's one accounting, so a rule can't count its spread twice. A change to that accounting can, and the conservation tests in `tests/test_accounting.py` show it.
- *Statistics conventions*: the Sharpe ratio's error and Lo's η(q) live in `open_familyoffice/evaluation/stats/metrics.py`, with tests against Lo (2002). The paper's adjusted-R² case is the same kind of convention error. Our defence is one definition for each statistic (`single-source-of-truth`) and tests against published values.
- *Survivorship and annualisation*: the paper doesn't name them. The harness warns on survivorship (`survivorship.check`, #1058), and `metrics.py` annualises with η(q).

**The fingerprint is a freeze, not a check of correctness.** `tests/test_backtests.py` fails CI when a rule changes after its record. That stops a stale record. It doesn't show that the code computes what the thesis says. SWE-Quant's point is that this gap is where most agent defects hide.

**"Audited contracts" fit our specs partly.** A unit's YAML spec states the rule, tickers, horizon and costs, and the harness enforces the timing and the accounting. That is a contract that the agent can't change. A coded rule in `open_familyoffice/strategies/` is free code inside that contract, and only its own tests check it. #869 would check the harness against an independent engine. That is the closest we have to tests written by someone other than the author.

**Whether the tasks could test our agents.** Not yet: the data aren't released. When they are, the 55 factor and 46 backtest tasks are the ones near our work. A run of our loop's agents on them would show how often they make silent defects in code like ours. That needs the release, so this page records it and opens no issue.

**A question for the maintainer.** Should a pull request that changes the harness's accounting (`harness.py`, `fills.py`, `costs.py`, `benchmarks.py`) need a second agent's review against stated invariants, before it merges? The paper suggests that the author of the code is the wrong one to write its only tests. This changes the merge process, not the decision rule, so no `PROTOCOL_VERSION` bump.

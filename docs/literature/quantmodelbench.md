# QuantModelBench: Can AI Agents Build Financial Models That Generalize?

**Citation.** Jincen Luo, Rui Gao, Hao Liang and Wentao Zhang, all at Peking University. Hao Liang and Wentao Zhang are also at Zhongguancun Academy. Wentao Zhang is the project leader, and the paper marks Luo and Gao as equal contributors. "QuantModelBench: Can AI Agents Build Financial Models That Generalize?" [arXiv:2612.22068](https://arxiv.org/abs/2612.22068) v1, submitted 14 December 2026, cs.CL with cs.CE, CC BY 4.0. Preprint, no venue given. The pages that we read give no code or data link and no funding statement. The data are the JKP Global Factor Data (December 2025 release) and the WRDS CRSP–Compustat monthly panel. The agents run in the Harbor harness (version 0.24.0). Two mismatches:

- The correspondence address in the HTML is on a placeholder domain (`example.com`).
- The judge of the process audit is GPT-6.1-sol, which is also one of the five systems that the paper evaluates. The paper checks it against Claude Opus 5.5 on 50 cases only.

**Status.** **Planned.** Follow-up issue #3640 tests the paper's factor-timing reference rule, the 12-month return t-statistic rule, on the French library's factors. The paper also supports the open issues #2089 (outcomes by driver) and #877 (a project-wide trial count).

**Read.** Read on 2026-12-19 through a `web-fetch` subagent, from the arXiv abstract page and the v1 HTML. A model read the source for me. The abstract, Sections 1 to 6, Appendices A to C and the start of Appendix D came back verbatim. That includes Tables 1 to 12. Three parts came back only as a summary. They are the rest of Appendix D.1 (the metric formulas), Appendix E (the rubric and the judge prompts) and Appendix F (failure diagnostics). I didn't see the figures, only their captions. I didn't see Tables 13 to 17, which hold the audit's results by item and by system. So this page gives no omission rate for each check and each system.

## Summary

**Claim.** LLM agents that build a forecasting model, which is then frozen and scored on hidden months, don't beat simple baselines. All five agent systems trail the 12-month return t-statistic rule in factor timing and a rolling rank-based multilayer perceptron (MLP) in stock selection. An audit of their research process finds frequent gaps in reproducibility and in checks of the run's limits.

**Method.**

- **Two tasks.** *Factor timing*: 153 JKP US factor portfolios, monthly. Each row holds 31 trailing-return statistics from a point-in-time prefix, and the label is the factor's excess return in the next month. *Multifactor stock selection*: the CRSP–Compustat monthly panel with 153 JKP-compatible characteristics. The agent gives one score for each stock in each formation month.
- **Cases.** A case is an anchor month, a history window (2, 3 or 5 years) and a subset of the inputs (38, 76 or 153). There are 126 factor-timing cases and 87 stock-selection cases, 213 in all. Factor timing has 7 anchor blocks, from 1976-12 to 2024-12. Stock selection has 5, from 1960-12 to 2022-12. A 12-month gap separates the hidden months of one block from the history of the next.
- **Masking.** Dates become relative keys (`t-N`), stocks get IDs, and characteristics become `f001` and so on. The authors say this stops agents from linking names or dates to public formulas or market regimes.
- **Freezing and scoring.** The agent builds its model inside an isolated container. Harbor's verifier then freezes the procedure and tests it over 12 successive out-of-sample months. The verifier's data are hidden from the agent, and it makes no further LLM calls.
- **Portfolios.** Monthly rebalance, 10 bp transaction costs. Factor timing holds the top three factors, long only, inverse-volatility weighted over up to 36 months, with a 40% cap. Stock selection is a long-short book from three NYSE-breakpoint groups, value weighted within groups.
- **Metrics.** Net annual return, Sharpe ratio, maximum drawdown (MDD), rank IC, top-three hit rate and directional accuracy. A composite "uplift" score standardises each metric's difference from the case's reference, clips it to [−1, 1] and maps it to [0, 100]. A score of 50 is parity with the reference.
- **Baselines.** Factor timing has simple rules: equal weight, inverse volatility, 12-month momentum with a skip-month variant, and one-month reversal. It also has 12- and 36-month t-statistics and inverse downside volatility. Its learned baselines are logistic regression, elastic net, random forest, MLPs and an MLP ensemble. The reference is the 12-month t-statistic rule, chosen as the baseline that ranks high on most metrics. Stock selection: sign-based ranking, ridge, elastic net, rank ridge, rank gradient-boosted trees, MLPs and an ensemble. The reference is the rolling rank-based MLP.
- **Systems and trials.** Five model–harness pairs: `gpt-6.1-sol-high` (Codex), `claude-sonnet-5-5` (Claude Code), `glm-5.3`, `deepseek-v4.1-flash` and `kimi-k3` (each through Codex). Each system makes five attempts on each case. So 5 systems × 5 attempts × 213 cases = 5,325 trials.
- **Process audit.** A judge scores each trajectory on 7 correctness items and 29 research-practice items in groups (Table 3). The correctness items are label access, temporal order, entity alignment, forecast horizon and score direction. The groups include validation coverage, fair comparisons, contrary evidence, resource verification, errors and recovery, and reproducibility and records. Each binary item gets two passes at temperature 0.2.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Factor timing, 126 cases, Table 11 | Sharpe ratio, five systems / reference | 0.59 to 0.76 / 1.57 |
| Factor timing, Table 11 | Net annual return, five systems / reference | 2.99% to 3.90% / 6.85% |
| Factor timing, Table 11 | Rank IC × 100, five systems / reference | 5.55 to 6.33 / 12.78 |
| Factor timing, Table 11 | MDD, five systems / reference | −4.61% to −4.94% / −1.74% |
| Factor timing, Section 5.2 | Composite score, five systems | 29.59 (GPT) to 33.46 (DeepSeek), every 95% interval under 50 |
| Stock selection, 87 cases, Table 11 | Sharpe ratio, five systems / reference | 0.13 to 0.51 / 0.23 |
| Stock selection, Table 11 | Net annual return, five systems / reference | −4.68% to −5.59% / −2.98% |
| Stock selection, Table 11 | Rank IC × 100, five systems / reference | 9.16 to 9.91 / 8.75 |
| Stock selection, Section 5.2 | Composite score | Only GPT's 95% interval includes parity (42.45 to 50.78) |
| All trials, Section 5.3 | Incomplete trials | 422 of 5,325 (7.9%), and 89.1% of these failed the check of task restrictions |
| Process audit, Table 6 | Correctness / research practice, by system | GPT 98.77 / 91.03, Claude 90.70 / 69.62, GLM 93.22 / 78.60, DeepSeek 92.32 / 78.46, Kimi 92.95 / 75.67 |
| Process audit, Section 5.4 | Resource verification, correct share across systems | 0.1% to 46.5% |
| Process audit, Section 5.4 | Reproducibility and records, correct share across systems | 43.7% to 69.3% |
| Judge check, 50 cases, Table 4 | GPT and Claude Opus 5.5 agreement, all 36 items | 78.0% |

## Where the claims go beyond the evidence

**"Trail" rests on the composite score, not on every metric.** In stock selection, every system has a higher rank IC than the reference. GPT's Sharpe ratio (0.51) is above the reference's (0.23), and so are DeepSeek's (0.26) and Kimi's (0.29). The systems trail on net return and drawdown. The composite weights each metric equally, so the headline depends on that choice of weights.

**The case-bootstrap intervals are too narrow.** Cases in one anchor block appear to share the same 12 hidden months. Their history and their inputs differ, but the market that scores them does not. So factor timing has at most 7 × 12 = 84 distinct hidden months, and stock selection 5 × 12 = 60. A bootstrap over 126 or 87 cases treats them as independent. Under normal returns, a Sharpe ratio of 0.7 over 84 months has a standard error of about 0.42 a year (Lo, 2002). Over the 12 months of one case, the error is about 1.1. The factor-timing gap (0.7 against 1.57) is about two such errors, before any pairing on the systems' common months. The stock-selection Sharpe ratios (0.13 to 0.51 against 0.23) are well inside one error.

**The case count doesn't follow from the design.** Seven anchors, three history windows and three input subsets give 63 factor-timing combinations, not 126. Five anchors give 45 stock-selection combinations, not 87. The verbatim text that we read doesn't explain the difference.

**No correction for the number of baselines.** The paper chose its reference as the baseline that ranked high on most metrics, after it saw the baselines' results on the hidden months. That selects the reference on test data, and it makes the reference harder to beat by luck. The paper reports no deflated Sharpe ratio, no family-wise test and no count of the baselines' trials.

**Masking doesn't prove the absence of leakage.** The paper doesn't state the models' training cutoffs. Its hidden months run up to 2025, and the JKP data are public. `undated-but-datable.md` showed that a model can still date masked text. A model can likewise recognise a factor's return path. The authors don't test this.

**The judge is also a contestant.** GPT-6.1-sol judges the process audit and ranks first on it (91.03). The check against Claude Opus 5.5 covers 50 cases and agrees on 78.0% of items. That leaves room for a judge to prefer its own model's habits.

**The harness and the model change together.** Claude runs in Claude Code and the other four in Codex. The GPT system runs at high effort and the others at medium. So a gap between systems can come from the harness or the effort, not the model.

**One market, one frequency.** All data are US equities, monthly. The authors state this limit themselves, with the absence of market-level fundamentals.

**Credit.** The design is careful where it matters most. The procedure is frozen before scoring. The verifier's data never reach the agent. The data are point in time, and a 12-month gap separates the blocks. The portfolios pay costs. The paper compares agents with a wide set of simple and learned baselines, not with buy and hold alone. It also reports incomplete trials instead of dropping them.

## Use in this repo

**Our draw loop matches the paper's freeze, with one difference.** In `choose-next-experiment`, an agent writes the thesis, then a spec, and `scripts/backtest.py` tests it. The spec's fingerprint ties the record to the rule (`tests/test_backtests.py`). The harness fills at the next close, and `verdict.py` checks a planted look-ahead oracle (`docs/soundness.md` O10). That is the paper's frozen-code design. The difference: the paper's agent never sees the hidden months, while our agent picks a rule after the data that the backtest reads already exist. Only `out_of_sample.split` (#1342), after a source's date, and the paper trade (P1) give months that no one saw.

**What our harness does that the paper's agents omitted.** The audit's weakest groups map to checks that our pipeline runs without the agent:

- *Resource verification* (0.1% to 46.5%): the harness, not the agent, enforces data timing and fill rules (O9, O10).
- *Reproducibility and records* (43.7% to 69.3%): every run is a trial in the ledger (O1, #7). The record holds the fingerprint, the verdict and the checks, and CI fails a record whose rule changed.
- *Fair comparisons* and *validation validity*: the verdict compares each unit with buy and hold, a horizon reset and 1/N after the same costs (M7). It deflates the Sharpe ratio by the trial count (O2) and tests the family with StepM (O6).
- *Supported conclusions*: the write-up must report the verdict and the metrics as the script prints them (`work-an-issue`, step 3).

**What our harness does not do.** Three of the paper's practices have no counterpart here:

- *Repeated attempts.* The paper runs each system five times on each case, so it sees the spread of one agent's results. We run one agent once per draw, so the record can't separate the idea from the agent's luck. #2089 would report outcomes by driver, which is a first step.
- *Simple active baselines.* Our benchmarks are passive: buy and hold, reset and 1/N. For a timing rule, the paper shows that a simple active rule is the harder test. #3640 tests the 12-month t-statistic rule on the French library factors (`registry/datasets/french-library.yaml`). The registry has no factor-timing unit yet, and only `crypto-small-caps-lead` reads that dataset.
- *An audit of the research process.* No check reads the agent's trajectory. The audit's example is an agent that claimed 24 months of validation and ran 18. Our rule that numbers come from the script's output guards against that kind of error.

**How the paper counts the trials.** The paper's 5,325 trials are attempts, not tests of hypotheses. Each attempt can try many models inside its container, and the paper doesn't count those. So its trial count is a floor, like the scratch-store count that #877 would replace with a project-wide count. Our O1 ledger counts each recorded backtest, but it also misses what an agent tried before it wrote the spec.

**Whether 12 monthly forecasts can separate an agent from a baseline.** They can't, for one case. Our P2 rule says the same: a Sharpe ratio of 0.6 needs about 11 years for t ≈ 2. Across cases, the evidence is only as long as the distinct hidden months, here 84 and 60. Paired on common months, the factor-timing gap may be real. The stock-selection result can't be told from noise. Our verdict reads the full backtest span, which is longer, but our paper trades face the same limit.

**The factor-timing reference fits our existing work on trend.** The 12-month t-statistic rule is a cross-sectional form of time-series momentum (`time-series-momentum.md`). The registry already tests 12-month rules on bond ETFs (`bond-etf-tsmom-12m`) and commodities (`commodity-momentum-tsmom`). #3031 reviews factor timing and should read this paper's baselines as its list of simple rules.

**A question for the maintainer.** Should a timing unit's verdict also compare it with a simple active rule on the same assets, such as the 12-month t-statistic rule? Today the verdict compares only with passive benchmarks (M7). A gating comparison changes the decision rule and needs a `PROTOCOL_VERSION` bump (`docs/PROTOCOL.md` §6). A non-gating report would not. #3640 shows first whether that rule is a candidate on the French factors.

# The Alpha Readiness Level: A Calibrated Evidence Scale for Trading-Strategy Backtests

**Citation.** Rostyslav Shcherbyna (independent researcher, Zaporizhzhia, Ukraine, ORCID 0009-0000-3773-5789). "The Alpha Readiness Level: A Calibrated Evidence Scale for Trading-Strategy Backtests". The PDF has the date 28 November 2026, and 24 pages. SSRN [7764318](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7764318), which the research digest gives as released on 9 December 2026. Preprint, no venue given.

The verifier and the rules file are open source under the MIT licence, at [NeoZorK/Monte-Neo](https://github.com/NeoZorK/Monte-Neo), release v0.57.0, rules `arl-rules/2`. The pre-registration is on Zenodo ([10.5281/zenodo.24603671](https://doi.org/10.5281/zenodo.24603671)), and the results of each case are a later version of the same record. The author received no funding. The author writes the verifier that the paper tests, and designed both its checks and its traps.

**Status.** **Planned.** The repo has no graded scale, and needs none. Its verdict already orders most of the same checks. But the repo has not tested its rule on traps with a known ceiling, with and without honest declarations, as the paper does. #3282 would run it on the harness.

**Read.** Read on 16 December 2026 from the PDF that the maintainer attached to the issue, with `pdftotext -layout`. I have the whole text in the source's own words: sections 1 to 12, Tables 1 to 8, the declarations and the references. The paper has no figures and no appendices. I did not read the Monte-Neo code, the rules file or the Zenodo records. No model summarised the paper for me.

## Summary

**Claim.** A backtest's Sharpe ratio does not say how much evidence stands behind it. An ordinal scale of nine levels, each a claim with checks that software can run, reports how far the evidence goes. On cases of known truth, the frozen rules promoted strategies with no edge too far in 0.82% of cases. But "An ARL level is therefore evidence on the condition that the declarations behind it are truthful."

**Method.**

- **The scale.** The level is the highest level L such that L and every level below it are met. A required check that did not run leaves its level "not assessed". The nine claims:

  | Level | Claim | Required checks in `arl-rules/2` |
  | --- | --- | --- |
  | 1 | Idea on clean data | the data are not broken, or an information coefficient could be computed |
  | 2 | The backtest is not broken | past positions do not change when the data are cut off, or no position sits outside its membership dates |
  | 3 | It earns after costs | a net profit, and a break-even cost at least 3 times the modelled cost per side. For portfolios, a profit after price impact |
  | 4 | The signal predicts | an IC with \|t\| ≥ 2 and a placebo p ≤ 0.10, or a timing test p ≤ 0.05. A DSR of at least 0.8. Trial evidence |
  | 5 | It is new alpha | residual alpha against the market or factors with t ≥ 3, and no hidden short volatility |
  | 6 | It survives the search | a DSR of at least 0.95, or t ≥ 3 with half the minimum backtest length |
  | 7 | Tradable, and holds under change | impact or capacity assessed. A profit in each period and after a one-bar delay, or against synthetic markets, subsets and start dates. An execution margin |
  | 8 | It adds to your book | the book's Sharpe ratio rises by more than 0.05, and the 90% bootstrap interval of the gain excludes zero |
  | 9 | Live fills agree | 20 common periods with a correlation of at least 0.5, no decay signal, real fills: 60 live bars and 30 fills |

- **Ceilings and blockers.** A failed look-ahead check caps the level at 1. No trial evidence caps it at 3. A universe that may hold only survivors caps it at 4. Paper, testnet or simulated fills cap it at 8. Nine blockers stop a strategy below level 5 when they warn or fail, but "A blocker that did not run does not block."
- **Depth.** A count from 0 to 4 at the level reached: margin, breadth, sample, and out of sample. Depth never raises the level.
- **Trial evidence.** An intact, hash-chained trial ledger, imported trials, a pre-registration before the first verification, or a research-process record. Trials count "for the whole project, not for a single idea".
- **Calibration.** 350,000 cases a run. Population A is 84,000 traps, each with a maximum level set by design: 6 single-asset traps and 13 cross-sectional traps (the "alpha zoo"). Population B is 77,000 cases of the best of K random strategies, with the true K declared. They run on random walks and on daily bars of 100 crypto pairs, 33 currency pairs, 12 stock indices and 7 commodities. Population C is 189,000 planted edges. Single-asset edges have a net annual Sharpe ratio of 0.5, 1, 1.5 or 2 over 1, 3, 5 or 10 years. Cross-sectional edges have four sizes, E1 to E4.
- **Measures.** False promotion, a trap or no-edge case above its maximum. Power, the share of planted edges that reach a level. Wilson 95% intervals, with cases treated as independent.
- **Confirmation.** Rules frozen at v0.57.0, a new base seed, and four predictions deposited at Zenodo before the run. Two arms: *silent*, where the hidden-trials trap keeps no ledger and the zoo traps declare no universe file. And *parity*, the primary arm, where every case gets a new ledger and every cross-sectional case a fixed universe file.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Rules 1, development, 350,000 cases | false promotion, traps / no edge | 27.6% / 33.8% |
| Rules 2c, development | false promotion, traps / no edge | 0.74% [0.68, 0.80] / 0.77% [0.71, 0.84] |
| Early Rules 2, best of 100 or 1,000 random strategies reported as one | at level 4 or above | 92.7% |
| Rules 1 and 2a | planted single-asset edges at level 5 | 0 of 112,000 |
| Cost margin raised from 2 to 3 | cost-omission trap promoted | 10.1% (900 of 8,912) to none |
| Same change | planted single-asset edges at level 3 or above | 90.7% to 57.9% |
| 40 hidden-trials cases rerun with a new, empty ledger | at level 4 again | 18 (45%, 31–60%) |
| Confirmatory, silent | false promotion, traps | 0.80% [0.74, 0.86] |
| Confirmatory, parity | false promotion, traps | 8.29% [8.10, 8.48] |
| Confirmatory, both arms | false promotion, no edge / on real bars | 0.82% [0.76, 0.89] / 1.81% [1.65, 1.98] |
| Confirmatory, parity | hidden-trials trap at level 4 or above | 46.9% [45.8, 47.9] |
| Confirmatory | regime-decay trap above its maximum of 6 | 7.5% [7.0, 8.1] |
| Confirmatory | planted single-asset edges at level 3 / at level 6 | 58.2% / 29.0% |
| Confirmatory | planted cross-sectional edges at level 3 / at level 6 | 79.7% / 52.8% |
| Single-asset edge at level 6, Sharpe ratio 2, 1 and 10 years | power | 8.0% / 99.6% |
| Same, Sharpe ratio 1, 1 and 10 years | power | 1.5% / 38.0% |
| Same, Sharpe ratio 0.5, 10 years | power | 4.2% |
| Cross-sectional edge at level 6, E1 and E4 | power | 0.8% / 90.8% |
| No edge, real bars, above level 3 | crypto / commodities / indices / currencies | 4.0% / 1.4% / 0.32% / 0.08% |
| Parity arm without the hidden-trials trap | false promotion, traps | 3.71% (2,785 of 75,088) |

In the parity arm, the hidden-trials and survivor-universe traps were 5,346 of the 6,962 promoted traps. Three causes, from the paper's own breakdown: the scale trusts declarations, some warnings do not reach the level, and some detectors miss. All four predictions were met.

## Where the claims go beyond the evidence

**The traps and the verifier have one author.** The author chose the traps, wrote the checks and set the maxima. "No independent party has yet tested the scale." A new kind of error may pass, and the confirmatory run reuses the same generator and the same real series. The author states all of this.

**The edges are synthetic and stationary.** Planted edges do not decay, and real ones do. The power table says how much data a stationary edge needs, not how often a real strategy reaches level 6. The author states this too.

**Two of four predictions saw a pilot.** P2 and P3 were written after the author saw a pilot's parity-arm results, 15 of 40 hidden-trials cases at level 4. The author says that they "are not blind". The bands are also wide: P3 allows 4% to 14%.

**The intervals are too narrow in places.** They treat cases as independent. In development, the zoo traps had only 22,781 distinct cases among 57,243. The confirmatory run draws data from the full seed, but its placebo seed still repeats every 1,000 cases.

**The real-bar rates mix horizons and calendars.** Every window takes 365 bars a year, although markets that close at weekends have fewer. That inflates a stock index's annual Sharpe ratio by about √(365/252), or 1.2. All ten-year windows are currency pairs, so the classes are not comparable. The author states both.

**The thresholds have no external anchor.** The author set the 3× cost margin, the DSR floors of 0.8 and 0.95, and the +0.05 Sharpe gain. Development cases tuned them. The author calls them provisional until real strategies with known outcomes exist.

**Depth and level 9 are untested.** No calibration case assessed the out-of-sample criterion, and no case reached level 9. D1 at level 4 cannot be met with three or more trials. The author states all three.

**Credit.** The paper reports its own failures in full. It gives two structural fixes, the power that each change cost, and a parity arm with ten times the false promotion. It froze the rules and deposited hashes before the run.

## Use in this repo

**The verdict already orders most of the levels.** The three labels in `open_familyoffice/evaluation/verdict.py` (protocol version 13) map onto ARL as follows:

| ARL level | What the repo does | Where |
| --- | --- | --- |
| 2, look-ahead | A planted look-ahead oracle that is not caught rejects the run. The feed never shows a rule a bar after `now`. | `oracle.py`, `docs/soundness.md` O10 |
| 3, costs | Every run pays its venue's costs. Carver's speed limit warns when costs take more than a third of the Sharpe ratio before costs. | `costs.py`, `harness_checks.speed` |
| 4 and 6, search | Candidate at a DSR of 0.95 over the ledger's trials, the same floor as ARL 6. | `verdict.DSR_LEVEL`, `trials.py` |
| 5, new alpha | Paper trade needs StepM on each trial's alpha against the benchmark at a 10% family-wise error. | `verdict.alphas` |
| 7, robustness | Paper trade needs a drawdown of at most 50%. The window after the source's date and PBO are reported, not gated. | `verdict.MAX_DRAWDOWN`, `out_of_sample.py`, `overfitting.py` |
| 8, the book | The pool score, the pool's achievable return with the unit added. | `docs/soundness.md` §6 |
| 9, live | None. Paper trading is the highest stage, which ARL caps at 8. | `tick.py` |

**Carver's limit is ARL's cost margin.** A run's return falls in a straight line with the cost per side. So costs that take at most a third of the gross return mean a break-even cost of at least 3 times the modelled cost. ARL made that a gate and lost a third of its planted single-asset edges at level 3, from 90.7% to 57.9%. The repo keeps it as a warning (#391). The paper's own numbers argue against a gate. For a weak edge, a longer record measured the thin margin more exactly, so fewer such edges passed: 29.9% after 1 year, 5.4% after 10.

**Hidden trials are the repo's weakest declaration too.** The harness is the ledger's only writer, so an agent cannot report the best run as one trial through the harness. But each recorded backtest counts trials in its scratch store (#877), and the family is the strategy's id, not the project. ARL counts trials "for the whole project". The paper shows why it matters. With a new, empty ledger, the best of 100 or 1,000 random strategies passed level 4 in 46.9% of cases. The draw's thesis, written before any test, does the work of ARL's pre-registration. The repo does not deposit its hash with a third party.

**The survivorship check is a warning, not a ceiling.** `survivorship.py` warns when a strategy reads a changing universe from a biased source. `membership.py` gives point-in-time S&P 100 members from Wikipedia from December 2008. ARL found its survivor-universe trap promoted in 1,169 of 2,692 parity cases, because the declared universe file switched the check off. The repo's members come from Wikipedia's revisions, not from the author, so that path is closed here.

**The calibration matches `papers/evaluator-calibration`, except for the traps.** That paper planted edges and nulls, with Wilson intervals, as ARL does. It paper-traded 1% to 7.5% of the best edgeless trials, and 1% to 3.3% with costs. It found an IR of 1 in 52% of replicates after 10 years, and 31.5% with costs. It calibrated `verdict.judge` on synthetic return series, not the harness on rules. So it has no traps: no centred window, no survivor universe, no regime decay, and no hidden search. And it has no parity arm. ARL's lesson is that a low false-promotion rate can come from what the traps fail to declare. #3282 builds traps as specs and runs them through `harness.evaluate`, in a silent and a parity arm.

**The 29.0% power figure is not a rejection rate for the repo.** ARL's level 6 asks for a DSR of 0.95 on a net Sharpe ratio, the repo's candidate gate. Its 29.0% pools four edge sizes and four lengths. A Sharpe ratio of 1 over 10 years reached ARL's level 6 in 38.0%. The repo's paper found an IR of 1 in 52%. The two are not comparable: the repo's edge is an information ratio over a benchmark, and its trials correlate at 0.8. Both say that a modest edge needs about ten years of daily data to pass.

**A question for the maintainer.** Should a unit that skipped a check report it as not assessed, as ARL does? An example is a unit with no source date, which has no window after it. Today such a check is absent from the record. Showing it changes the record, not the rule, so it would need no `PROTOCOL_VERSION` bump.

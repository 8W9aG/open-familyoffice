# Do Large Language Models Chase Trends? Look-ahead-free daily forecasts of the Nasdaq-100

**Citation.** Yujing Liu (Georgia Institute of Technology). "Do Large Language Models Chase Trends? Evidence from Look-Ahead-Free Daily Forecasts of the Nasdaq-100." Preprint, [arXiv 2612.04972](https://arxiv.org/abs/2612.04972), v1, 3 December 2026. Preprint, no venue given. Code: [yujingliu923/llm-trend-extrapolation](https://github.com/yujingliu923/llm-trend-extrapolation). Prices come from FRED's NASDAQ100 series through a script in the repository. The news archive and the request logs are licensed text, so the author does not release them. No funding is stated. The author says Claude helped write the harness, the analysis code and the text, and that Codex drafted an earlier version. The main run cost $76.87 in API fees.

**Status.** **Planned.** #1970 would add the paper's scramble test for every request that a language-model strategy sends. `scoring.py` already has the paper's interval score, and `docs/soundness.md` O10 already counts only evidence after a model's release.

**Read.** Read on 2026-12-04 from arXiv v1, HTML, through a `web-fetch` subagent. It read Sections 1 to 8 and Appendices A to E in the source's own text, in three slices by offset. It checked each number below against that text. Nobody saw the figures (only their captions), the PDF or the code repository.

## Summary

**Claim.** Language models that forecast a stock index extrapolate the latest return, although realised returns don't continue it. Their 80% intervals cover too little, and no model beats a no-change forecast or buy-and-hold.

**Method.**

- **A prospective test.** Five models, all released before 2 September 2025, forecast the Nasdaq-100 on each of 310 trading days, from 2 September 2025 to 23 November 2026. The models are GPT-5 mini, Gemini 2.5 Flash, Qwen3-235B-A22B Instruct-2507, DeepSeek-V3.1 and GLM-4.5-Air. A gate refuses any model released on or after the start, by release date, not by stated knowledge cutoff.
- **The prompt.** A history of 5, 20 or 60 days, in one of three framings. "Masked" calls the series "Asset A", rebased to 100, with no dates. "Named" gives the index with its dates and levels. "News" adds a search tool over 110,418 headlines and summaries, gated by time.
- **The forecast.** Each reply gives a point forecast and the 10th and 90th percentiles at 1, 5 and 21 trading days. There are three samples a day in the masked and named framings, and one in the news framing. Of 32,550 requests, 32,527 replies parsed.
- **The scramble test.** Before each run, every price after day d and every news item not visible on d is replaced by random values. The prompt, the tool results and a mock forecast for d must be byte-identical. Two negative controls, a leaky news cutoff and a price view that keeps future closes, must fail, and do.
- **Leakage probes.** Each model, without tools, gives the index's close on 15 dates in the window, and on each month of 2024.
- **Measures.** A regression of the forecast return on the latest return and the gap to the 200-day average. Lag weights with a geometric decay. Coverage and the interval score at α = 0.2. Out-of-sample R², MAE skill and hit rate against a no-change forecast.
- **Benchmarks.** No change for points. For intervals, a "no-trend rule": 0 ± 1.2816 σ_W √h, with σ_W from the returns in the prompt. For trading, buy-and-hold, and the sign of the last return and its negative.
- **Trading.** Long the index for one day when the one-day forecast is above the close, short when it is below. Costs are 5 bp a unit of position change, with a second run that trades one day late.
- **Statistics.** Newey–West errors, Diebold–Mariano tests on score differences, Pesaran–Timmermann for direction, and a block bootstrap for half-lives. Holm for 10 framing contrasts, and Bonferroni for the trading rules. Before the run, three measures were named primary: the trend coefficient, the lag decay and 80% coverage. All other measures are exploratory.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| One-day forecast on the latest return, 45 cells | cells positive, and significant | 41 and 39 |
| The same regression on realised returns | coefficient (SE) | −0.083 (0.068) |
| Median trend coefficient, one day | history of 5, 20, 60 days | 0.186, 0.082, 0.077 |
| History of 5 days, median coefficient | 1, 5, 21 days ahead | 0.19, 0.80, 2.26 |
| Forecast error on the latest return, one day | cells positive | 44 of 45 |
| Lag weights, one day, 41 uncensored cells | median half-life | 1.8 sessions |
| 80% intervals, median coverage | 1, 5, 21 days ahead | 67%, 60%, 57% |
| 80% intervals, 135 cells | cells that reach 80% | 5 |
| Interval score against the no-trend rule | median ratio, 1, 5, 21 days | 1.12, 1.23, 1.29 |
| The same, 45 cells | significantly worse, 1, 5, 21 days | 39, 43, 28 |
| Intervals moved to centre on zero, 21 days | median coverage, rule's coverage | 70%, 74% |
| One-day point forecast against no change | cells where no change has lower MAE | 43 of 45 |
| Diebold–Mariano against no change | cells significantly better | 0 |
| One-day direction | median hit rate | 51.6% |
| Buy-and-hold, news framing | return a year, Sharpe | 10.3%, 0.55 |
| Best rule, GPT-5 mini, 20 days, news | return a year, Sharpe, excess t | 17.4%, 0.85, 0.24 |
| The same rule | Sharpe after 5 bp, Sharpe one day late | 0.55, 0.12 |
| All 45 trading rules | Sharpe above buy-and-hold | 13 |
| Named to news framing, Qwen3 | change in trend coefficient (z) | +0.139 (5.8) |
| Leakage probe, GPT-5 mini | median error in the window, naive last close | 33.8%, 10.2% |
| Leakage probe, before release, five models | median error | 0.8% to 8.8% |

## Where the claims go beyond the evidence

**One index, one path.** The author says so. There are 310 days with three drawdowns, and only about 14 independent monthly outcomes at 21 days.

**Budget-tier models.** All five are small or low-effort models. The family, the reasoning setting and the provider are not crossed, so the paper can't say which one causes a difference. "Large language models" in the title is wider than five budget models.

**No correction across the 45 cells.** The trend and accuracy tables count significant cells with no correction for 45 tests. The primary measures were named before the run, which limits the problem. The trading rules and framing contrasts have corrections.

**No random-signal null.** The benchmarks are rules, not a shuffled forecast or a random signal. A no-change forecast and buy-and-hold are strong nulls here, so the omission matters little for the negative result.

**The trading is optimistic.** Each rule trades at the close that the forecast reads, which the author calls optimistic. The one-day-late Sharpe of the best rule falls from 0.85 to 0.12. No slippage, financing or borrow costs are charged.

**The Gemini probe is inconclusive.** Gemini answered only 8 of 15 probe dates in the window. Its error there, 14.3%, is near the naive 15.2%.

**Small inconsistencies.** The window ends on 23 November 2026 in the abstract, but on 24 November in Table 7's caption and the code section. The abstract counts 32,527 forecasts, which are parsed replies of 32,550 requests.

**Credit.** The author names the primary measures before the run, and labels the rest exploratory. The scramble test has negative controls that are shown to fail. The leakage probes show recall before release, which makes the absence of recall in the window informative.

## Use in this repo

**The interval score matches.** `open_familyoffice/evaluation/stats/scoring.py`'s `interval_score` is the paper's equation 5. `scoring.compare` gives the Diebold–Mariano test with Newey–West errors that the paper uses. So a stated interval forecast is testable here as written.

**The release gate matches O10.** `docs/soundness.md` O10 counts only evidence after a model's release, and `verdict.py`'s `LEAKAGE` note asks for a longer paper test. The paper's gate is the same rule, applied before the test starts. Its probes show why: four models recalled 2024 closes within 9%, but missed the window by 22% to 34%.

**The scramble test is the missing check.** The harness plants a look-ahead oracle in the data (O10). It does not check what a strategy sends to a model. The paper's test compares the request at d with one built from scrambled future data, byte for byte. #1970 adds it, with the paper's two negative controls. No registered strategy calls a language model yet, so it guards the first one.

**The benchmark is what the model sees.** The no-trend rule uses only the volatility in the prompt, and it beats every model's intervals. A forecast strategy here should be scored against such a rule, built from the same inputs, as well as against buy-and-hold. The verdict already charges buy-and-hold the same costs (#261).

**Knowing the asset adds little.** Naming the index changed the trend coefficient for one model in five. Adding news raised it for two models and lowered it for one. This supports masked inputs as a cheap first check, but `ktd-fin.md` shows that masking alone doesn't stop recall. So a forward test after release stays the evidence that counts.

**The trading result agrees with the verdict.** No rule beat buy-and-hold after sampling error, and 13 of 45 rules had a higher Sharpe. Under `verdict.py`, StepM across the trials and the deflated Sharpe ratio would reject the best of 45 rules with an excess t of 0.24.

**For the maintainer.** None. The paper supports O10 as it stands and needs no change to the decision rule.

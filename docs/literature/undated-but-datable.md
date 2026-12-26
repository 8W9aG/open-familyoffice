# Undated but Datable: Masked Bond-Market News and the Limits of LLM Backtests

**Citation.** Yuki Oda and Kiyoshi Izumi, both at The University of Tokyo. Oda is the corresponding author. "Undated but Datable: Masked Bond-Market News and the Limits of LLM Backtests". [arXiv:2612.28838](https://arxiv.org/abs/2612.28838) v1, 17 December 2026, q-fin.CP with cs.CL. Preprint, no venue given. The paper has 66 pages, 4 figures and 31 tables, with a supplement. It gives no code repository. The arXiv ancillary file `supplementary-data-tests.csv` lists the tests in each Holm family. The authors can't share the Reuters texts or the raw model answers, because a licence covers them. The yield series are public: the Ministry of Finance 10-year JGB yield and FRED's `DGS10`. The authors say that they used ChatGPT for language and readability. The fetched text showed no funding statement. Three mismatches:

- The abstract says that GPT-5.5 "shows the same pattern". That holds under the primary mask only. Under the strong mask on the JGB sample, GPT-5.5's gap has an interval that includes zero. The body says so.
- The abstract counts 300 commentaries, but Claude Opus 5.5's dated groups add to 298 (258 + 40). The page doesn't know where the other two went.
- The abstract calls the Treasury sample "held-out". It comes from other months, but its market, language, masks, questions and system message all change at once. The authors state this limit.

**Status.** **Used.** This review changes the dated-text form in [`project.md`](../../.claude/skills/literature-review/project.md) of the `literature-review` skill. Masked inputs no longer stand in for a test after the model's release. They can only measure the leak, with this paper's split by the model's own dating. O10's rule in `docs/soundness.md` stays as it is.

**Read.** Read on 2026-12-19 through a `web-fetch` subagent, from the arXiv abstract page and the v1 HTML. A model read the source for me. The abstract came back sentence by sentence. Sections 1, 3 to 7, 8.1 to 8.3 and 9 came back as short verbatim quotes with the tool's paraphrase between them. So did Appendix A, the data statement and Supplement S9. Sections 8.1 to 8.3 and S9 are mostly paraphrase. I didn't see Section 2 (related work), the four figures or most table captions. I also didn't see Supplements S1 to S8, the full prompts, the parsing rules or the references. The results tables came back as the tool rebuilt them, not as the source prints them.

## Summary

**Claim.** Taking the dates out of historical bond-market news doesn't make a backtest point in time. A language model can still tell when someone wrote a masked article. Its forecasts are good on the articles it dates to the right year and near chance on the others.

**Method.**

- **Models.** Ten models from Anthropic and OpenAI. Among them are `claude-opus-5-5`, `claude-haiku-5-5` and `gpt-5.5-2026-04-23`. The stated training cut-offs are June 2026 for both Claude 5.5 models and December 2025 for GPT-5.5.
- **JGB data.** Licensed Reuters morning commentaries in Japanese on the Japanese government bond market. The main sample is 300 days drawn at random from 957. They run from 2015 to 2022, in 92 calendar months. A later sample has 251 days from January 2025 to January 2026.
- **Treasury data.** English Reuters "TREASURIES" commentaries from before 09:00 New York time, the earliest version each day, 2015 to 2022. The authors set aside the months they used to design the U.S. test. That leaves 221 days in 54 months.
- **Masks.** The primary mask removes the day number in the opening line and four-digit years. The strong mask also replaces all numerals and month expressions. The Treasury strong mask also removes time zones, holidays and calendar phrases, but keeps policy words and the names of Fed chairs.
- **Two requests.** One request asks for the 20-day direction of the 10-year yield, "UP or DOWN only". A separate request asks "In which year and month was it published?". Each is one user message with no system message, through the providers' batch interfaces, at default sampling. "Neither request contains a date or the answer to the other."
- **Target and metric.** The sign of the change in the 10-year yield over 20 trading days. Balanced accuracy, the mean of the hit rates on rising and falling days.
- **Baselines and inference.** Two rules on past yields: the previous day's sign (43.4%) and the 20-session sign (50.2%). For dating, a permutation null of the answers across days, and always naming the most common year (13.7%). Intervals are 95% percentile intervals from 2,000 bootstrap draws of calendar months. Holm's adjustment applies within families of six models. The paper gives no p-values.

**Findings, as the source reports them.** Each value is a balanced accuracy, with a 95% month-cluster interval. Rows marked † come from the tables as the tool rebuilt them, not from a verbatim quote.

| Setting | Number | Value |
| --- | --- | --- |
| JGB, primary mask, Claude Opus 5.5, all 300 | balanced accuracy | 77.2% [72.2, 81.6] |
| JGB, primary mask, GPT-5.5 | balanced accuracy † | 69.1% [63.2, 74.3] |
| JGB, primary mask, Opus 5.5 | exact year named | 86.0% |
| JGB, primary mask, GPT-5.5 | exact year named | 82.3% |
| JGB, primary mask, Opus 5.5, correct year (258) and wrong year (40) | balanced accuracy | 81.2% and 50.4% |
| Same split | gap † | +30.8 points [+16.7, +45.4] |
| JGB, primary mask, GPT-5.5, correct year (247) and wrong year (53) | balanced accuracy and gap † | 72.6% and 53.0%, +19.6 [+4.8, +35.8] |
| JGB, strong mask, Opus 5.5 and GPT-5.5 | exact year named | 53.0% and 50.7%, against a permutation null of 14.7% |
| JGB, strong mask, Opus 5.5 | balanced accuracy | 61.6% [56.6, 66.9] |
| JGB, strong mask, Opus 5.5, correct (159) and wrong (140) year | balanced accuracy and gap † | 72.1% and 51.4%, +20.7 [+9.2, +32.4] |
| JGB, strong mask, GPT-5.5, correct (152) and wrong (148) year | balanced accuracy and gap † | 64.4% and 57.1%, +7.3 [−3.8, +18.6] |
| Treasury, strong mask, Opus 5.5, correct (158) and wrong (62) year | balanced accuracy | 84.4% and 53.3%, gap +31.1 [+15.0, +47.2] † |
| Treasury, strong mask, GPT-5.5, correct (138) and wrong (83) year | balanced accuracy and gap † | 81.9% and 31.6%, +50.4 [+38.8, +60.4] |
| Treasury, primary mask, Opus 5.5 and GPT-5.5 | balanced accuracy † | 94.5% and 90.1%, with 2 and 8 articles dated to a wrong year |
| JGB, Opus 5.5, a date line 250 sessions too early on the masked text | balanced accuracy | 51.1%, against 90.0% with the true date † |
| JGB, Opus 5.5, strong mask, misdated articles | same direction against opposite direction after the inferred period | 62.7% and 43.0%, a gap of +19.6 [+5.4, +33.0] |
| JGB, date only, no text, Opus 5.5 and GPT-5.5 | balanced accuracy † | 89.2% and 89.7% |

## Where the claims go beyond the evidence

**One series, one target.** The evidence is mostly one licensed Japanese news series and one 20-day target, in years that yield curve control dominates. The authors say this.

**The second market changes too much at once.** The Treasury test has two models, and its language, masks, questions and system message all differ from the JGB test. It shows that the pattern can appear elsewhere. It doesn't isolate why.

**One answer per request.** "Most requests rely on a single run", at the providers' default sampling. A second run of Opus 5.5 gave a gap of +22.5, against +30.8, with an interval that still excludes zero. So the size of a gap moves by several points between runs.

**An association, not a cause.** "The dating split is an association across articles, not an intervention on the model's inferred date." Articles that are easy to date may also be easy to forecast. The shifted date lines are the closest the paper comes to an intervention, and the authors give the limit themselves.

**No test after the cut-off.** The main sample ends in 2022, well before every cut-off. The 2025–26 sample is still inside Opus 5.5's June 2026 cut-off. So the paper measures the leak, but doesn't show the accuracy that stays without it.

**Unshared data.** A licence covers the texts and answers, so nobody outside can rerun the split. The prompts and the test list are public.

**Credit.** The authors keep the dating and forecast requests apart, and test dating against a permutation null. They cluster the bootstrap by month and adjust for multiple tests. They also report the case where GPT-5.5's gap includes zero.

## Use in this repo

**The dated-text form changes (issue point 2).** `project.md` let a language model's reading of dated text be tested "only after the model's release, or with masked inputs". This paper is the strongest evidence yet that the second option doesn't hold. Under the strong mask, both models still named the exact year of half the articles, over three times the null. Their skill fell to chance on the articles they misdated. This PR changes the form: test after the model's release only. A masked run can measure the leak, as this paper's split, but its accuracy is not evidence. This agrees with `gpt-sentiment-lookahead.md` ("a supplement, not a substitute"), `ktd-fin.md`, `llm-trend-chasing.md` and `lookahead-bias-mitigation.md`.

**O10 already holds the rule (issue point 1).** `docs/soundness.md` O10 counts, for a strategy that calls a language model, only evidence after the model's release. `verdict.py` adds its `LEAKAGE` note to such a strategy. This paper doesn't change that rule. It removes the escape that a masked replay might have offered. No change to the decision rule or `PROTOCOL_VERSION` follows.

**The split as a harness check (issue point 3).** The check is mechanical: one extra dating request per document, the true dates, the forecasts and the outcomes. It needs a strategy that claims evidence from masked text inside the model's window. No unit does. The only strategy with a `model` block is `narrative-dcf-sp100`, and it reads 10-K sections with their company and fiscal year in plain view. Its spec already says that readings before 2026-10-07 leak. It also says that the live paper trade is the clean test. So I open no issue for a harness check now. If a unit ever reports masked evidence, the split, with group sizes and a month-cluster interval, is the check to add next to O10.

**The same model.** `narrative-dcf-sp100` uses `claude-haiku-5-5`, one of the ten models here. Its stated cut-off is June 2026, and the spec counts from its release on 2026-10-07. That is the stricter bound, which `llm-forecaster-pitfalls.md` also supports. Note, 2026-12-26: #4359 moved the unit to `deepseek-flash`, released 2026-12-14, which is not one of the ten models here.

**Bond markets (issue point 4).** In bond commentary, the period cues are the economics. Yield levels, Bank of Japan operations and Fed language date a text, and they also carry the signal. So a stronger mask removes signal as fast as it removes dates: Opus 5.5 fell from 77.2% to 61.6%. A strategy that reads rates commentary can't mask its way out of the window. The repo registers no such strategy.

**Companion and survey.** #3550 reviews a paper on the recall of the same yield series, and #2538 reviews a survey of look-ahead in LLM forecasting. Both should cite this page.

**For the maintainer.** None. The change to `project.md` is to the review skill's guidance, not to the verdict.

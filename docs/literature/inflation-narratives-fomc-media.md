# Tracing the Spread of Inflation Narratives

**Citation.** Eleftherios Bethmage (Goethe University Frankfurt) and Johannes Zahner (Leibniz University Hannover, and Marburg Centre for Institutional Economics). "Tracing the Spread of Inflation Narratives: The Transmission of FOMC Communication to Household Expectations via the Media". Hannover Economic Papers (HEP) dp-753, draft of 12 November 2026, 53 pages. [econpapers.repec.org/RePEc:han:dpaper:dp-753](https://econpapers.repec.org/RePEc:han:dpaper:dp-753), [PDF](https://diskussionspapiere.wiwi.uni-hannover.de/pdf_bib/dp-753.pdf). Working paper, no venue given. JEL E58, C55, Z13, G50. The authors declare no interests. They thank Bespoke Labs "for granting us academic access to the MiniCheck Python API", the classifier that the paper uses. The paper says that its online appendix holds the replication code. The PDF and the RePEc page give no link to that appendix, so the code and the labels are not released that I could find.

**Status.** **Planned.** #1866 would store the FOMC's press-conference transcripts point in time, so that a fixed-claim classifier such as the paper's can read them. The paper tests no asset price, and no code in the repo uses it.

**Read.** Read on 2026-12-03 from the PDF, extracted with `pdftotext`. I read the main text, sections 1 to 7, and the appendix tables A1, B1 to B4 and D1 in the source's own text. A web-fetch subagent read the RePEc and IDEAS pages. The figures came through as axes and labels only, with no values. I did not read appendix C (the LDA and relatio details, and Tables C1 to C4) or the online appendix, which has no link.

## Summary

**Claim.** The FOMC's press conferences give causal stories for why inflation rose, and the New York Times (NYT) repeats them within a day. In the abstract's words, "Each additional FOMC inflation narrative raises household inflation expectations by about half a percentage point through the media channel."

**Method.**

- **Narratives.** In the paper's words, a narrative "adds causality to the story". It says why events happened. The paper takes twelve backward-looking narratives for the rise in inflation from Andre et al. (2026). It keeps the six that occur in more than 1% of the FOMC's paragraphs. These are supply chains, labour shortage, the pandemic, the energy crisis, pent-up demand, and the Russia–Ukraine war.
- **Corpora.** The opening statements of all 41 FOMC press conferences from January 2019 to December 2023, in 723 paragraphs. The NYT articles of the same years that name the Fed, the FOMC, inflation or a chair. These are 15,605 articles and 491,263 paragraphs, from the NYT Article Search API, with times to the minute.
- **Labels.** Two people coded each FOMC paragraph for each narrative. "The Pearson correlation of the inflation narrative classifications between the two annotators was 0.99".
- **Classifiers.** LDA and relatio (semantic role labelling), each mapped to the labels by a lasso in sample. ChatGPT-4 Turbo, "accessed via the Web API in July 2025", given one spreadsheet of paragraphs. And Bespoke-MiniCheck-7B, a fact-checking model. MiniCheck receives one fixed claim per narrative, such as "Worker shortages have contributed to the rise in the current inflation rate." It gives the probability that a paragraph supports the claim. It is "deterministic: given the same inputs, it produces identical outputs across runs".
- **Measures.** A meeting's intensity for a narrative is the maximum MiniCheck probability over its paragraphs. A NYT article has a narrative when one of its paragraphs scores above 0.90.
- **Tests.** H1: a regression of each meeting's intensity on the NYT's articles in the 24 hours before the 14:00 ET press conference. H2: a difference in differences of NYT counts after against before, with meeting fixed effects. H3: two-stage least squares, with meeting intensity × after as the instrument for the NYT's count. The outcome is the New York Fed's Survey of Consumer Expectations (SCE), by day. Each regression has meeting fixed effects, the lagged outcome, and the count of inflation articles.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| FOMC paragraphs, 6 narratives, against the human labels | F1: MiniCheck at 0.50 / at 0.90 | 0.81 / 0.53 |
| Same | F1: ChatGPT / LDA, 50 topics / best relatio | 0.20 / 0.16 / 0.36 |
| Same, pandemic narrative | ChatGPT's positives against the human count | 78 against 11 |
| NYT inflation articles, 2019–2023 | articles with one of the six narratives | 612 of 15,605 (4%) |
| H1, all narratives, 246 meeting-narratives | intensity on pre-meeting NYT articles | 0.33 (0.05) |
| H2, all narratives, 492 observations | NYT articles: intensity × after | 0.28 (0.09) |
| H3, OLS, 636 observations | 12-month expectation on NYT articles, pp | −0.13 (0.07) |
| H3, 2SLS, press-conference day excluded, 420 observations | same | 1.67 (0.71), first-stage F 10.17 |
| H3, three narratives, 210 observations | same | 2.02 (1.14), first-stage F 5.86 |
| H3, 2SLS | 24-month / 60-month expectation | 0.70 (0.42) / −0.57 (0.67) |
| H3, 2SLS | within-respondent standard deviation | −0.98 (0.38) |
| Robustness: add 5-year breakeven, then WTI oil | NYT coefficient | 1.45 (0.62), then 1.04 (0.50) |
| Households, by degree: none / bachelor or master / doctorate | NYT coefficient | −1.50 (1.75) / 2.29 (1.02) / 2.95 (1.51) |

The headline "about 0.27 × 1.67 = 0.45 percentage points" multiplies the first stage by the 2SLS coefficient. Standard errors are in brackets.

## Where the claims go beyond the evidence

**One episode, one newspaper, one country.** The sample is the inflation surge of 2021 to 2023, with 41 press conferences and the NYT alone. The narratives are nearly absent before the pandemic and in 2023. The authors argue that the NYT stands for other outlets around a meeting, but they don't test a second paper.

**The narratives were chosen from the whole sample.** The six narratives are the ones that occurred most often in 2019–2023. The Russia–Ukraine narrative could not exist before February 2022. That is fine for a description, but a rule built this way would have look-ahead.

**The NYT labels are not checked against people.** The paper scores the classifiers on FOMC paragraphs only. On the NYT, the authors read "more than 300 articles classified as containing no narrative" and found none, which checks false negatives only. They then use the 0.90 cut-off, whose F1 on the FOMC is 0.53 and whose sensitivity is 0.38, not the 0.50 cut-off that scored best.

**The instrument is weak, and the paper argues its exclusion but does not test it.** The preferred first-stage F is 10.17, at the usual limit, and the three-narrative F is 5.86. The paper gives no weak-instrument intervals. The IV estimate is 1.67 against an OLS estimate of −0.13. One article moving the mean expectation by about one standard deviation of the sample is a large effect. The exclusion rests on households knowing little about the Fed.

**The baselines are weak.** The paper fits LDA and relatio in sample to six rare labels. ChatGPT receives a whole spreadsheet in one prompt. Neither shows what a well-prompted LLM per paragraph would do.

**The text doesn't always agree with its tables.** The introduction says the effect is "concentrated among university graduates". Table 12 shows the no-degree estimate as −1.50 with a standard error of 1.75, so it is not distinguishable from the graduates' 2.29. Table 12 gives its clustering of standard errors, but Tables 9 and 10 don't. Dropping the press-conference day removes 216 of 636 observations, which is 6 × 36, not 6 × 41. The paper doesn't explain this. That last point is my own count.

**No correction for many tests.** The paper reports per-narrative columns in each of H1, H2 and H3, and three household splits, with no correction.

**The models read text from inside their training window.** ChatGPT-4 Turbo in July 2025 and MiniCheck read 2019–2023 text. A model may know which stories later mattered. This matters less for labelling than for forecasting, and the paper doesn't discuss it.

**The authors state some limits.** They say the press-conference day is a mixed treatment, and they report results with it and without it. They also call the three-narrative estimate "less reliable", and say that a train–test split left "too few test observations". They state that the effect comes from well-educated, financially literate households.

## Use in this repo

**It tests no price.** The outcome is a household survey. Breakevens, WTI oil and the S&P 500 enter only as controls in Table D1. So the paper gives no rule for the FOMC strategies (`pre-fomc-drift.md`, `fomc-window-tlt`, `metals-fomc-statement`). It also doesn't bear on `commodities-breakeven-trend`, which reads `fred.T10YIE` and whose backtest verdict is "rejected".

**The method fits one of the testable forms: a model's reading of dated text.** MiniCheck checks a claim written before the test against a paragraph, and it is deterministic. That meets the first rule in `narrative-economics.md`: fix the narrative before the test period. It doesn't meet the second rule for 2019–2023, because the model came later. A test here would use only text after the model's release, as `gpt-sentiment-lookahead.md` and `llm-lookahead-test.md` require. The paper doesn't give MiniCheck's release date, so a test must find it first.

**The repo lacks the text.** The macro calendar stores each statement's time (`fomc.statement`, 14:00 ET since 2013), but no words. #1866 would add the press-conference transcripts, each known from when the Fed published it. The paper's figure puts the press conference at 14:00 ET. The Fed starts it at 14:30 ET, 30 minutes after the statement. So the dataset must take its time from the Fed, not from this paper. #1400 adds other Fed events to the calendar, but it stores times, not text.

**Word counts are not narratives (#812).** Only 4% of the NYT's inflation articles carry one of the six causal stories. The authors leave dictionaries out, because they find them "dominated by noise" for central-bank text. GDELT's counts (#963) and the emotion measures that #812 proposes count words. They can measure tone or attention, but not a causal story. I record this on #812.

**What the paper doesn't change.** The project's decision rule and harness stay as they are. Household expectations are not a repo subject, and the SCE is not a registered dataset.

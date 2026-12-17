# Financial Versus Industry Comparables: Evidence from Deep Learning and AI

**Citation.** Jiannan Jiang (Department of Economics), Travis L. Johnson and Donal O'Cofaigh (McCombs School of Business) are all at The University of Texas at Austin. "Financial Versus Industry Comparables: Evidence from Deep Learning and AI". [arXiv:2612.05014](https://arxiv.org/abs/2612.05014) v1, 3 December 2026, cs.LG with cs.CE and q-fin.PR. Preprint, no venue given. The paper links no code or data. Quent Capital, the Langston Wealth Management Center and the AIM Investment Center fund the work. The data is CRSP, Compustat quarterly, I/B/E/S and the WRDS Financial Ratios Suite, through WRDS, and the Hoberg–Phillips text networks. One mismatch: the front matter says November 2026, against 3 December 2026 on arXiv.

**Status.** **Used.** #1976 tested the simple form of the idea on `sec-xbrl` ([the study](../analyses/financial-comps.md)). It took the 5 nearest firms on seven 10-K ratios, on the S&P 100 from 2010 to 2026. They fit log P/S with a mean R² of 0.225 and log P/B with 0.262. Industry comps give -0.052 and -0.229. The `comps` rule operator and the strategy `financial-comps-sp100` use it (#2533). That strategy holds the 10 members most below their comps' log P/S each quarter. From 2010 to 2026 it returns 10.9% a year with a Sharpe ratio of 0.53, against 0.79 for 1/N of the universe. Its alpha on the Fama–French five factors and momentum is near zero. The paper's own model needs 78 quarterly Compustat items, which the repo does not have.

**Read.** Read on 2026-12-04 through a `web-fetch` subagent, from the arXiv abstract page and the HTML of v1, in three fetches by offset. A model read the source for me. It read these parts in the source's own text: the abstract, Sections 1 to 5 and the conclusion. It also read Tables 1 to 5, Tables A1 and A2, and Appendix A.1 to A.2.5. The rest of the appendices came back only as a summary. These include the hyperparameters (Table A5), the baselines' details (A.7), the LLM scoring (A.10) and the choices on one fold (A.11). It didn't see the figures, only their captions, or the PDF.

## Summary

**Claim.** Comparable firms chosen on financial similarity value a firm far better than comparable firms from the same industry. A transformer, Forma-Comps, learns that similarity from the financial statements. Its comps rarely share the target's industry. Language models pick comps from the same industry, and do no better than simple heuristics.

**Method.**

- **The model.** Forma-Comps maps "quarterly history for 78 financial statement items and an industry indicator into a 16×1 vector z". The comps of a firm are the K firms with the nearest z. The loss trains the distance between two firms' z to match the gap between their log multiples. The architecture is the Forma model of Johnson et al. (2026). Johnson et al. tuned its hyperparameters before 2010. Each December the model trains again on the 40 quarters before it.
- **The inputs.** 72 Compustat quarterly items and 6 sums of them, 12 quarters of each, scaled by firm size and standardised. A Fama-French 48 industry code is one more input. The data is Compustat's `fundq`, not XBRL.
- **The timing.** A quarter is usable at the end of the month of its first filing, and never sooner than four months after the period ends. The authors say the results "are therefore not strictly point-in-time": the values come from one 2025 extract, so restated values enter at the first filing.
- **The sample.** US common stocks from 2000 to 2025, without financial firms (SIC 6000 to 6999). The test is 192 monthly cross-sections, January 2010 to December 2025. Firms go into five folds by a hash. The models train on four folds, and the paper scores them on the fifth.
- **The target and the metric.** Log P/B, P/E, P/S and EV/EBITDA. The estimate is the equal-weighted mean of the comps' log multiples, with at most K comps, K from 2 to 20. The R² of each month is 1 − Σ(y − ŷ)² / Σ(y − ȳ)², averaged over the 192 months.
- **The baselines.** The simple ones are the industry median and mean (GICS3), and industry with size, profitability or sales growth. Others are the Hoberg–Phillips text networks and Bhojraj and Lee's warranted multiple. The learned ones are a gradient-boosting model of Geertsema and Lu, ridge regression, a neural network and gradient boosting on the full statements.
- **The language models.** Four frontier models, with no tools, read anonymised statements, the industry and the date. Each lists 40 US public comps. The paper scores only 2025: 8,424 firm-months of 751 firms.
- **The return test.** Fama-MacBeth regressions of the next return on the gap between the firm's multiple and its comps'. The controls are size, momentum and the last month's return, with Newey–West errors.

**Findings, as the source reports them.** Means over the four multiples, out of sample, unless the setting says otherwise.

| Setting | Number | Value |
| --- | --- | --- |
| Industry median comps | R² | 14.7% |
| Industry and profitability comps | R² | 32.5% |
| Warranted multiple | R² | 22.0% |
| Text-network comps (TNIC, ETNIC) | R² | 20.2%, 21.5% |
| Ridge regression | R² | 50.9% |
| Neural network | R² | 64.9% |
| Gradient boosting | R² | 66.4% |
| Forma-Comps | R² | 68.8% |
| Forma-Comps, P/B, P/E, P/S, EV/EBITDA | R² | 62.5%, 69.5%, 80.6%, 62.5% |
| Forma-Comps, each year 2010–2025 | R² | 66.6% to 71.5% |
| Forma-Comps, K = 2, 5, 10, 20 | R² | 62.0%, 67.0%, 68.4%, 68.8% |
| Forma-Comps, comps only within GICS3 | R² | 49.2% |
| Forma-Comps, no industry input | R² | 69.1% |
| Forma-Comps comps in the target's GICS3 industry | share | 11% (3% for a random firm) |
| Language-model comps, 2025 | R² | 24.9% to 29.1% |
| Forma-Comps and industry with profitability, 2025 | R² | 66.9%, 29.7% |
| Language-model comps in the target's GICS3 industry | share | 62% to 66% |
| Language models, anonymised target | firms named | 82% to 87% |
| Forma-Comps comps one year later | R² | 39.3% |
| Valuation gap, next quarter, mean of four multiples | Fama-MacBeth slope | 0.009 (t = 2.91) |
| Valuation gap, next year, mean of four multiples | Fama-MacBeth slope | 0.029 (t = 2.19) |
| P/B and P/S gap, next quarter | slope | 0.013 (t = 2.90), 0.017 (t = 4.69) |
| P/B and P/S gap, next year | slope | 0.043 (t = 2.45), 0.066 (t = 4.81) |
| All multiples | firm-months, held-out firms | 124,657, 1,392 |

P/E and EV/EBITDA gaps did not predict the next quarter's return. The paper says that prices close about 3% of the gap in a year.

## Where the claims go beyond the evidence

**Each method's best specification is chosen on the reported sample.** Table 1 takes K and the industry rule "separately for each multiple". That is the best of 20 specifications, chosen on the data it reports. A summary of Appendix A.11 says other choices were also made on the reported fold, and that the Newey–West errors don't allow for this. The gap of 68.8% against 32.5% is too large for this choice to explain. But the gap of 68.8% against 66.4% for gradient boosting is not.

**Not point-in-time.** The authors say so. One 2025 extract gives restated values from the first filing, and the scaling uses the held-out fold and some later filings. These biases help every learned method, so the ranking may hold, but the levels are too high.

**The return test is not a strategy.** It gives slopes, not a portfolio. There is no long-short return, no alpha against a factor model, no Sharpe ratio, no turnover and no cost. Only two of the four multiples predict returns. The slopes are small: a gap of one log unit predicts 1.7% in a quarter for P/S.

**The paper tests the language models inside their training data.** The authors say so: 2025 "precedes these models' knowledge cutoffs". The models named 82% to 87% of the anonymised firms. So the test measures what a model chooses when it knows the firm, not what it would choose out of sample.

**No random or simple-distance null.** A random firm gives the 3% industry share, but no R² for random comps or for nearest neighbours on a few ratios. Ridge, at 50.9%, is the simplest learned baseline. So the paper does not show how much of the gain needs a transformer.

**One market, no financial firms.** US common stocks only, with no banks or insurers.

**No code or data.** The authors release neither the model nor the comps lists, and the inputs need a licence.

**Credit.** The authors state the point-in-time limit and the in-sample language-model test plainly. They hold out firms, not only months. They report every year, every size and tenure bucket and the persistence of comps. They test the industry input by taking it out, which showed that it adds nothing.

## Use in this repo

**The 78 items are not on `sec-xbrl` (point 1).** `registry/datasets/sec-xbrl.yaml` has about 30 fields, most of them annual, and only revenue, diluted EPS and dividends per share each quarter. Its values are point-in-time, each public the day after its filing. That is stricter than the paper's timing. But XBRL starts in about 2009, so twelve quarters of history start in about 2012. The repo has no industry code. The EDGAR submissions file that `open_familyoffice/data/markets/fetchers.py` already reads gives each filer's SIC code, but only the current one.

**It fits multiples, and predicts returns only weakly (point 2).** The paper's main result is a better estimate of a firm's multiple, which is a valuation tool, not a signal. The return test gives a small slope for P/B and P/S, with no portfolio and no cost. Prices closed about 3% of the gap in a year. So a strategy from it is a hypothesis, and the paper doesn't test it. A screen on the gap would turn over slowly, since comps persist, so costs would be small. That is a point for a test, not evidence of a profit.

**A simple test first (point 3).** #1976 takes nearest neighbours on a few ratios from `sec-xbrl`, as filed, against industry comps from the SIC code. It reports the R² of each for P/S and P/B by the paper's Eq. 2. Only if the financial comps fit better does it build one strategy, which counts as one trial (#7). The universe is the S&P 100 with its departed members, about 150 firms, against the paper's 1,400 held out. So the comps are fewer and less close, and the test is harder for the financial comps.

**How it fits the value screens.** `graham-defensive-count` scores Graham's tests and earnings yield on `sec-xbrl`, and its verdict is `rejected`. #806 and #811 plan the Greenwald and Piotroski screens. Those screens ask whether a firm is cheap against fixed rules. Comps ask whether it is cheap against similar firms. The paper's result says that "similar" should mean similar statements, not the same industry.

**The language models (point 4).** Under the form of "a language model's reading of dated text" in `.claude/skills/literature-review/project.md`, the paper's test fails the rule. 2025 is before the models' cut-off, and the models named most of the firms. `lookahead-bias-mitigation.md` and O10 in `docs/soundness.md` say the same: count only evidence after the model's release. So the result that language models choose poor comps is not yet a clean result.

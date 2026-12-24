# Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation

**Citation.** Sohom Mandal (Northeastern University, Toronto, and the Rotman School of Management, University of Toronto). "Does News Sentiment Add to Return Forecasts? A Leakage-Controlled Walk-Forward Evaluation with Market-Aligned Labels". [arXiv:2611.40394](https://arxiv.org/abs/2611.40394) v1, 30 November 2026, q-fin.TR. Preprint, no venue given. The code is at [github.com/sohomiitb/News_Impact_Forecasting](https://github.com/sohomiitb/News_Impact_Forecasting). The headlines come from the FNSPID dataset (Dong et al., arXiv:2402.06698). The paper doesn't name its price source. It states that it had no external funding. It gives no disclosure of tool or LLM use. The authors, date and title agree with #1021's digest.

**Status.** **Planned.** The paper is a prior null result for #812's emotion tests, which `docs/emotions.md` defines. No code here uses it, and it suggests no new work. The point-in-time rules of `open_familyoffice/data/macro/emotions.py` are already stricter in time and looser in lag, as *Use in this repo* shows.

**Read.** Read on 2026-12-03. A web-fetch subagent read the abstract page and the HTML text of v1. It read the abstract, Sections 1 to 9, the statements on reproducibility and funding, and Tables 1 to 6. It returned short quotes and the table values, and paraphrased the rest. So this page's numbers come from the tables, through a model's report. I didn't see Figures 1 to 7, and I didn't read the code.

## Summary

**Claim.** Lexicon sentiment from headlines, aligned with the market's sessions so that no later news leaks in, doesn't improve next-day return forecasts for NVDA or JPM. The paper calls its headline finding "negative". No model beats a zero-return forecast with statistical confidence on the pooled sample.

**Method.**

- **Assets and dates.** NVDA and JPM, with daily adjusted prices. The tests use the news window only: from December 2016 (NVDA) and September 2018 (JPM) to 10 June 2020.
- **News.** 4,843 headlines from FNSPID: 2,021 on NVDA and 2,822 on JPM. 99.6% have a date only, with no time of day.
- **Sentiment.** VADER's compound score, a fixed lexicon, averaged over each session's headlines.
- **Alignment with the market.** A headline at or after 16:00 ET, or on a weekend or holiday, goes to the next session. A headline dated session s is not used until the close of session s+1. On a session with no news, the score decays with a half-life of three sessions. The paper fixed the lag, the half-life and the thresholds before the tests.
- **Target.** The next day's close-to-close return. A second task labels each day positive, negative or neutral, by the three-day return over a sector ETF (SOXX for NVDA, XLF for JPM).
- **Models and baselines.** A random walk (zero return), the historical mean, AR(1), ridge regression and LightGBM. Ridge and LightGBM run on ten technical features, with and without two sentiment features. The classifiers are the majority class, a VADER sign rule and logistic regression.
- **Walk-forward.** Two expanding folds: July to December 2019, and January to June 2020. Each fold refits on its training rows only, and purges the last three rows, whose targets overlap the test.
- **Tests.** Diebold–Mariano tests with the Harvey–Leybourne–Newbold correction. 95% intervals from a paired moving-block bootstrap, with blocks of 10 and 2,000 resamples. LightGBM averages five seeds.
- **Trading.** Long or short by the sign of the forecast, with 5 bp a side on each change of position.

**Findings, as the source reports them.** Mean squared errors are ×10⁴. The change is against the model without sentiment, or against the random walk.

| Setting | Number | Value |
| --- | --- | --- |
| Both stocks, random walk | MSE | 11.408 |
| Both stocks, ridge, technical only | MSE | 11.327 |
| Both stocks, ridge, with sentiment | MSE | 11.322 |
| Both stocks, LightGBM, technical only and with sentiment | MSE | 11.555 and 11.577 |
| Both stocks, ridge, sentiment added | change in MSE, DM p-value | −0.05%, 0.748 |
| Both stocks, LightGBM, sentiment added | change in MSE, DM p-value | +0.18%, 0.784 |
| Each stock, ridge or LightGBM, sentiment added | DM p-values | 0.609 to 0.773 |
| Both stocks, ridge with sentiment against the random walk | change in MSE, DM p-value | −0.75%, 0.141 |
| NVDA, AR(1) against the random walk | change in MSE, DM p-value | −2.15%, 0.010 |
| NVDA, ridge with or without sentiment, against the random walk | DM p-value | 0.008 |
| Both stocks, classification, majority class | accuracy, balanced accuracy | 0.744, 0.333 |
| Both stocks, logistic, technical only and with sentiment | balanced accuracy | 0.355 and 0.372 |
| Both stocks, VADER sign rule | balanced accuracy | 0.308 |
| NVDA, ridge technical, sign rule, 5 bp | return, Sharpe, trades | 310.7%, 2.98, 9 |
| NVDA, buy and hold | return | 126.1% |
| JPM, ridge with sentiment, sign rule, 5 bp | return, Sharpe | −48.6%, −1.13 |

## Where the claims go beyond the evidence

**Two stocks, two windows and one lexicon.** The null holds for VADER on NVDA and JPM headlines, mostly in 2019 and the first half of 2020. The title asks about news sentiment in general. A finance lexicon, a language model or full text could differ. The author names each of these limits.

**A null with little power.** About 236 test days a stock can't detect a small gain in MSE. The DM p-values near 0.7 show no effect, but they don't bound one. The paper gives intervals for some comparisons, but it doesn't state the smallest effect that the test could detect.

**The date-only headlines force a long lag.** 99.6% of headlines have no time of day. So the model reads a headline one full session late, and loses any reaction within the day by design. The null is about news one day old, not about news as it arrives.

**No multiple-testing adjustment for the NVDA gains.** AR(1) and ridge beat the random walk on NVDA alone (p = 0.010 and 0.008). That is one stock of two, among many comparisons. The author calls these results "suggestive" and states that the paper makes no adjustment for multiple tests.

**The trading figures don't support a strategy.** The NVDA ridge rule made nine trades, so its 310.7% is mostly long exposure to a stock that rose 126.1%. The author states that the figures are not evidence of a tradable strategy.

**Internal inconsistencies.** The abstract gives 476 pooled test days, 238 a stock. Table 1's counts give 236 a stock, and Table 5's accuracies agree with 236. Table 6 gives JPM's historical-mean rule a return of −4.0% a year and a Sharpe of +0.17. Logistic regression appears in Table 5, but Section 4 doesn't define its features or settings.

**No null of its own.** The baselines are a random walk, the mean, AR(1), the majority class and a sign rule. No shuffled-sentiment or random-score feature shows how much a feature with no information changes the MSE.

**Credit.** The author released the code, fixed the choices before the tests, refit on training rows only, and purged rows whose targets overlap the test. The paper reports its null plainly. Its sentiment model is a fixed lexicon, so the model's own training data can't leak the future.

## Use in this repo

**A prior null for #812's emotion tests.** The 14 hypotheses in `docs/emotions.md` (#966) test emotion jumps at 5 and 21 trading days, against SPY. This paper tests next-day returns with polarity, not emotions. So it doesn't predict their result. It does set the prior: daily lexicon scores of headlines added nothing to a one-day forecast of two large stocks. #812's paper should cite it with Tetlock (`tetlock-media-sentiment.md`), whose next-day effect was about 8 bp.

**The alignment rule, against `emotions.py`.** The paper's labels need a lag of a full session, because its headlines have dates only. GDELT's batches have a time to 15 minutes (`registry/datasets/gdelt.yaml`). `open_familyoffice/data/macro/emotions.py` sums a UTC day's batches, and makes the day's score known at the next 00:00 UTC. That is about 19:00 or 20:00 ET on the same day. The harness then fills at the next close (`docs/soundness.md`, next-close execution). So a Monday score trades at Tuesday's close. Under the paper's rule it would trade at Wednesday's close. Both rules keep later news out. The repo's rule is shorter because its data have times, which the paper's data don't have.

**What the repo already does that the paper does.** `docs/emotions.md` wrote the emotion hypotheses before anyone read a return. The paper also fixed its choices before its tests. A day with no mention has no score here. The paper instead decays the last score. The repo's rule makes no claim about a quiet day, and a decayed score would carry old news forward. The harness charges each venue's costs (`open_familyoffice/costs/costs.py`), not a flat 5 bp.

**Language-model sentiment.** VADER has no training window, so the paper avoids the leak that `gpt-sentiment-lookahead.md` and `llm-lookahead-test.md` measure. The GDELT measures here are dictionaries too. The paper names FinBERT and LLMs as future work. A test with either needs the rule from those pages: test only after the model's release.

**The null baseline.** The paper's missing shuffled-feature null applies to #966 too. The harness judges each strategy against buy and hold and a multiple-testing correction across the 14 tests (#7). The open #1535 asks for a null matched to time in market. An emotion-jump strategy is in the market only on days after a jump, so that null bears on it. I put this note on #812, not in a new issue.

**No follow-up issue.** The paper suggests no method that the repo lacks. Its alignment rule is weaker than the repo's for data with times, and its tests are the same kind that the harness runs.

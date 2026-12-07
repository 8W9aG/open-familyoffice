# Twitter mood predicts the stock market, and the attempt to repeat it

**Citation.** Johan Bollen and Huina Mao (School of Informatics and Computing, Indiana University Bloomington), and Xiao-Jun Zeng (School of Computer Science, University of Manchester). "Twitter mood predicts the stock market". *Journal of Computational Science* 2(1), March 2011, pp. 1–8, [doi.org/10.1016/j.jocs.2010.12.007](https://doi.org/10.1016/j.jocs.2010.12.007). Preprint [arXiv:1010.3003](https://arxiv.org/abs/1010.3003), v1 of 14 October 2010, the only version. The authors state equal contributions by Bollen and Mao. NSF Grant BCS #1032101 funded the work. The paper says that "All data sets and methods are available" at `terramood.informatics.indiana.edu/data`. We did not open that site.

The repeat attempt is Michael Lachanski (Princeton University) and Steven Pav. "Shy of the Character Limit: 'Twitter Mood Predicts the Stock Market' Revisited". *Econ Journal Watch* 14(3), September 2017, pp. 302–345, [econjwatch.org](https://econjwatch.org/articles/shy-of-the-character-limit-twitter-mood-predicts-the-stock-market-revisited). Its code and mood series are in a zip on that page and in the GitHub repository `shabbychef/bogbt`. Its contract with Twitter keeps the raw tweets private. Princeton's Economics Department and three Princeton funds paid for it.

Issue #812 gave the citation from memory. The authors, title, journal, volume, issue, pages and year agree with the source. The two papers name Zeng as "Xiao-Jun" and "Xiaojun".

**Status.** **Planned.** The repo has no tweets, so it can't test Bollen's rule. But #812's emotion tests apply both papers' lessons. They use a trailing window for each jump, and they adjust for all 14 tests as one family (`docs/emotions.md`). A follow-up, #1910, would flag a Sharpe ratio too high to be credible.

**Read.** Read on 2026-12-04. A web-fetch subagent read the arXiv abstract page and Econ Journal Watch's article page. It could not decode either PDF. We then took the text of both PDFs with `pdftotext`, and read it in full. That covers all of Bollen's Sections I–III, its tables and references, and all of Lachanski and Pav's main text and tables. The extraction kept table cells but lost some of their layout, so we read each table against its notes. We did not see the figures, which are images. We did not read Lachanski and Pav's appendices, their code or their data. The ScienceDirect page refused the fetch, so the journal version is not checked against the arXiv text. A model read the sources with us.

## Summary

**Claim.** Bollen, Mao and Zeng say that one mood of tweets, Calm, predicts daily changes in the Dow Jones Industrial Average (DJIA). The lead is 2 to 6 days. A neural network with Calm predicts the DJIA's daily direction with 86.7% accuracy. Lachanski and Pav repeat the work on nearly the same tweets. They find no effect outside Bollen's window, and none out of sample.

**Method, Bollen, Mao and Zeng.**

- **Tweets.** 9,853,498 tweets by about 2.7M users, 28 February to 19 December 2008. They keep tweets that match phrases such as "i feel", "I'm" and "makes me", and drop tweets with "http:" or "www.".
- **Mood.** OpinionFinder gives one positive-to-negative score a day, from 2,718 positive and 4,912 negative words. GPOMS gives six: Calm, Alert, Sure, Vital, Kind and Happy. It grows the 72 terms of the Profile of Mood States to 964 terms, from co-occurrences in Google's 2006 n-grams.
- **Normalisation.** Each series becomes a z-score with the mean and deviation of a window of *k* days before *and after* each date. The paper does not give *k*.
- **Granger test.** The dependent variable is the DJIA's daily change in points, from Yahoo! Finance. One model has *n* lags of that change, and the other adds *n* lags of one mood series. Seven series are tested at lags of 1 to 7 days, from 28 February to 3 November 2008. The text reports 342,255 tweets for that period.
- **Neural network.** A self-organizing fuzzy neural network (SOFNN) predicts the DJIA's level from three days of lags. The base input is the DJIA alone. Seven other inputs add Calm, Calm with each other GPOMS mood, or OpinionFinder. Training runs from 28 February to 28 November 2008, and the test from 1 to 19 December 2008. Inputs are scaled to [0,1].

**Method, Lachanski and Pav.** They bought from Twitter every tweet with no URL that matched Bollen's phrases, from 1 January 2007 to 31 December 2008. They start on 19 July 2007, the first date after which every day has a match: 10,670,826 tweets. Twitter users deleted about 10% of Bollen's tweets before that purchase. They score a Composed–Anxious lexicon in two ways: word counts with a tone function, and the `sentimentr` R package. They fit the same nested Granger models at lags of 1 to 5, on their full sample and on Bollen's window. Then they compare linear models and projection pursuit regression out of sample, on 40 days from 4 November to 31 December 2008.

**Findings, as the sources report them.** All numbers are from the text of the two PDFs.

| Source and setting | Measure | Value |
| --- | --- | --- |
| Bollen, Table II, Calm, lags 2 to 6 | Granger p-values | 0.013, 0.022, 0.030, 0.036, 0.065 |
| Bollen, Table II, OpinionFinder, lag 1 | Granger p-value | 0.085 |
| Bollen, Table II, Happy, lag 6 | Granger p-value | 0.081 |
| Bollen, Table II, Alert, Sure, Vital, Kind | Lowest Granger p-value at any lag | 0.952, 0.349, 0.120, 0.848 |
| Bollen, text, Calm, 1 Aug to 30 Oct 2008 | Granger p-value at lag 3 | 0.009 |
| Bollen, Table III, DJIA alone | MAPE, direction | 1.94%, 73.3% |
| Bollen, Table III, with OpinionFinder | MAPE, direction | 1.95%, 73.3% |
| Bollen, Table III, with Calm | MAPE, direction | 1.83%, 86.7% |
| Bollen, Table III, with Calm and Happy | MAPE, direction | 1.79%, 80.0% |
| Bollen, Table III, with Calm and Sure | MAPE, direction | 2.13%, 46.7% |
| Bollen, text, the test | Trading days | 15 |
| Bollen, text, chance of the direction result | Over 15 days, then over about 10.9 such periods | 0.32%, then 3.4% |
| Lachanski and Pav, Table 3.3, full sample | Lowest Granger p-value, tone series, lags 1 to 5 | 0.126 |
| Lachanski and Pav, Table 3.3, Bollen's window | Granger p-values, tone series, lags 1 to 5 | 0.078, 0.084, 0.054, 0.075, 0.029 |
| Lachanski and Pav, Table 3.6, linear, full sample | Direction out of sample, without and with mood | 60.0%, 62.5% |
| Lachanski and Pav, Table 3.6, nonlinear, full sample | Direction out of sample, without and with mood | 67.5%, 57.5% |
| Lachanski and Pav, text | Models estimated in their Granger section | 1,155 |
| Lachanski and Pav, citing Pav (2012a) | Sharpe ratio if 86.7% held at all times | above 8 |
| Lachanski and Pav, text | Google Scholar citations of Bollen, 24 April 2017 | 2,514 |

Lachanski and Pav report that the Derwent Capital Markets fund, which hired Bollen and Mao as consultants, closed in less than a year. Its assets sold for about GBP 120,000.

## Where the claims go beyond the evidence

**Two accuracies for one result.** The abstract and the chance calculation say 87.6%. Table III and the text say 86.7%, which is 13 of 15 days. We report 86.7%.

**Fifteen test days, chosen by the authors.** The test is 1 to 19 December 2008. The authors chose it for its "stabilization of DJIA values" after the autumn's crash. Lachanski and Pav show that its daily changes have light tails, which makes a low MAPE easier.

**The chance calculation is the probability of exactly 13 of 15.** It gives 0.32%, but "at least 13 of 15" is about 0.37%, as Lachanski and Pav state. The correction for about 10.9 periods does not count the eight inputs or the choice of window.

**Many tests, with no correction.** Table II holds 49 Granger tests: seven series at seven lags. The paper marks p below 0.1 as significant. A Bonferroni correction at 0.05 would need p below about 0.001, and no cell reaches that. The lags overlap, so the tests are not independent, but the paper corrects for none of them.

**The normalisation reads the future.** Each z-score uses a window of days after its date. Lachanski and Pav show by simulation that this can make mood seem to predict the DJIA when the DJIA moves mood. Bollen did not z-score the network's inputs, but scaled them to [0,1] over training and test together.

**The sample is not stated clearly.** The paper collects 9.85M tweets but tests 342,255, with no rule for the subset. Footnote 8 says the Granger series has 64 days. Lachanski and Pav count 178 trading days in the stated period.

**The window is cut with no reason.** Bollen's tweets started before 28 February 2008. Lachanski and Pav add the months back to July 2007, and the effect is gone.

**The dependent variable is in points.** Bollen predicts the DJIA's change in points and its level, not a return. MAPE on a level near 8,500 is small for any model.

**No trade, no costs.** Neither paper runs a strategy. Lachanski and Pav cite Lachanski (2015): with realistic costs, 86.7% would give a Sharpe ratio above 5.

**Credit.** Bollen states three limits: the users' location, no ground truth for mood, and no mechanism. Lachanski and Pav publish their code and mood series. They state their own limits: the 10% of tweets deleted, and no tweets after 2008. They also say that they chose their tone series because it looks like Bollen's, which favours Bollen.

## Use in this repo

**The repo's jump uses a trailing window.** `docs/emotions.md` (#966) defines a jump from the ticker's *previous* 60 days with a mention. That is the correction that Lachanski and Pav give in their Equation 7. Bollen's centred window would fail the store's point-in-time rule (`Store.as_of`).

**The repo adjusts for the whole family.** The 14 emotion tests in `docs/emotions.md` are one family, signed before any return was read, with failures reported. Bollen's 49 Granger tests had no signs and no correction. The ledger (#7) counts each one as a trial.

**Calm has no measure here.** Bollen's Calm is the Composed–Anxious scale of the Profile of Mood States. `docs/emotions.md` measures fear from `wna negative-fear`, `wna panic` and `liwc anxiety`, which is close to the Anxious half. A Calm series would be a new trial, and these sources give no reason to add one.

**A lexicon on dated text is the testable form.** Mood from tweets is a lexicon score on dated text (`project.md`). The data would be tweets as first posted, with their times. No registered dataset holds tweets, and Reddit's terms already rule out WSB posts (#516). We open no data issue.

**Index-level mood, not ticker-level.** Bollen reads one mood for the public and one index. #812 reads news about each ticker. So a null in #812 would not test Bollen's claim, and a result in #812 would not support it.

**A Sharpe ratio too good to be true.** Pav's point is that a claim implies a Sharpe ratio, and a very high one is a warning by itself. The harness deflates the Sharpe ratio for the number of trials, but flags no Sharpe ratio as too high. #1910 asks for that flag on a record. Whether it should change a verdict is the maintainer's decision, so #1910 does not change the decision rule.

**A cautionary case for #812's paper.** Bollen's paper was highly cited, and the fund built on it closed in under a year. #812's paper can cite both sources for why it signs its tests in advance and uses trailing windows.

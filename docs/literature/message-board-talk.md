# Is All That Talk Just Noise? The Information Content of Internet Stock Message Boards

**Citation.** Werner Antweiler and Murray Z. Frank (Faculty of Commerce and Business Administration, University of British Columbia). "Is All That Talk Just Noise? The Information Content of Internet Stock Message Boards." Working paper, first version March 2001, this version August 21, 2001, [SSRN 282320](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=282320). The paper was later published in *The Journal of Finance* 59(3), 2004, [doi.org/10.1111/j.1540-6261.2004.00662.x](https://doi.org/10.1111/j.1540-6261.2004.00662.x). The B.I. Ghert Family Foundation funded the second author. The data are Yahoo! Finance and Raging Bull messages that the authors downloaded with their own software, TAQ trades and quotes, and *Wall Street Journal* articles from Lexis-Nexis. The classifiers are McCallum's Rainbow (Naive Bayes) and Joachims' SVMlight. The paper links no code or data.

**Mismatch.** The text read here is the August 2001 working paper, not the 2004 journal article. Issue #921 names the journal article. The journal version can have different numbers, tables and conclusions. This page does not check the journal text.

**Status.** **Planned.** It informs the market-psychology work in #812 and the follow-up #1987. The follow-up tests whether a ticker's GDELT mention count predicts its volume and volatility, which is where this paper finds its signal. No code or strategy depends on it yet.

**Read.** Read on 2026-12-04 from the 48-page SSRN PDF that the maintainer attached to #921. The PDF has Type 3 fonts with no text map, so `pdftotext` gave no usable text. I made the text with Tesseract OCR at 200 dpi. I read all six sections, the footnotes and the references in that OCR text. I read Tables 1, 2, 11 and 13 as page images, so their numbers are the source's own. I read the other tables and the figures only through OCR fragments, and I do not quote their numbers. No subagent read it.

## Summary

**Claim.** Messages on Yahoo! Finance and Raging Bull carry information about trading volume and volatility, not about returns. More messages predict higher volatility, and at daily frequency more messages predict higher volume. These effects survive controls for *Wall Street Journal* stories.

**Method.**

- **Sample.** The 30 Dow Jones Industrial Average firms (DJX) and the 15 Dow Jones Internet Commerce Index firms (ECM), for the calendar year 2000. The total is 1,559,621 messages. SPY stands in for the market.
- **Classifier.** The authors hand-coded 1,000 messages as buy, hold or sell. The split was 25.2% buy, 69.3% hold and 5.5% sell. Naive Bayes used the top 1,000 words by mutual information. The SVM used a polynomial kernel on words that occur in at least 1,000 messages.
- **Indices.** For each firm and period, bullishness is (buys − sells) / (buys + sells). The paper also uses length weights and author weights, so there are six versions. The agreement index is 1 − √(1 − bullishness²). A period with no posts has bullishness zero.
- **Periods.** 15 minutes, 1 hour and 1 day. The paper reports 15 minutes and 1 day, and says the 1-hour results add little.
- **Tests.** Correlations, then contemporaneous regressions with firm fixed effects. The main test is a pooled panel Granger test with two to four lags, firm and time-of-day dummies, and log SPY. The statistic is a χ² on the drop in residual sum of squares. The daily tests add a Monday dummy and counts of WSJ stories from two days before to one day after.
- **Market data.** TAQ trades and quotes for NYSE and NASDAQ. Volatility is the standard deviation of trade prices in each 15-minute period. Trades are split by value: under $100,000, up to $1,000,000, and above.

**Findings, as the source reports them.** χ² values are from Tables 11 and 13, Yahoo! Finance only. "A → B" means that lags of A predict B. Each χ² has two or four degrees of freedom, so the sample size makes every large value significant.

| Setting | Measure | Value |
| --- | --- | --- |
| Table 2, 1,000 hand-coded messages, in sample | Share classified correctly, Naive Bayes / SVM | 88.1% / 97.5% |
| Table 2, all 1,559,621 messages | Share classified buy / hold / sell, Naive Bayes | 20.0% / 78.8% / 1.3% |
| Table 2, all 1,559,621 messages | Share classified buy / hold / sell, SVM | 20.3% / 77.0% / 2.7% |
| Section 4.6, 15-minute panel | Correlation of volume with messages / of messages with volatility / of volume with volatility | 0.322 / 0.132 / 0.063 |
| Table 11, 15 minutes | χ², messages → volume / volume → messages | 614 / 5,855 |
| Table 11, 15 minutes | χ², messages → volatility / volatility → messages | 416 / 248 |
| Table 11, 15 minutes | χ², messages → return / return → messages | 21.0 / 60.8 |
| Table 11, 15 minutes | χ², bullishness → return | 2.38, not significant |
| Table 13, 1 day | χ², messages → volume / volume → messages | 268 / 14.9 |
| Table 13, 1 day | χ², messages → volatility / volatility → messages | 26.5 / 3.89 |
| Table 13, 1 day | χ², messages → return / bullishness → return | 1.89 / 0.38, neither significant |
| Section 3, Yahoo! Finance / Raging Bull | Messages per stock per hour | 3.365 / 0.58 |
| Section 4.4, the year 2000 | Change in the DJX / the ECM, market-cap weighted | about −20% / more than −70% |

The authors also find that posting rises on the day before a WSJ story, not two days before. A logit on next-day stories (Table 15) agrees. They conclude that the boards report news fast but do not predict it. Messages posted while the market is shut do not predict the opening return.

## Where the claims go beyond the evidence

**The classifier's accuracy is measured only in sample.** Table 2 scores the classifiers on the same 1,000 messages they trained on. No held-out accuracy is reported. The sell class has about 55 training messages. Out of sample, Naive Bayes calls 1.3% of all messages sells and the SVM calls 2.7%. So the bullishness index is mostly a buy count, and its error is unknown.

**Significance is cheap at this sample size.** The 15-minute panel has 45 firms and about 6,500 periods each. The χ² statistic assumes independent, equal-variance errors, with no clustering by firm or by time. Volume and volatility are strongly persistent, and the test has at most four lags. So the stars in Tables 11 to 14 overstate the evidence. The authors say the return coefficients are near zero, which is the honest reading.

**One year, and an unusual one.** All tests use 2000, the year the internet bubble burst. The ECM fell by more than 70% while its boards stayed bullish. The authors say a boom year could show other signs. There is no second period and no out-of-sample test.

**No forecast is scored.** The paper shows Granger significance, not forecast gain. It does not compare a forecast of volume or volatility with messages against one without them, out of sample. The EGARCH and GJR results are in a footnote, with no tables. A trader cannot tell from the paper how much the messages improve a volatility forecast.

**Many tests, few reported.** There are four board measures, seven market measures, two boards, three periods and six index versions. The 1-hour results, the firm-by-firm tests, the top-ten-firm tests and the EGARCH tests are not reported. No correction for the number of tests is made.

**Small errors in the text.** The 15-minute discussion calls the pump-and-dump teenager "Michael Lebed", but footnote 1 names Jonathan Lebed. Footnote 11 cites Harris and Raviv (1998), but the references list 1993. Section 1 names the "Dow Jones Internet Commerce Index", and Section 2 names the "Dow Jones Internet Index".

**Credit.** The authors expected no return effect and report none. They drop citation weights because a citation count is known only later, which is a point-in-time choice. They state the length artifact in the bullishness index. They test the WSJ timing two days before, one day before and one day after a story. They say that Granger tests are linear and that an omitted variable can look causal.

## Use in this repo

**The repo tests talk only against returns.** The #966 hypotheses in `docs/emotions.md` are 14 return tests: seven emotions at 5 and 21 days. `sp100-attention` tests Wikipedia views against returns, with Sharpe +0.03 against 1/N's +0.83, and is rejected. This paper's evidence points elsewhere. Message counts predict volatility and volume, and the content predicts nothing about returns. #812 already asks about "returns, volatility or volume", but no registered test covers the last two.

**GDELT's mention count is the paper's message count.** `registry/datasets/gdelt.yaml` keeps each ticker's mentions and words in each 15-minute batch, known at the batch's time. That is the same shape as the paper's 15-minute message counts. The follow-up #1987 asks whether a ticker's mention count predicts its next-day realised volatility and volume. The baseline is a volatility model with no news, scored out of sample. A gain there would feed the vol-managed strategies, such as `bito-vol-managed`, whose `sigma_21` uses only past prices.

**The direction of the effect depends on the frequency.** At 15 minutes, volume predicts messages much more than messages predict volume (χ² 5,855 against 614). At one day, the order turns (268 against 14.9). A daily test with GDELT must lag the count to the batch time and compare both directions. A count that only follows trading is not a signal.

**No news is not zero.** The paper sets bullishness to zero in a period with no posts, and finds that its index then drifts with the period length. `docs/emotions.md` already gives a day with no mention no score. Keep that rule in #1987: a count of zero is data, but an emotion score on zero articles is not.

**The boards could not be had point-in-time, and still can't.** Yahoo! Finance's 2000 boards and Raging Bull are gone. #516 found that Reddit's terms forbid collecting r/wallstreetbets without an agreement. So this paper's own data can't be tested here. GDELT news and Wikipedia views are the substitutes that the repo has.

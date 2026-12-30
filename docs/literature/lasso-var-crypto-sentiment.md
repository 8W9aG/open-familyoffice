# Forecasting Cryptocurrencies Log-Returns: a LASSO-VAR and Sentiment Approach

**Citation.** Milos Ciganovic and Federico D'Amario (both Sapienza University of Rome, Department of Economics and Law), "Forecasting Cryptocurrencies Log-Returns: a LASSO-VAR and Sentiment Approach". arXiv [2210.00883](https://arxiv.org/abs/2210.00883), version 1, 22 September 2022, under CC BY 4.0. Preprint, no venue given. The arXiv page and the paper list the authors in opposite orders. The authors link no code or data, and give no funding statement.

**Status.** **Not applicable.** The paper has no trading rule, and its forecast test is one month long. Its useful finding is about direction: the mood on Twitter and Reddit doesn't lead the returns of coins.

**Read.** Read on 2026-12-30 through a web-fetch subagent, from arXiv's HTML version. The abstract, Sections 1 to 5, all tables and the appendix came back in the paper's own text. **Not seen:** the images of the figures, and the PDF.

## Summary

**Claim.** A vector autoregression with the lasso reads the mood on social media and Google searches. It forecasts the direction of ten coins better than two known models. Mood doesn't cause returns.

**Method.**

- **Data.** Ten coins, daily, from January 2018 to January 2022. The sources are 13.2 million tweets, 4.4 million Reddit comments and 43 Google Trends terms. LunarCrush isn't used.
- **Mood.** The VADER score of each post, as a daily mean.
- **Model.** A LASSO-VAR with 14 lags. The rivals are a large Bayesian VAR (LBVAR) and a factor-augmented VAR (FAVAR).
- **Test.** Forecasts one to four days ahead, over 1 to 31 January 2022. The measures are the root mean squared error, and the share of days with the right direction.
- **Cause.** Granger tests for many series at once, with p < 0.01 as the limit.

**Findings, as the source reports them.**

| Model | Right direction, one to four days ahead | Mean error, one day ahead |
| --- | --- | --- |
| LASSO-VAR (FGLS) | 0.548, 0.558, 0.563, 0.564 | 0.0844 |
| LASSO-VAR (OLS) | 0.524, 0.542, 0.530, 0.532 | 0.0772 |
| LASSO-VAR (FGLS), no mood or searches | 0.340, 0.354, 0.356, 0.357 | not given here |
| LBVAR | 0.489, 0.504, 0.504, 0.518 | 0.0479 |
| FAVAR | 0.493, 0.504, 0.496, 0.518 | 0.2159 |

- "There is no Granger causality between Twitter sentiments and cryptocurrencies returns."
- Reddit mood doesn't lead the returns of its own coin, and Google searches don't lead returns.
- The returns of most of the coins lead the mood of tweets on bitcoin.
- Returns lead trading volume.

## Where the claims go beyond the evidence

**One month of test days.** Each direction score has 29 days for each coin. The standard error of one such share is about 9 points. The coins also move together, so ten of them add less than ten times the evidence. A score of 0.56 isn't clearly better than 0.50. The paper gives no intervals.

**The simplest model has the lowest error.** LBVAR's mean error is the lowest at each horizon. The conclusion calls the LASSO-VAR "comparable and precise" against it, which these means don't show.

**A model without mood is wrong two days in three.** A share of 0.34 to 0.36 is far below chance. A coin toss does better. So the gain from adding mood is measured against a faulty baseline.

**The number of lags uses the test month.** The authors choose 14 lags on "the full sample, i.e. including data up to the end of January 2022".

**No simple baseline.** The paper has no random walk, and no test with shuffled mood.

**Many tests, no correction.** The Granger tables hold hundreds of pairs at p < 0.01. A finding of no cause is safer here than a finding of one.

**No money.** The conclusion says that the result "can be decisive for portfolio selection strategies". The paper tests no portfolio and no costs.

## Use in this repo

**It agrees with caution on social data.** `twitter-mood-predicts-stock-market.md` finds the same for stocks: the famous result didn't hold outside its window. `lunarcrush-social-spikes.md` finds almost nothing in mood for coins with another source.

**The direction matters for the graph.** Returns that lead mood would give an edge from price to attention, not the reverse. `lunarcrush.md` asks for a check in both directions, and this paper is an example of why. #3711 should keep that check.

**It doesn't refute our attention strategies.** `bitcoin-attention` and `crypto-attention-uptrend-weekly` compare 30 days of Wikipedia page views with a year of them. The paper tests lags of up to 14 days in searches and mood, so it says little about slower attention.

**No follow-up issue.** The method needs scraped posts that can no longer be had at this scale (#516), and its gain isn't shown.

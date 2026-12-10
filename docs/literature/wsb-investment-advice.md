# Should You Take Investment Advice From WallStreetBets? A Data-Driven Approach

**Citation.** Tolga Buz and Gerard de Melo (Hasso Plattner Institute, Potsdam). "Should You Take Investment Advice From WallStreetBets? A Data-Driven Approach." [arXiv:2105.02728](https://arxiv.org/abs/2105.02728) v1, 6 May 2021, q-fin.ST, with cross-lists cs.CY and cs.SI. Preprint, no venue given. The abstract page shows only v1, and no journal reference. The PDF has the date May 2021 and 18 pages. The authors release no code or data. The posts come from the Pushshift archive, and the prices come from the Yahoo! Finance API. The text states no funding. Crossref shows no retraction or update for the arXiv DOI on 2026-12-10. Crossref also lists a HICSS 2023 paper by the same authors, "WallStreetBets: An Analysis of Investment Advice Democratization" ([doi.org/10.24251/hicss.2023.267](https://doi.org/10.24251/hicss.2023.267)). I didn't read it, so I don't know whether it is a later version of this paper or of the authors' follow-up, which `wsb-versus-analysts.md` reviews (#514).

**Status.** **Not applicable**, for a strategy. The signal needs r/wallstreetbets (WSB) posts, which the project can't collect under Reddit's User Agreement (#516). The paper also chooses its 21 stocks with hindsight, defines its best signal with future prices, and gives no statistics.

**Read.** A `web-fetch` subagent read the abstract page on 2026-12-10. The arXiv HTML page doesn't exist for this paper. The subagent fetched the PDF, but couldn't read it. I then read the whole PDF myself through `pdftotext -layout`, with its text layer. So I have the source's own text for every section, Tables 1 to 10 and the references. The tables came from the text layer, and I checked the column order of Tables 4, 6, 8 and 10 against the text. The PDF has no figures and no appendix.

## Summary

**Claim.** The stocks that WSB discussed most often beat the S&P 500 from 2018 to March 2021. Buy signals on those stocks beat random days only at one and three months. A "proactive" subset of buy signals did better, and a 30-day moving-average heuristic finds part of that subset.

**Method.**

- **Data.** Every WSB submission with a score of at least 1, from 1 January 2019 to 4 April 2021, from Pushshift. The authors drop the submissions that users or moderators deleted. They use submissions only, not comments. That gives 778,288 submissions, of which 238,001 have a body text.
- **Tickers.** A token of 2 to 5 upper-case letters counts when a list of Nasdaq and hand-picked ETF tickers has it. A hand-made stop list must not have it. A token of `$` and 1 to 5 letters counts too.
- **The "WSB portfolio".** The 21 tickers in the top 100 by mentions in each of 2019, 2020 and 2021 (to April). These include SPY and QQQ, GME, AMC, BB, NOK, TSLA, NIO and TLRY. The portfolio's return is the mean of the tickers' price changes to 20 March 2021, over one year and three years.
- **The buy and sell signals.** A ticker's day is a buy signal when its posts on that day contain "buy" more often than "sell". Otherwise the day is a sell signal. The entry price is the day's close. On a weekend or a holiday, the price is the last close.
- **There is no classifier.** The issue expected a classifier trained to pick the better buy signals. The paper has no trained model, no training set and no test set. Each rule is a word count or a comparison of price changes.
- **Proactive and reactive signals.** A buy signal is "reactive" when the rise in the x days before it beats the change in the x days after it. It is "proactive" in the opposite case. x is one day, three days or one week. This definition uses the price after the signal.
- **The heuristic.** Compare the price change over the last one day, three days and one week with its own 30-day moving average. Keep a buy signal when one of these, or all three, are below their averages.
- **Metrics.** The share of signals with a positive price change, and the mean price change. The horizons are one day, three days, one week, one month and three months.
- **Baselines.** Buying on every day, on n evenly spaced days, and on n random days, averaged over 5 random draws. n is the number of buy signals. The S&P 500 index (`^GSPC`) is a reference.
- **The hype test.** The same tables for 1 January 2019 to 31 December 2020, before the GameStop squeeze.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| WSB portfolio, 1 year to 20 March 2021 | Mean and median of 21 tickers (Table 3) | 483.20% and 103.74% |
| The same, 3 years | Mean and median of 19 tickers | 198.60% and 72.53% |
| SPY | 1 year and 3 years | 72.96% and 51.93% |
| GME | 1 year and 3 years | 5,226.33% and 1,446.41% |
| Mean 3-month change, every day | S&P 500 against the WSB portfolio (Table 4) | 4.89% against 16.65% |
| The same, days with a mention, a buy signal, a sell signal | WSB portfolio | 27.32%, 32.03%, 28.53% |
| Mean 1-week change | Buy signal against sell signal | 2.19% against 3.77% |
| Share of buy signals with a gain | 1 day, 1 week, 1 month, 3 months (Table 5) | 51.75%, 55.02%, 61.28%, 69.94% |
| The same, random days | The same horizons | 51.51%, 54.68%, 58.12%, 60.52% |
| Buy signals that are proactive | All horizons x, on average | 46.5% |
| Mean 3-month change after a buy signal | Reactive, x = 1 week, and proactive, x = 1 week (Table 8) | 21.09% and 51.35% |
| Mean 3-month change, before 2021 | Every day, and buy signals (Table 9) | 8.72% and 12.57% |
| The same, proactive, x = 1 week | Before 2021 (Table 10) | 25.19% |
| 30-day heuristic, 1-day change below its average | Against all buy signals, 1 day and 3 months | about 83% and 17% higher |

The text also says that proactive signals give "up to 2,400% higher growth after a single day" without the January 2021 meme stocks. No table gives the numbers behind this.

## Where the claims go beyond the evidence

**No classifier and no test period.** The issue asked how the authors trained and tested the classifier. There is no classifier. The proactive and reactive labels compare the price before a signal with the price after it. So the "proactive" results in Tables 8 and 10 select signals on their outcome. Of course they beat the average. Only the 30-day heuristic uses no future price. The authors chose it and measured it on the same data, with no held-out period. They give its results in the text only, as relative gains.

**A portfolio chosen with hindsight.** The 21 tickers are those in the top 100 in each of 2019, 2020 and 2021. The 2021 list includes the GameStop squeeze. The return window ends on 20 March 2021, inside the period that chose the tickers. The 3-year window starts in March 2018, before the data. An investor in 2018 could not have known this list.

**A mean driven by a few stocks.** GME's 1-year change is 5,226%. Without GME, I compute a mean of 246.0% from Table 3, not 483.2%. The 3-year mean falls from 198.5% to 129.2%. Table 7 shows the same in the signals: after a buy signal, GME's mean 3-month change is 355%, against 109% on its average day. The authors themselves say that the short-term success of buy signals "was mostly driven by meme stocks… (especially GameStop)".

**Sell signals do as well as buy signals.** At one day and one week, the mean rise after a sell signal is larger than after a buy signal (Table 4). So the word count doesn't give a direction. What predicts the rise is that WSB talks about the stock, which is a measure of attention. The authors note this, and say that reading sell signals as buy signals would give a "similarly beneficial outcome".

**No statistics.** The abstract says "significantly outperforming the S&P500". The paper gives no test, interval or standard error. It doesn't give the number of buy signals per ticker. Its random baseline uses 5 draws. The mean changes overlap in time, because a 3-month window starts on each signal day.

**Entry at a close that may come before the post.** A signal day's close is the entry price. Before 2021, WSB posted most at 22:00 UTC, which is after the US close. A post after the close can't trade at that close. The paper doesn't say how it assigns a post to a day, so some entries may use a price from before the post.

**No costs, risk or benchmark-adjusted returns.** The changes are raw prices, with no dividends, costs, risk adjustment or drawdown. Volatility on signal days is 3.7% to 4.2% a day (Table 4), against 0.8% for the index.

**Inconsistencies.** The text describes Table 4 as January 2019 to December 2020, but its caption says January 2019 to April 2021. The mean 3-month change after a buy signal is 32.03% in Tables 4, 6 and 8, and 32.09% in Table 9. The mean 1-week change is 2.19% in Table 4 and 2.18% in Table 8.

**Credit.** The authors repeat the hype analysis on data before 2021, and report that the effects are weaker there. They state that it is "much easier to decide retrospectively whether a signal was proactive or reactive". They state that Pushshift's scores are incomplete and that the archive had outages.

## Use in this repo

**The four points of the issue.**

1. *The classifier.* There is none, as the section above says. The proactive labels use the price after the signal, and the 30-day heuristic has no test period.
2. *Meme stocks.* The headline 483% falls to 246% without GME. Before 2021, the mean 3-month change is 12.57% after a buy signal and 8.72% on an average day. Over the full sample it is 32.03% against 16.65% (Table 9).
3. *Trials (#7).* A backtest here would count each of these choices. The ticker list and the stop list. The top-100 cut and the three-year rule for the portfolio. Five horizons. Three signal types: a mention, a buy signal and a sell signal. Three windows x for the proactive and reactive labels. Three forms of the heuristic: the one-day change below its average, any change below it, and all three below it. Two sample periods. The text stresses the best cells, such as "up to 2,400%", and doesn't say how many it looked at.
4. *Bradley et al. (#511) and the follow-up (#514).* `wallstreetbets-research.md` uses hand-coded due-diligence reports, panel regressions with controls and clustered errors. It finds a signal before 13 January 2021 and none after. This paper finds its largest effects in 2021, which is the opposite. The difference is in the method. This paper measures raw changes on a hindsight list that includes the squeeze, so 2021 is when the list's stocks rose most. `wsb-versus-analysts.md` (#514) fixes some faults of this paper. It uses the S&P 500 as its universe, a flair filter and a lexicon with negations. Its MA30 and MA90 filters are this paper's 30-day heuristic, made into a rule. It still has no statistics, and its universe is also chosen with hindsight.

**What the repo already has.** The posts can't be collected here (#516), so the WSB signal itself can't run. The project measures attention in another way. `registry/datasets/wikipedia-pageviews.yaml` holds daily views of the articles of 140 companies. `sp100-attention` holds each week the ten S&P 100 stocks whose views jumped most. It is a candidate after the rerun with quoted spreads (#2302), with a Sharpe ratio of +0.72 against buy-and-hold's +0.81. `bitcoin-attention` and `crypto-attention-weekly` use page views in the crypto market. `robinhood-attention-trading.md` reviews evidence that low returns follow attention-led retail buying. This paper's finding that sell signals do as well as buy signals points to attention, not advice. That evidence is weak, with no null, and the project already tests attention. So I don't open a new issue. #1355 will review Da, Engelberg and Gao (2011), the source of `sp100-attention`.

**The 30-day heuristic.** It buys after a short-term fall below the recent average, which is a short-term reversal rule. It needs only prices, so the harness could test it without WSB. But the paper's evidence for it comes from 21 hindsight stocks, with no costs and no statistics. `contrarian-profits-overreaction.md` reviews the reversal literature with better evidence. So this paper adds no reason for a new strategy.

**Lessons for the harness.** Two faults here are ones the harness must keep out. First, a universe chosen with data from the test period. `docs/soundness.md` requires a point-in-time universe. Second, a signal label that uses the price after the signal. Both make a result look good on any data.

**For the maintainer.** No question. The page adds nothing to the decision rule.

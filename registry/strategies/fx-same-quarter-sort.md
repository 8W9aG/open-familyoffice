# The G10 currencies ranked on the same calendar quarter of past years, held for that quarter

Draw `draw-1226235211`: an explore draw for a quarterly strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** A currency's return in one calendar quarter of the past five years, less its own mean, ranks its return in that quarter this year.
- **Rule:** Each quarter, hold the two of seven G10 currencies with the best past record in that quarter long, and the two with the worst short.
- **Result:** Sharpe +0.23 and +2.3% a year, against bills' +1.5% a year, from 2008 to 2026, with a drawdown of 15%; rejected.

## The claim

A currency's return against the dollar in one calendar quarter of the past five years, less its own mean return over those years, ranks its return in that quarter this year. So a book that is long the two currencies whose coming quarter was best against their own average, and short the two whose coming quarter was worst, earns more than three-month bills after costs.

## The mechanism

Some flows through the currency market follow a calendar that does not move from year to year. Japanese companies close their books at the end of March, and bring profits home before it. Australian and Canadian companies pay large dividends to foreign holders in fixed months. Exporters of crops, gas and tourism sell their foreign receipts in the same season each year. Companies in the US settle tax and funding needs at the year's end. These traders need the currency at that time, and accept a worse price for it. Dealers and funds take the other side, and are paid for the risk that they hold. If the flow returns each year, so does the pay.

The traders who lose to the rule are those companies and holders, who trade on their calendar and not on the price.

The rule removes each currency's own five-year mean. Without that step, a currency that fell for five years would rank last in every quarter, and the book would be a bet on five-year momentum. That is the opposite side of `fx-g10-value-sort`, which holds the currencies that fell most.

There are strong reasons to expect little:

- The calendar is public, and the G10 currencies are among the most liquid markets there are. Anyone can trade ahead of a known flow.
- Five past quarters are five observations for each currency. A quarter's move has a standard deviation of about 5%, so the mean of five has a standard error of more than 2%. That is larger than any likely seasonal premium.
- The same signal on commodity futures (`commodity-futures-same-month` and its family, seven units) was rejected each time, and lost after July 2011.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". The main source. The spec keeps the dates that `commodity-futures-same-season-quarter-hold` gives: a sample end of 2011-07-31, and publication in 2014. The paper was not read for this unit. It is open as #1651. The use on currencies, the window of a quarter and the five years are this repo's own rule, not the paper's.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks. Not read. It is open as #1652.

The flows in the mechanism are the author's own reasoning. No source in `docs/literature/` measures them. This run is unattended, so nothing was read on the web.

## What the dependency graph says

The reports on `AUDUSD`, `CADUSD` and `EURUSD` (`docs/tickers/`, section 4) each say that the latest build has no usable edge into the pair. `GBPUSD`, `NZDUSD`, `JPYUSD` and `CHFUSD` have no report. The rule reads only each currency's own past prices, so it uses no edge.

The three reports also give the best and the worst month of each pair over its full history, and say that neither is evidence of a calendar effect. The author read those lines before writing this thesis. The rule does not use them: at each bar it reads only the past five years.

## The exact rule

- **Tickers:** `EURUSD`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `JPYUSD`, `CADUSD` and `CHFUSD`, each quoted in US dollars, so that a rank compares currencies. Yahoo Finance's daily closes.
- **Bars:** all bars, not only weekdays. From late 2010, Yahoo stamps one of the week's five sessions on a Sunday. A rule on weekday bars would drop that session, and count about 208 bars a year. With all bars, a year has about 260. This was counted from the bars' dates before the test, with no returns read.
- **Daily return:** `r = return(price, day)` with `day: 1`.
- **Seasonal part:** for each year k from 1 to 5, the sum of `r` over the 65 bars that started 260·k bars ago: `lag(sum(r, season), 260·k − 65)`. The five are added up.
- **Mean part:** the sum of `r` over the past 1,300 bars, over 4. That is what the seasonal part would be for a currency with no season.
- **Score:** the seasonal part less the mean part.
- **Sizing:** `long_short`, top 2, equal weights: 25% long in each of the two highest scores, and 25% short in each of the two lowest. Gross exposure 1, and the dollar cancels.
- **Rebalance:** at the start of each calendar quarter, so the book holds for the quarter that the score describes.
- **Parameters:** the calendar's values, and the two holdings a side of `fx-g10-value-sort`. None is tuned. One trial.
- **Carry and costs:** each currency earns or pays its OECD three-month rate gap (#1081, #1415), its quoted spread and IBKR's FX commission.
- **Benchmark:** `cash`, because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio between −0.2 and +0.3, a volatility of about 5% to 7% a year, and costs below 0.5% a year, because the book trades four times a year.
- **Refuted:** a mean excess return over bills at or below 0 after costs. Also refuted by a mean excess at or below 0 after 2011-07-31, the source's sample end (the harness's `after the source` check).

## The test

`uv run python scripts/backtest.py fx-same-quarter-sort`, one run, with the rule and values that the thesis gives. It covers 2 October 2008 to 25 December 2026, 4,752 daily bars and 73 quarters. It is the only trial in its family.

## The result

The verdict is **rejected** (`backtests/fx-same-quarter-sort.json`). The returns are net of costs and before UK tax. The harness's tax rules do not cover short positions, so its comparison with bills is before tax too.

| Measure | Value |
| --- | --- |
| Return a year | +2.3% |
| Bills, a year | +1.5% |
| Sharpe ratio over bills | +0.23 |
| Volatility | 4.0% |
| Maximum drawdown | −15.1%, from November 2009 to April 2015 |
| Costs, summed over the 18 years, as a share of capital | 2.4% |
| Deflated Sharpe ratio | 0.84, against 0.95 |
| Exposure null p-value | 0.15 |
| Beta to the stock market | 0.00 |

**The thesis's own tests did not refute it, but the evidence does not support it.** The thesis named two refutations: a mean excess over bills at or below 0, over the full run or after July 2011. Both means are above 0. That bar was low. The t-statistic of the mean excess is 0.98 over the full run, and 0.72 after July 2011, so neither can be told from 0. The volatility was 4.0%, below the 5% to 7% that the thesis expected.

**One quarter made more than half of the gain.** The recorded daily returns over bills sum to 16.9% of capital. The fourth quarter of 2008, the first in the run, gave 9.7 points of it. In that quarter only three currencies had the 1,300 bars that the score needs, so the book was not the one that the thesis describes. It held one currency a side, half of the capital in each: long the Swiss franc, and short the Canadian dollar. The financial crisis then moved both its way. The franc rose 5.7% and the Canadian dollar fell 13.0%.

| Span | Currencies ranked | Sharpe ratio over bills | Excess a year |
| --- | --- | --- | --- |
| The full run | 3 to 7 | +0.23 | +0.9% |
| From January 2009 | 6 or 7 | +0.10 | +0.4% |
| From July 2011 | 7 | +0.17 | +0.6% |

I computed the last two rows from the recorded daily series. I chose the cut at January 2009 after I saw the result.

**The score does not rank the currencies.** I rebuilt the score from the same closes, outside the harness, for the 72 quarters from January 2009. The mean rank correlation between the score and the next quarter's spot return is −0.03 (t −0.6). 35 of the 72 quarters gained before carry and costs, and the mean gain was +0.04% a quarter (t 0.2). So the spot return of the sort, which is the claim, is close to nothing.

**After the source.** The mean excess over bills was +0.009% a day before 31 July 2011 (737 days), and +0.002% a day after it (4,015 days). The span before that date holds the fourth quarter of 2008.

**Costs did not decide the result.** They took 5% of the Sharpe ratio before costs. The signal is weak, not dear to trade.

## What it had to do without

- **More years for each season.** Five past quarters for each currency are too few to measure a premium of the size that is likely. Yahoo's history starts in 2003 for most of the seven, and in May 2006 for `AUDUSD`. A longer window would leave a shorter test.
- **More currencies.** Two on each side of seven is a narrow sort. The spec's `wanted` lists the three Scandinavian currencies.
- **An exact calendar.** A year of 260 bars drifts from the calendar by a few days over five years.
- **Data on the flows.** The mechanism names companies that trade on a calendar. No registered dataset measures what they trade.

## If it is revised

The harness starts a long-short rule once it can rank two tickers. A revision should wait until all seven have a score, so that the first quarters hold the book that the thesis describes. I saw that after the test. On these figures it would lower the Sharpe ratio, and the rank correlation gives no reason to expect a better signal.

## The literature

Both sources already have an open literature issue: #1651 for Keloharju, Linnainmaa and Nyberg, and #1652 for Heston and Sadka. No new issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.33% | +2.29% |
| Sharpe ratio, net | +0.232 | +0.224 |
| Maximum drawdown | -15.1% | -15.3% |
| Costs, of capital | 2.4% | 3.1% |
| Deflated Sharpe ratio | 0.839 | 0.831 |

The verdict does not change.

# The G10 currencies ranked on the same calendar quarter of past years, held for that quarter

Draw `draw-1226235211`: an explore draw for a quarterly strategy in the FX market. This thesis was written before any test.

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

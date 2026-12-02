# S&P 100 stocks with an abnormal jump in attention

Draw `draw-1202114320`: an explore draw for a weekly strategy in the equities market. This thesis was written before any test. Its operator, `views`, is added in its own PR first (#1334), and the spec waits for it.

## The claim

A stock whose Wikipedia article draws abnormally many views this week, against its own past year, tends to rise over the next two weeks, as the newly attentive investors buy. So each week, hold in equal shares the ten S&P 100 members with the highest ratio of their last 5 days' mean views to their last 252 days' mean. The book beats an equal-weighted holding of the universe.

## The mechanism

Retail investors buy the stocks that catch their attention, and sell only what they already own, so a jump in attention is a jump in buying pressure. Da, Engelberg and Gao find that a rise in Google search volume, a direct measure of attention, predicts higher prices over the next two weeks, and a reversal within the year. The ones who lose are the late buyers who pay the pressured price. `bitcoin-attention` found the same pattern in bitcoin: views above their yearly mean preceded higher returns.

## The sources

- Da, Z., Engelberg, J. and Gao, P. (2011). In search of attention. *Journal of Finance* 66(5), 1461–1499. Only summaries were read: an increase in Google's search volume index predicts higher prices in the next two weeks and a reversal within the year. A 2023 paper by Da and coauthors notes that the price pressure and reversal are significant only among smaller stocks.
- `bitcoin-attention` (#1328), on bitcoin's own article.
- Wikipedia page views stand in for Google search volume.

## The exact rule

- Universe: graham-defensive's 140 tickers, the S&P 100 of 2026-11-29 and the 39 former members still trading, held only while `member(sp100)` is 1 as known then. A ticker with no `wikipedia` article has no value and isn't held.
- Horizon: weekly.
- Score: `ratio(mean(views, recent), mean(views, year))`, with `recent: 5` and `year: 252` daily values of the ticker's own article's views.
- Sizing: the top `holdings: 10` scores long, in equal shares.
- Benchmark: the default, 1/N of the universe.

## The result expected, and what refutes it

Expected: a small positive excess over 1/N at most. The S&P 100 holds the largest stocks, where the 2023 paper finds the effect insignificant, so a null result is likely.

Refuted if the mean excess over 1/N after costs and tax is at or below zero, or the deflated Sharpe ratio is below the harness's level. The views start in July 2015, so the sample is about ten years.

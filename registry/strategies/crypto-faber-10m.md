# Faber's 10-month trend filter on BTC and ETH, checked monthly

Draw `draw-1203045746`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## The claim

A coin above its 10-month average tends to keep rising, and one below it tends to keep falling. So at the start of each month hold each of BTC-USD and ETH-USD with half the book while its close is above its 10-month mean, and leave that half in bills while it is below. This keeps most of the coins' return and avoids most of their long bear markets, such as 2018 and 2022, so the Sharpe ratio is higher and the drawdown smaller than holding both.

## The mechanism

Crypto prices move in long trends: bull and bear markets that last many months, driven by flows of new buyers, leverage that builds and then unwinds, and attention that feeds on past returns. Liu and Tsyvinski (2021) find time-series momentum in crypto. A falling market's losses come in long spells, and a slow filter is out of the market for most of them. The ones who lose to the rule are those who hold through long falls, and those who sell to it as it re-enters a rise. Faber's rule was set on stocks, bonds, REITs and commodities before bitcoin traded, so it wasn't fitted to crypto.

## The sources

- Faber, M. T. A quantitative approach to tactical asset allocation. Working paper, May 2006; *The Journal of Wealth Management*, Spring 2007; updates February 2009 and February 2013 (SSRN 962461). The version read is the February 2013 update, from the PDF on mebfaber.com. Its rule: "Buy when monthly price > 10-month SMA. Sell and move to cash when monthly price < 10-month SMA." The model "is only updated once a month on the last day of the month", and cash earns 90-day Treasury bills. Its sample ends in 2012 (its figures run "1901-2012" and "1973-2012"). So the source's dates are: sample end 2012, published 2013. The 2007 original's own sample end wasn't read. Literature issue #1185 covers the paper.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. On time-series momentum in crypto returns. `docs/literature/crypto-risk-factors.md` covers the related cross-section paper.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Yahoo's daily bars.
- Horizon: monthly. The rule acts on the first bar of each month, so it reads the last month's close, as Faber's rule does.
- Signal: hold a coin while `price > mean(price, window)`, with `window: 304` daily bars. Coins trade every day, so 304 bars is 10 months of about 30.4 days. The grammar has no mean of month-end closes, so the mean of daily closes stands in for Faber's mean of 10 month-end closes. It is a smoother average, and it changes the signal only near the line.
- Sizing: equal weights capped at `cap: 0.5`, so each held coin has half the book and a coin out of the market leaves its half in bills, as in Faber's allocation across classes.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a total return near or below 1/N's, but a higher Sharpe ratio and a much smaller maximum drawdown. Both coins lost over 75% in 2018 and in 2022, and the filter was out for most of each fall.

Refuted if the Sharpe ratio is at or below 1/N's, or the maximum drawdown isn't smaller than 1/N's, or the deflated Sharpe ratio is below the harness's level. The source's date falls before both coins' Yahoo series start, so the whole sample is after the source. The `after the source` check is therefore the whole test.

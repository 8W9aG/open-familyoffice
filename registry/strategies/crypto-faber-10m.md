# Faber's 10-month trend filter on BTC and ETH, checked monthly

Draw `draw-1203045746`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** A coin above its 10-month average keeps rising, so a trend filter keeps most of the return and avoids long bear markets.
- **Rule:** At the start of each month, hold each of BTC-USD and ETH-USD with half the book while its close is above its 10-month mean, else bills.
- **Result:** Sharpe +0.91 against the benchmark's +1.04 from 2016 to 2026, with a drawdown of 82% against 88%; candidate.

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

## The result

The test: `scripts/backtest.py crypto-faber-10m`, on Yahoo's daily prices from 2015-08-02 to 2026-12-03 (4,142 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.998 against the level 0.95, over 1 trial. StepM doesn't reject zero alpha, and the mean excess over the benchmark after costs and tax is −0.000913 a period, so it isn't a paper trade.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +33.0% | +60.1% | +54.6% |
| Sharpe ratio | 0.80 | 1.01 | 0.98 |
| Maximum drawdown | −63.0% | −83.4% | −88.6% |

Its mean gross exposure is 55%, and it is in the market 72% of the time. Its beta to the benchmark is 0.55.

**The thesis didn't hold.** The drawdown is much smaller than 1/N's, as expected. But the Sharpe ratio, 0.80, is below 1/N's 0.98, and the thesis named that as a refutation. The filter cut the drawdown about as much as it cut the return, so it gave no better return for its risk.

**After the source.** Faber's sample ends in 2012, before both coins' series start, so all 4,142 periods are after it. The Sharpe ratio there is 0.85 against the benchmark's 1.05, and the mean excess is −0.081% a period. So the edge that Faber reports on stocks, bonds, REITs and commodities didn't carry over to crypto here.

Two things weigh on it:

- **Costs.** The harness's trading-speed check finds that costs take 59% of the Sharpe ratio before costs, over Carver's limit of a third. The rule trades only monthly, but each trade is half the book, and Yahoo's spread for the coins is estimated from each bar's range, so it is mostly the bar's volatility. A quoted spread of a few basis points would cost much less.
- **The cap.** Before ETH-USD's series starts, only BTC-USD can be held, and the cap leaves its other half in bills. So in those early years, when bitcoin rose most, it held at most half the book, while buy and hold held all of it.

## What it did without

- A mean of 304 daily closes stands in for Faber's mean of 10 month-end closes, since the grammar has no month-sampled mean.
- Both coins are survivors, on unregulated venues, with Yahoo's prices and a spread estimated from daily ranges.
- The sample has two coins and about 11 years, with three crypto bear markets.

The `wanted` entry in the spec asks for quoted exchange spreads and a survivor-free cross-section of coins. A broader set of coins would test the filter on more than two trends at once.

## Literature issues

Faber's paper already has an open literature issue, #1185. Liu and Tsyvinski (2021) has an open one, #1158. No new issue was opened.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-06-02, not 2015-08-02. The Sharpe ratio went from +0.80 to +0.89. The verdict doesn't change: candidate.

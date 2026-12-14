# The four of the 14 coins Coinbase listed by 2019 that did best in the same calendar month last year, monthly

## The claim

Among the 14 coins that Coinbase listed against the US dollar by 2019, the coins that rose most in a calendar month of the year before rise more than the average coin in that calendar month again. So a book that holds, at the start of each month, the four coins with the highest return over the same 30 days one year before beats 1/N of the listed coins after costs.

## The mechanism

In stocks, a company's return in a calendar month of past years predicts its return in that month again. The stock literature explains this with flows that come back at the same time each year, such as earnings dates, dividends, fiscal years and tax dates, and with risk premia that change with the calendar.

A coin has calendar events of its own that come back each year:

- **Token releases.** Many coins release locked tokens to their founders and early buyers on a schedule that counts from the coin's launch. A release that adds supply each year at the same time pushes the price down in that month each year. A coin with no release in that month does better.
- **Upgrades and conferences.** Some projects hold their main conference, or plan their upgrades, at the same time each year. Buyers come in before such an event.
- **Tax dates.** In the US, a holder sells a coin with a loss in December to use the loss, and buys back in January. The coins that fell most in the year are sold most in December.

If these flows come back each year and the price does not fully take them in advance, a coin's return in a calendar month repeats. The ones who lose to the rule are the holders who must sell or buy on the calendar, such as founders who sell their released tokens and tax sellers in December.

There are reasons to expect little:

- **Only one year back.** The coins have short histories, so the signal is the return of one month of one year, not a mean over many years. One month's return of a coin is mostly noise, and that month's crypto market moves all 14 coins together.
- **A related test failed.** `commodity-futures-same-month` ranked eight commodity futures by their mean same-month return over five years, and was rejected: its Sharpe ratio before costs was small, and costs made it negative. Commodities have stronger calendars (harvests, driving season) than coins.
- **Momentum and reversal.** The return 11 to 12 months before is also part of the 12-month momentum window. `crypto-frog-in-the-pan-quarterly` and `crypto-reversal-quarterly` found no strong signal in the coins' 12-month or 3-month returns in this universe. So a signal from one month a year before must be stronger than the rest of that year's returns to show.

## The sources

- **Heston and Sadka (2008)**, "Seasonality in the cross-section of stock returns", *Journal of Financial Economics* 87(2), 418–445. The signal for stocks: a stock's return in the same calendar month of past years predicts its return in that month. It is not in `docs/literature/`, and this unattended run reads no web page. So its sample end and its publication date weren't read from the source, and the spec sets no `source`.
- **Keloharju, Linnainmaa and Nyberg (2016)**, "Return seasonalities", *Journal of Finance* 71(4). The NBER version (w20815, December 2014) is the main source of `commodity-futures-same-month`, whose write-up quotes its abstract: "We document similar return seasonalities in anomalies, commodities, international stock market indices, and at the daily frequency." It tests no coins.
- **Liu, Tsyvinski and Wu (2022)**, "Common risk factors in cryptocurrency", read in `docs/literature/crypto-risk-factors.md`. Of its 25 signals for coins, none is a seasonal signal. Its sample is 2014 to 2018.
- No source tests a seasonal signal in coins. So this rule is this unit's own, the spec sets no `source`, and the backtest has no out-of-sample split.

## What the dependency graph says

No ticker report in `docs/tickers/` covers a coin, and `registry/graphs/suggested-edges.json` (the build as of 2020-01-01) has no edge onto or from a coin. So the graph has nothing to say about a ranking of these 14 coins. The thesis uses no edge of the graph, and sets no `edges`.

## The exact rule

- **Universe:** the 14 coins of `crypto-reversal-quarterly` and `crypto-low-volatility-monthly`: each Coinbase Exchange `*-USD` coin with volume in the 300 days to 2019-12-31, delisted ones too, less stablecoins and XRP. They are BTC, ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT. The universe was fixed by those units before any return of this rule was read.
- **Signal:** each coin's return over the 30 daily bars that started 365 bars before the rebalance: `lag(return(price, 30), 335)`. Coins trade every day, so 365 bars are one calendar year, and the 30 bars are about the calendar month that the book is about to hold, one year earlier.
- **Book:** at the start of each month, hold the four coins with the highest signal, in equal shares, long only. Four of 14 is the cut of the other units on this universe. Until more than four coins have a signal, the book holds every coin that has one. A coin needs 365 bars before it has a signal.
- **No short leg.** A regulated venue doesn't lend most of these coins.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the listed coins.
- **Parameters:** `month: 30`, `lag: 335`, `top: 4`. These are the calendar's values and the universe's cut, not tuned. One trial.

## The result expected, and what refutes it

- **Expected:** at best a small edge: a Sharpe ratio a little above 1/N's, with a mean excess over 1/N above zero. A result near 1/N is more likely, for the reasons in the mechanism.
- **Refuted:** a Sharpe ratio at or below 1/N's, or a mean excess over 1/N at or below zero after costs.

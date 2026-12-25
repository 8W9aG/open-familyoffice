# The four of the 14 coins Coinbase listed by 2019 that did best in the same calendar month last year, monthly

## In brief

- **Claim:** A Coinbase coin that rose most in a calendar month of last year rises more than the average coin in that month again.
- **Rule:** At the start of each month, hold in equal shares the four of 14 coins with the highest return over the 30 days that began a year before, long only.
- **Result:** Sharpe +0.31 against the monthly 1/N's +0.74 from 2016 to 2026, with a drawdown of 98% against 92%; rejected.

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

## The test

`uv run python scripts/backtest.py crypto-same-month-seasonal`, on Coinbase Exchange's daily bars of the 14 coins from 2016-08-02 to 2026-12-13 (3,786 periods). A coin enters the ranking 365 bars after its first bar, so the book held only bitcoin in its first year, and fewer than five coins until late 2018. Idle cash earns the three-month bill rate (`DTB3`). Fills pay Coinbase Advanced's fees and the harness's spread estimate. The returns are before UK tax. One trial.

## The result

**Rejected, and the thesis is refuted.** The record is `backtests/crypto-same-month-seasonal.json`.

| | The strategy, net | 1/N, reset each month | 1/N, reset each day |
| --- | --- | --- | --- |
| A year | −7.3% | +30.1% | +17.9% |
| Sharpe ratio | +0.31 | +0.74 | +0.62 |
| Largest drawdown | 98.4% | 92.4% | 93.6% |

- **The verdict.** The verdict reads 1/N reset each month. The DSR is 0.844 over one trial, against the level 0.95. StepM doesn't reject a zero alpha. The Sharpe ratio is below the benchmark's, and the mean excess over it after costs and tax is −0.089% a period.
- **It is worse than 1/N by more than chance.** The mean excess in the market is −0.091% a day, with a standard error of 0.028%, so about 3.2 standard errors below zero. The difference between the two daily Sharpe ratios is −0.021, with a standard error of 0.007. So the coins that did best in the same month a year before did worse than the average coin in the next month, not better. The test doesn't show why. One reading is that a coin's large gain a year before marks a coin whose boom has passed, so the signal picks a 12-month reversal more than a calendar effect. This unit did not test that reading.
- **Costs.** It turns over 3.1% of itself a day, since the four coins change most months. Costs take 42% of its Sharpe ratio before costs, over Carver's limit of a third. But costs do not decide the sign: before costs, the book still trailed 1/N.
- **Beta.** Its beta to the benchmark is 0.92, and to BTC-USD 1.17: 1.28 in falls and 1.05 in rises. Its mean excess over BTC-USD is −0.109% a period.
- **Factors.** Against Fama and French's five factors and momentum, its loading on the market is 1.14 and on profitability (RMW) −0.64, with an R² of 9%. Stock factors explain little of a coin book.
- **Tails.** The lower tail exponent is 2.96 ± 0.21, below 4, so errors that rest on kurtosis, such as the DSR's, may not hold.
- **No split after a source.** The spec sets no `source`, so the record has no out-of-sample section.

## What it had to do without

- **More than one year of history.** The stock signal is a mean over many past years of the same month. These coins have at most ten years, and most have fewer than seven, so the rule reads one year only. A mean over two or three years would start later and rank fewer coins, and it would be a new trial in this family.
- **The calendar flows themselves.** The mechanism names token releases, upgrades and tax sales, but the registry has no schedule of any of them. The rule reads only last year's return in the month, which also holds every other news of that month. The spec records token-release schedules under `wanted`.
- **A wide universe.** The rule ranks 14 coins at most, and fewer than five before late 2018. Four of 14 is a coarse cut, and one coin's crash moves a month's book.
- **Market values.** Without each coin's market value as known then, the test can't separate a seasonal signal from size or from the reversal of small coins after a boom. The spec records CoinGecko's market values under `wanted`.

## Literature issues

- None opened. Heston and Sadka (2008) is #1652, and Keloharju, Linnainmaa and Nyberg (2016) is #1651. Liu, Tsyvinski and Wu is in `docs/literature/crypto-risk-factors.md`.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.27 to +0.28, and the largest drawdown goes from 98.8% to 98.7%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.

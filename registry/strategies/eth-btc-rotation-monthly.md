## In brief

- **Claim:** Between bitcoin and ether, last month's stronger coin keeps outrunning the other, so holding it beats holding both.
- **Rule:** At the start of each month, hold all of the book in whichever of BTC-USD and ETH-USD has the higher 30-day return.
- **Result:** Sharpe +0.69 against 1/N's +0.92 from 2014 to 2026, with a drawdown of 88% against 89%; candidate.

## The claim

Between bitcoin and ether, the coin that rose more over the last month keeps rising more over the next month. So a book that holds only last month's winner of the two, and changes coin at most once a month, beats a book that holds both in equal halves.

## The mechanism

Liu, Tsyvinski and Wu find that crypto momentum is a priced factor, and that it lives in the larger coins. Their explanation is investor attention and slow reaction: news about one coin, such as an upgrade, a fund that holds only bitcoin, or a wave of activity on ether's chain, reaches prices over weeks. Flows chase the coin that is in the news, and the trend in the ratio of the two coins lasts. The ones who lose are the holders who rebalance into the coin that has fallen behind, expecting the ratio to revert.

The hourly test of this pair, `eth-btc-momentum-hourly`, earned a gross Sharpe ratio of about 1.56 over two years, but traded too often to keep it after costs. A monthly rule trades at most twelve times a year, so the costs take much less. It also has a sample of more than ten years, not two.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018. The publication date is the working paper's year, 2019. Its momentum is strongest at one to four weeks: the three-week strategy, top fifth minus bottom fifth, earns 4.1% a week before costs (t = 2.74), and 4.2% a week among the coins above the median size.
- The related trials on this pair: `eth-btc-ratio-hourly` (mean reversion, rejected) and `eth-btc-momentum-hourly` (three-week momentum, long-short, hourly, rejected after costs). This unit is a new rule, not a revision of them: it is long only, monthly, and on a one-month lookback. Their results were seen before this thesis was written.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Yahoo's daily bars. Coins trade every day.
- Score: each coin's return over the last `lookback: 30` daily bars, about one month, the long end of the paper's one-to-four-week range.
- Sizing: `side: long`, `top: 1`, `weights: equal`. Hold all of the book in the coin with the higher score. There is no threshold and no cash filter, so the book is always in one coin.
- Horizon: monthly. The rule acts at the start of each month.
- Benchmark: 1/N of the two coins.
- Costs: the coins' spreads are range-estimated (#1175).

Two coins can't be ranked into fifths, so the rule ranks the pair, long only, because the draw's market is spot crypto and shorting a coin costs a borrow fee that the harness doesn't model.

## The result expected, and what refutes it

Expected: a mean return a month above 1/N's, and a Sharpe ratio above 1/N's, with a drawdown about as deep as 1/N's, since the book is always in a coin.

Refuted if the Sharpe ratio after costs is at or below 1/N's, or the deflated Sharpe ratio is below the harness's level. Before ETH-USD's series starts, BTC-USD is the only coin with a score, so the book holds it. ETH-USD on Yahoo starts later than BTC-USD, so the comparison of the two runs from then on, and almost the whole backtest is after the source's sample end of 2018, and the `after the source` check covers nearly all of it.

## The result

The test: `scripts/backtest.py eth-btc-rotation-monthly`, on Yahoo's daily prices from 2014-11-02 to 2026-12-03 (4,415 periods), with idle cash at the three-month bill rate and UK tax. Before ETH-USD's series starts in November 2017, the book holds BTC-USD.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.991 against the level 0.95, over 1 trial. StepM doesn't reject zero alpha, and the mean excess over the benchmark after costs and tax is −0.000468 a period, so it isn't a paper trade. The label says only that the return isn't noise. It doesn't say that the rule beats holding both coins.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +28.7% | +53.7% | +48.7% |
| Sharpe ratio | 0.69 | 0.95 | 0.92 |
| Maximum drawdown | −88.2% | −83.4% | −88.6% |

It is always fully in one coin. Its beta to the benchmark is 1.01, and its turnover is 0.026 of the book a day, about nine full switches a year.

**The thesis didn't hold.** The Sharpe ratio, 0.69, is below 1/N's 0.92, and the thesis named that as a refutation. The return a year is 20 points below 1/N's, with the same drawdown. Last month's winner of the pair didn't keep winning often enough to pay for holding one coin in place of two.

**After the source.** The source's sample ends in 2018. In the 2,894 periods after it, the Sharpe ratio is 0.44 against the benchmark's 0.88, and the mean excess is −0.062% a period. Before it, in the 1,521 periods mostly of bitcoin alone, the Sharpe ratio is 1.19 against 1.15. So the edge did not hold after the source's date: the rule lost to 1/N in the years when it had two coins to choose from.

Two things weigh on it:

- **Costs.** The harness's trading-speed check finds that costs take 91% of the Sharpe ratio before costs, over Carver's limit of a third. Each switch trades the whole book twice, out of one coin and into the other, and Yahoo's spread for the coins is estimated from each bar's range, so it is mostly the bar's volatility. A quoted spread would cost much less, but the rule's gross edge over 1/N is small in any case.
- **No diversification.** Holding one coin in place of two gives up the diversification of the pair for the bet on its trend, so the volatility, 72% a year, is above buy and hold's 66%.

## What it did without

- Two coins in place of the paper's cross-section of hundreds, so the rule ranks a pair, not fifths.
- A 30-day lookback stands for "one month" and was not searched. The paper's strongest horizon is three weeks.
- Both coins are survivors, on unregulated venues, with Yahoo's prices and a spread estimated from daily ranges.
- The comparison of the two coins runs only from November 2017, about nine years.

The `wanted` entry in the spec asks for quoted exchange spreads and a survivor-free cross-section of coins, which would test monthly crypto momentum as the paper defines it.

## Literature issues

Liu, Tsyvinski and Wu (2022) is already reviewed in `docs/literature/crypto-risk-factors.md`. No new source was cited, so no new issue was opened.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-09-02, not 2014-11-02. The Sharpe ratio went from +0.69 to +0.92. The verdict doesn't change: candidate.

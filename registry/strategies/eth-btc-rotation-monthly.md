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

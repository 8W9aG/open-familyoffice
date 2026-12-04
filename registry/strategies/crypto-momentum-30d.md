## The claim

Each of bitcoin and ether trends over one month. A coin that rose over the last 30 days tends to keep rising in the next month, and a coin that fell tends not to recover in it. So a book that holds each coin for the month only while its last 30-day return is above zero, and holds bills for that coin's half otherwise, earns a higher Sharpe ratio than holding both coins all the time, with a smaller drawdown.

## The mechanism

Liu, Tsyvinski and Wu find that crypto momentum is a priced factor at horizons of one to four weeks, and that it is strongest in the larger coins. The explanation is investor attention and slow reaction: news and flows reach coin prices over weeks, and buyers chase a coin that is rising. The ones who lose are the holders who buy into a coin that has fallen and expect it to recover within the month, and the sellers who leave a rising coin too early.

The rule is long or out, never short, so it also works as a filter for crash months. Crypto's worst drawdowns (2018, 2022) were long declines, and a rule that is out of a coin after a down month misses part of each.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018. The publication date is the working paper's year, 2019. The three-week strategy, top fifth minus bottom fifth, earns 4.1% a week before costs (t = 2.74), and 4.2% a week among the coins above the median size. The paper ranks a cross-section of coins. Two coins can't be ranked into fifths, so this rule judges each coin on its own past return: time-series momentum, not cross-sectional.
- The related trials on these two coins, all seen before this thesis was written: `crypto-momentum` (7-day lookback, weekly), `crypto-momentum-90d` and `crypto-momentum-180d` (weekly), `crypto-faber-10m` (10-month mean, monthly) and `eth-btc-rotation-monthly` (the pair ranked on 30 days, monthly, rejected against 1/N). This unit is a new rule, not a revision of any of them. It is the only one with a one-month lookback that is checked monthly and judges each coin on its own.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Coinbase Exchange's daily bars (#1701). Coins trade every day.
- Score: the coin's price. Filter: the coin's return over the last `lookback: 30` daily bars is above zero. That is about one month, the long end of the paper's one-to-four-week range.
- Sizing: `side: long`, `weights: equal`, `cap: half`. Each coin that passes the filter has half of the book. The half of a coin that fails is in three-month bills.
- Horizon: monthly. The rule acts at the start of each month.
- Benchmark: 1/N of the two coins.
- Costs: the harness's cost model for the coins.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above 1/N's, and a maximum drawdown well below 1/N's, because the rule is out of a coin in months after it fell.

Refuted if the Sharpe ratio after costs is at or below 1/N's, or if the deflated Sharpe ratio is below the harness's level. Almost the whole backtest is after the source's sample end of 2018, so the `after the source` check covers most of it. If the edge holds before 2019 but not after it, the thesis fails out of sample.

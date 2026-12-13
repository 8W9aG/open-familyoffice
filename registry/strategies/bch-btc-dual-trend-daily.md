## The claim

Between bitcoin cash and bitcoin, the coin whose close is further above its own 30-day mean keeps doing better over the next day. So a book that holds, each day, only the stronger of the two, and holds bills when neither closes above its 30-day mean, beats a book that holds both in equal halves, with a smaller drawdown.

## The mechanism

Bitcoin cash is a fork of bitcoin from August 2017. The two coins share their history before the fork and their mining algorithm, so news about the parent reaches the fork, and news about the fork (a change to its rules, a split of its own, a listing or delisting) reaches it alone. Liu, Tsyvinski and Wu find that crypto momentum is a priced factor among the larger coins, and they explain it with slow reaction to news. If news about one coin reaches its price over days, not at once, then the coin that has trended up recently should keep outrunning the other.

The filter on its own trend adds a second, time-series leg: when neither coin is above its 30-day mean, the crypto market as a whole is falling, and the book holds bills. Who loses to it: holders who keep both coins through a long fall of the fork against its parent, as bitcoin cash had from 2018, and buyers who come in late to the coin that is falling behind.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018, and the publication the year 2019. BCH-USD on Coinbase starts in December 2017, so almost all of this test is after the source's sample.
- The related trials: `eth-btc-rotation-monthly` (the same idea on bitcoin and ether, monthly, always in one coin; candidate, but below 1/N after costs) and `fil-btc-own-trend-gate` (a coin's own 50-day trend as a gate; rejected). This unit is a new rule: daily, on the fork and its parent, scored by the close over its mean, with a filter to bills.

No new source was read: this run is unattended and builds from `docs/literature/` only.

## What the dependency graph says

Neither `docs/tickers/BCH-USD.md` nor `docs/tickers/BTC-USD.md` exists yet, and `registry/graphs/suggested-edges.json` (the build as of 2020-01-01) has no edge onto BCH-USD or BTC-USD. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: BCH-USD and BTC-USD, Coinbase Exchange daily bars. Coins trade every day.
- Score: each coin's close over the mean of its last `window: 30` daily closes.
- Condition: the score is above `level: 1`, so the coin closes above its 30-day mean.
- Sizing: `side: long`, `top: 1`, `weights: equal`. Hold all of the book in the coin with the higher score that passes the condition. When neither passes, hold bills.
- Horizon: daily.
- Benchmark: 1/N of the two coins (the default).
- The 30-day window and the level 1 are this thesis's own choices, and no other value is tried.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above 1/N's, and a maximum drawdown well below 1/N's, since the book is in bills through the long falls.

Refuted if the Sharpe ratio after costs is at or below 1/N's, or the harness's verdict is `rejected`. Costs are the main risk: a daily switch between two coins and bills can trade often, and each switch trades the whole book.

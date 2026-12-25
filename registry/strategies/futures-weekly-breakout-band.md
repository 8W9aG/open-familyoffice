# Weekly Bollinger breakout with a midline exit across agricultural and Treasury futures

Draw `draw-1218140116`: a revise draw for a weekly strategy in the futures market. It revises `futures-weekly-breakout`, and is a new trial in that family. This thesis is committed before any test.

## What failed before

`futures-weekly-breakout` held each of `ZN`, `ZS`, `ZW`, `LE` and `ZC` while its 63-day price z-score was above 1.0, and was rejected. Its write-up found two faults:

1. **Churn.** The rule had no memory. A contract that moved about z = 1.0 went in and out of the book: 543 entries in 1,363 weeks, with holds of 3.5 to 4.0 weeks. Costs were 134% of the Sharpe ratio before costs, four times Carver's one-third limit. The net total return was −23.4% against +62.6% gross.
2. **No gross edge.** Before costs, the book earned +1.86% a year against bills' +1.92%.

This revision changes only the first fault. It does not claim to fix the second, and the result will show whether the second remains.

## The claim

A breakout that opens at z > 1.0 and stays open until z falls to 0 (the 63-day mean) trades far less than the stateless gate. So its costs fall below one-third of its gross Sharpe ratio, and its net return after costs and UK tax beats three-month Treasury bills.

## The mechanism

A channel breakout in the trend-following literature opens at one line and closes at another. Szakmary, Shen and Sharma (2010) and Carver (2023, Strategy 16, `docs/literature/advanced-futures-trading-strategies.md`) both use an exit inside the band, so that a trend is held while it lasts and a small move about the entry line does not trade. Hurst, Ooi and Pedersen (2017, `docs/literature/century-of-trend-following.md`) find trend premia in bonds and agricultural commodities over many decades. Carver's trading speed limit says that a rule must keep its costs below one-third of its gross Sharpe ratio. The stateless rule broke that limit because of churn, not because of the size of each trade.

The traders who lose to a trend are those who react slowly to a supply shock, a crop report or a rate cycle: hedgers who reprice in steps, and investors who rebalance late. A longer hold keeps more of each trend, if trends exist in these contracts.

The original write-up found the opposite in the pooled data: contracts below z = −1.0 earned more the next week than contracts above z = 1.0. That split was found after the test, so this revision does not use it. A longer hold of breakouts may make the gross result worse, not better, if these contracts revert at a quarter's horizon.

## The sources

- Szakmary, A. C., Shen, Q. and Sharma, S. C. (2010). Trend-following trading strategies in commodity futures: A re-examination. *Journal of Banking & Finance* 34(2), 409–426. Queued for review in #1268. Not read here (unattended run), so this thesis gives no sample end or publication date from it.
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`, reviewed): breakout rules and the trading speed limit.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing (`docs/literature/century-of-trend-following.md`, reviewed).
- Marshall, B. R., Cahan, R. H. and Cahan, J. M. (2008), the counter-view that technical rules on commodity futures do not beat buy-and-hold after data-snooping controls (#1295). The spec keeps the parent's `source`, this paper, published in 2008, so the after-the-source check compares like with like.

## What the dependency graph says

The latest build has no usable edge for `ZC` (`docs/tickers/ZC.md`, section 4). The other four contracts have no ticker report. The rule uses no graph edge.

## The exact rule

- Tickers: `ZN`, `ZS`, `ZW`, `LE`, `ZC` (Yahoo Finance continuous front-month futures, CME/CBOT). The same as the parent.
- Horizon: `weekly`.
- Parameters: `lookback: 63`, `open: 1.0`, `close: 0.0`, `hold: 63`, `vol_window: 63`, `cap: 0.25`, `zero: 0`.
- Condition: `band(zscore(price, 63), open 1.0, close 0.0, window 63) > 0`. A contract opens long when its z-score is above 1.0. It stays long until its z-score is at or below 0, or until 63 bars pass since its z-score was last above 1.0.
- Sizing: inverse 63-day volatility, long only, at most 25% each. The rest earns bills (`DTB3`).
- Benchmark: `cash` (`DTB3`), as for the parent.
- The new values, `close: 0.0` (the midline) and `hold: 63` (one quarter, the same as the lookback), are chosen before the test and are not tuned.

## The result expected, and what refutes it

Expected: far fewer entries than the parent's 543, and costs below one-third of the gross Sharpe ratio. The net result is uncertain, because the parent had no gross edge over bills, and the pooled data hinted at reversion. A rejected verdict is likely.

Refuted as a tradable rule if the mean excess return over bills after costs and UK tax is at or below zero, or if the deflated Sharpe ratio is below 0.95. The fix to churn is refuted if costs stay above one-third of the gross Sharpe ratio. The trend premise is refuted if the gross return does not beat bills.

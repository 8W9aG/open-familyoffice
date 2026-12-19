# Tezos while it beats bitcoin over three weeks, else bitcoin, measured hourly

Draw `draw-1219060913` (explore, crypto, hourly). The idea is the second one in the ideas section of the XTZ-USD report (`docs/tickers/XTZ-USD.md`, `data_through: 2026-12-16`).

## The claim

Over three weeks, Tezos (`XTZ-USD`) continues its return against bitcoin (`BTC-USD`). So a book that holds Tezos only while its 504-hour (three-week) return is above bitcoin's, and holds bitcoin otherwise, beats an equal mix of the two coins held.

## The mechanism

Liu, Tsyvinski and Wu (2022) find three-week momentum in the cross-section of weekly coin returns. It is in coins above the median size, and not in small coins ([crypto-risk-factors](../../docs/literature/crypto-risk-factors.md)). Their explanation is investor under-reaction to news and attention, which is slow in coins as in stocks. Against bitcoin, an altcoin's relative return is its own news, without the market's. When the coin's own story is good, buyers come over weeks. When it is bad, holders sell over weeks. The person who loses is the one who holds the altcoin through its slow fall against bitcoin, or who keeps only bitcoin through an altcoin's run.

Bitcoin is the side that the book holds when Tezos lags, not bills. So the rule keeps the market's exposure all the time and bets only on the spread between the two coins.

## The sources

- Liu, Tsyvinski and Wu (2022), "Common risk factors in cryptocurrency", *Journal of Finance* 77(2). Sample end 2018, published as a working paper in 2019, as `crypto-momentum-cross-section-3w` gives them.
- The XTZ-USD report, `docs/tickers/XTZ-USD.md`, with `data_through: 2026-12-16`. The idea comes from the report. The report saw that XTZ-USD lost most of its value against bitcoin from 2021 to 2026. So the idea carries hindsight, and it is the main source for the after-source check: `sample_end: 2026-12-16`. The window after it is a few days only, so that check says almost nothing yet.

This is a trial in the `crypto-momentum` family, as the report says, because `crypto-momentum-cross-section-3w` ranked coins on the same three-week return and was rejected.

## What the dependency graph says

Section 4 of the report says that the latest build has no usable edge into or out of XTZ-USD. The rule uses no graph edge.

## The exact rule

- Tickers: `XTZ-USD` and `BTC-USD`, both Coinbase Exchange pairs (regulated, `coinbase-advanced-us` fees, range-estimated spreads).
- Each hour, for XTZ-USD: d = its return over the last 504 hourly bars less `BTC-USD`'s return over the same bars. For BTC-USD, d is 0.
- A band on d: Tezos's side opens when d is above `open` = 0.05 (5 percentage points in three weeks), and closes when d is at or below `close` = 0, or 2,160 hours (90 days) after the last hour that d was above 0.05.
- The book holds the whole of one coin, `top: 1`, long only. That is Tezos while the band is open, else bitcoin. A tie goes to BTC-USD.
- The 5% line is this unit's own. It is set before the test so that a d near 0 doesn't switch the book each hour, and each switch costs two fills. The suggestion in the report used the plain sign, d > 0.
- Benchmark: the equal mix of the two coins that the report names. The harness's verdict reads buy and hold, which buys each coin with an equal share at the start and doesn't rebalance. It also reports 1/N, rebalanced each hour.

## The result expected, and what refutes it

Expected: a Sharpe ratio, net of costs, above the equal mix's, and a smaller drawdown than XTZ-USD's, because the rule held mostly bitcoin through Tezos's fall. Because the report saw that fall, a good full-sample result is not by itself evidence.

Refuted if the rule's Sharpe ratio net of costs is not above the equal mix's over the full sample, or if the cost of the switches takes more than half of its gross excess over the mix. The report's test is the span after 2026-12-16, which the harness reports as the after-the-source check.

# Tezos while it beats bitcoin over three weeks, else bitcoin, measured hourly

Draw `draw-1219060913` (explore, crypto, hourly). The idea is the second one in the ideas section of the XTZ-USD report (`docs/tickers/XTZ-USD.md`, `data_through: 2026-12-16`).

## In brief

- **Claim:** Tezos continues its three-week return against bitcoin, so holding it only while it leads bitcoin beats an equal mix of the two.
- **Rule:** Each hour, hold XTZ-USD from a 504-hour lead over BTC-USD above 5 points until the lead is at or below zero, else hold BTC-USD.
- **Result:** Sharpe +0.22 against buy and hold's +0.91 from 2015 to 2026, with a drawdown of 100% against 84%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-xtz-beats-bitcoin-hourly`, on Coinbase Exchange's hourly bars from 2015-01-22 to 2026-12-19 (104,380 hourly periods), with the coinbase-advanced-us fees, range-estimated spreads and UK tax. XTZ-USD starts in August 2019. Before that the rule holds BTC-USD alone, as does the benchmark, so the years 2015 to 2018 are the same in both. It is the 15th trial in the `crypto-momentum` family.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.248 against the level 0.95, over 15 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark is −0.000038 a period after costs and tax. The drawdown, 99.1%, is over the cap of 50%.

**The thesis is refuted.**

| Metric | This rule, net | Buy and hold | 1/N, reset hourly |
| --- | --- | --- | --- |
| A year | +3.0% | +49.2% | +25.3% |
| Volatility | 86.6% | 80.2% | |
| Sharpe ratio | +0.47 | +0.93 | +0.69 |
| Max drawdown | −99.1% | −84.2% | −93.9% |

- **(1) Sharpe ratio above the equal mix's: fails.** +0.47 against buy and hold's +0.93 and the hourly 1/N's +0.69. From the record's hourly series, from 2019-08-22, when the rule can first hold Tezos, the rule's Sharpe ratio is about −0.08 against the benchmark's +0.56, and its return is about −37% a year against +14%.
- **(2) Costs at most half of the gross excess: fails.** There is no gross excess to share. Costs take 47% of the Sharpe ratio before costs, so before costs it is about +0.89, still below the benchmark's +0.93. The turnover is 0.39% of the book an hour, about 34 times the book a year. By a count from the hourly closes, the 5-point band still switched the book 15 to 78 times a year (78 in 2021), and each switch is two fills.
- **Year by year,** from the record's series: 2021 −41% against +83%, 2022 −92% against −74%, 2023 +24% against +135%, 2024 +7% against +109%. The rule held Tezos in 19% to 40% of hours each year. It bought Tezos after a three-week lead, and on most entries the lead didn't last long enough to pay two fills. Over the full sample the timing added nothing before costs, so the three-week lead of XTZ-USD over BTC-USD didn't continue. The XTZ-USD report's long fall against bitcoin was a trend over years, and a 504-hour signal doesn't catch it.
- **After the source:** the span after 2026-12-16 has 54 hours. Its Sharpe ratio of +22.5 against +17.6 is noise.
- The drawdown is the rule's own, from 2021-02-14 to 2026-12-16: it lost on most entries into Tezos, and paid two fills on each.

## What it had to do without

- **Quoted spreads.** The spreads are range-estimated from each hour's high and low (#1175), and they are widest in the volatile hours after a run, when the rule buys. Costs explain most of the gap in Sharpe ratio, about 0.42 of 0.46, but not all of it: before costs, the rule is still a little below the benchmark.
- **One altcoin.** The report suggests the rule for XTZ-USD or for each of the 14 coins. The grammar's `top: 1` can say "this coin, else bitcoin" for one pair only. A book of 13 such pairs, each with its own sleeve, needs a sleeve operator that the grammar doesn't have.
- **No market values.** Liu, Tsyvinski and Wu find momentum in coins above the median size. By 2021, Tezos was not a large coin.

## Literature issues

None opened. The sources are reviewed in `docs/literature/crypto-risk-factors.md`, and the report is in `docs/tickers/XTZ-USD.md`.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.22 to +0.30, and the largest drawdown goes from 99.9% to 99.7%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.

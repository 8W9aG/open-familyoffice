# Bitcoin and ether in the four hours after each funding time, after a run-up

Draw `draw-1212193243`: a revise draw for an hourly strategy in the crypto market, of `crypto-funding-hour-runup`. This thesis was written before any test. The family is `crypto-funding-hour`, and this unit is its third trial.

## In brief

- **Claim:** After a run-up, the buying back after a perpetual-futures funding time lasts four hours, so holding those hours pays after costs.
- **Rule:** Hold BTC-USD or ETH-USD long, each in half the book, in the four hours after 00:00, 08:00 and 16:00 UTC only when it rose over 5% in the 72 hours before, else bills.
- **Result:** Sharpe -16.77 against 1/N's +0.78 from 2015 to 2026, with a drawdown of 100% against 90%; rejected.

## The claim

After a run-up, the buying back that follows a perpetual-futures funding time (00:00, 08:00 and 16:00 UTC) goes on for more than one hour. So holding BTC-USD or ETH-USD long in the four hours after each funding time, only when that coin rose more than 5% over the 72 hours before, earns a positive return after costs. Its Sharpe ratio is above that of `crypto-funding-hour-runup`, which held only the first hour.

## What failed in the unit that this revises

`crypto-funding-hour-runup` was rejected, with a Sharpe ratio of -8.12. Its write-up found two causes:

1. **Costs.** Each held hour was one round trip. A range-estimated spread on an hourly bar is far larger than the hour's mean return (#1175), so the costs took more than the whole gross return.
2. **No gross edge after the source's date.** Its held hours earned about 2 bp (BTC-USD) and 11 bp (ETH-USD) before costs over the whole sample. All of that came before June 2021, and it was not significant there. From June 2021, neither coin earned anything in the held hour.

This revision addresses the first cause: it holds four hours for each round trip, in place of one. So each spread paid buys four times the exposure. It changes nothing else: the same coins, the same funding times, the same 72-hour run-up of 5%. The second cause is a reason to expect the claim to fail again. If the buying back after a settlement is spread over several hours, a one-hour window saw only part of it. Then the four-hour window shows a gross return after June 2021 that the one-hour window missed. If it does not, the mechanism is not there.

## The mechanism

As in `crypto-funding-hour-runup`. After a run-up, leveraged longs crowd into the perpetuals, the premium over spot widens, and funding is high. Schmeling, Schrimpf and Todorov link crypto carry to "trend-chasing and attention by smaller investors seeking leveraged upside exposure to crypto assets in boom periods". A long gains the most from closing before a settlement and opening again after it when funding is high. If enough longs do this, they sell into the settlement and buy back after it. Not every long reopens at once: some wait for a better price, and some reopen on a later signal. So the buying back can last for more than one hour. The ones who lose to it are the longs who pay the spread twice to skip one funding payment.

## The sources

- Hansen, P. R., Kim, C. and Kimbrough, W. (2021). Periodicity in Cryptocurrency Volatility and Liquidity. arXiv:2109.12142. The main source, for the funding times and the spikes in volume and volatility at them. The sample ends on 31 May 2021. It was first posted on 24 September 2021. It reports volume and volatility, not returns. It is issue #1729.
- Schmeling, M., Schrimpf, A. and Todorov, K. (2023). Crypto carry. BIS Working Paper 1087, published on 4 April 2023. For the link between boom periods and a high premium of futures over spot. Its sample end could not be read, so it gives none here. It is issue #1916.
- Baur, Cahill, Godfrey and Liu (2019): time-of-day effects in bitcoin's returns that do not persist (issue #1730). A reason to expect the claim to fail.
- Heston, Korajczyk and Sadka (2010), `docs/literature/intraday-periodicity.md`. Intraday patterns in stock returns that are real before costs but that no strategy profits from after the spread. The same risk applies here.

No web search was done: this is an unattended run (#1528).

## What the dependency graph says

Neither BTC-USD nor ETH-USD has a ticker report in `docs/tickers/`. The graph (`registry/graphs/all.json`) is built on daily series from Yahoo Finance and FRED, and `registry/graphs/suggested-edges.json` names neither coin. The rule is about hours of the day, which a daily graph can't see. So the thesis uses no edge from the graph.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Coinbase Exchange's hourly bars. Family: `crypto-funding-hour`.
- Gate, for each coin on its own: act on the bars that start at 23:00 to 02:00, 07:00 to 10:00 and 15:00 to 18:00 UTC. So the book holds 00:00 to 04:00, 08:00 to 12:00 and 16:00 to 20:00 UTC (`clock` reads the start of the bar that the rule acts on, and the position is held through the next bar). And the coin's return over its last 72 hourly bars is above 5% (`return(price, 72) > 0.05`), read at each bar, as in the unit that this revises.
- Sizing: equal weights, long only. A coin that passes the gate holds half the book. The rest is in bills.
- Benchmark: the default, 1/N of the two held long.
- Source split: Hansen, Kim and Kimbrough's sample end, 2021-05-31.

## The result expected, and what refutes it

Expected: a mean return after costs above zero, a Sharpe ratio above `crypto-funding-hour-runup`'s -8.12, and a gross mean return of the held hours above zero after 2021-06-01.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio over the family's three trials is below the harness's level, or the gross mean of the held hours after 2021-06-01 is not above zero. The last is the test of the mechanism, because the range-estimated spreads overstate the costs (#1175).

## The result

The test: `scripts/backtest.py crypto-funding-four-hours-runup --family`, on Coinbase Exchange's hourly bars from 2015-01-04 to 2026-12-12 (104,659 periods), with idle cash at the three-month bill rate. ETH-USD starts on 2016-05-23. The same call reran the family's two earlier members, so each record counts three trials.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 3 trials. StepM doesn't reject a zero alpha.

| Metric | This unit, net | `crypto-funding-hour-runup`, net | 1/N of the two, held long |
| --- | --- | --- | --- |
| A year | -99.9% | -99.5% | +39.8% |
| Sharpe ratio | -16.63 | -13.67 | +0.82 |
| Max drawdown | -100.0% | -100.0% | -90.2% |
| Time in market | 13.8% | 3.5% | 100% |
| Turnover a period | 0.082 | 0.059 | |
| Costs, over the starting capital | 136% | 95% | |

The Sharpe ratio of `crypto-funding-hour-runup` is -13.67 in its record on `main` and in this rerun. Its write-up gives -8.12, from an earlier run of the harness. Its verdict did not change, and neither did that of `crypto-funding-hour` (-33.40).

**Costs.** The four-hour window held a coin four times as many hours as the one-hour window, but turnover rose only by two fifths. So the cost of each held hour fell by about two thirds, as the revision intended. That was not enough. The harness's trading-speed check says the costs take about 25 times the Sharpe ratio before costs. The gate is read at each bar, so a coin whose 72-hour return crosses 5% inside a window enters or leaves in the middle of it. That adds some trades.

**Before costs, the extra hours earned nothing after the source's date.** The mean gross return of the held hours was computed from the same hourly bars, outside the harness, because the harness's before-costs measure is unsound once the equity has collapsed (#1583). A held hour's return is its close over the close of the bar before it. The gate is the coin's return from the close 74 hours before to the close 2 hours before, the last close the rule can read.

| Hours held, mean gross return | BTC-USD | ETH-USD |
| --- | --- | --- |
| All four hours, whole sample | +2.04 ± 0.94 bp (8,544 hours) | +2.62 ± 1.13 bp (10,377 hours) |
| All four hours, to 2021-05-31 | +2.79 ± 1.31 bp (5,586) | +4.81 ± 1.73 bp (6,163) |
| All four hours, from 2021-06-01 | +0.64 ± 1.16 bp (2,958) | -0.58 ± 1.17 bp (4,214) |
| The first hour only, from 2021-06-01 | +0.02 ± 2.62 bp (739) | -2.09 ± 2.72 bp (1,051) |
| Hours two to four, from 2021-06-01 | +0.84 ± 1.28 bp (2,219) | -0.07 ± 1.27 bp (3,163) |
| Every hour, from 2021-06-01 | +0.21 bp | +0.15 bp |

The ± is one standard error. Before June 2021, the held hours earned a few basis points, and the later hours earned about as much as the first. From June 2021, the hours two to four earned no more than any hour, within one standard error. So the one-hour window did not miss a buying back spread over the next hours. These are my own computations. The first-hour means before June 2021 differ from those in `crypto-funding-hour-runup`'s write-up for ETH-USD (+5.57 bp here against +19.88 bp there), probably because this script skips bars with a close at or below zero.

**The thesis did not hold.** It fails on all three counts: the mean return after costs is below zero, the deflated Sharpe ratio is below the level, and the gross mean of the held hours after 2021-06-01 is not above zero for either coin. The Sharpe ratio is also below that of the unit that this revises.

**After the source.** The backtest is split at Hansen, Kim and Kimbrough's sample end, 2021-05-31. The Sharpe ratio was -16.00 before it, against 1/N's +1.49, and -18.15 after it, against 1/N's +0.22. The mean excess over the benchmark was negative on both sides, so there was no edge after the source's date.

## What it did without

- **The funding rate itself.** The 72-hour run-up is a proxy for high positive funding, as in the unit that this revises. A funding-rate history stays under `wanted`.
- **A quoted spread.** The coins' spreads come from the range estimator, which overstates them on hourly bars (#1175). No page with a quoted spread could be read in an unattended run. Coinbase's quotes are added under `wanted`. With a real spread of a few basis points, the net result after June 2021 would still be near zero, because the gross mean is.
- **A sound before-costs measure in the harness** (#1583). The gross means here were computed outside the harness.
- **Clean early data.** The data-quality check flags Coinbase's 2015 bars, as for the earlier members.

## Literature issues opened

None. Hansen, Kim and Kimbrough (2021), Baur, Cahill, Godfrey and Liu (2019) and Schmeling, Schrimpf and Todorov (2023) are already issues #1729, #1730 and #1916. Heston, Korajczyk and Sadka (2010) has a page, `docs/literature/intraday-periodicity.md`.

The family has now tried every hour after a settlement, the first hour after a run-up, and four hours after a run-up. None earned a gross return after June 2021. A further trial needs the funding rate itself, not another window.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −16.77 to −16.71, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.

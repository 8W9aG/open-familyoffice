# A month of New York opening hours in bitcoin and ether, held through a band

Draw `draw-1223100243`: a revise draw for `crypto-intraday-momentum-timed` (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** When most of the last month's New York opening hours rose, bitcoin and ether go on rising long enough to pay the fees.
- **Rule:** Each coin holds a half sleeve from when its month of 09:00 to 10:00 New York votes sums above 5 until the sum is 0 or less, else bills.
- **Result:** Sharpe +0.74 against buy and hold's +0.96 from 2015 to 2026, with a drawdown of 50% against 90%; rejected.

## What failed in `crypto-intraday-momentum-timed`

`crypto-intraday-momentum-timed` traded one hour a day in the direction of the day's first hour. It paid a full round trip each day, and its costs took all of its capital. Each of the family's other five trials failed the same way.

The last one, `crypto-intraday-momentum-ny-afternoon`, found a small edge before costs. Bitcoin's 11:00 to 16:00 New York return followed the sign of its 09:00 to 10:00 return by +0.079% a day (t 3.12). Ether's edge was +0.038% (t 1.03). A round trip costs about 1.8% in fees alone, so no rule that trades each day can keep such an edge.

This revision keeps the signal, the sign of the 09:00 to 10:00 New York hour, and changes how often the book trades. It adds up a month of those signs, and holds one position for as long as they lean up.

## The claim

When most of the last month's New York opening hours rose, bitcoin and ether go on rising for days or weeks. A position that opens on a clear majority, and closes only when the majority is gone, trades a few times a year. So it can pay the fees, and it beats holding both coins.

## The mechanism

- **Why the opening hour.** US funds, brokers and market makers start work at about 09:00 New York time. If they fill large orders over days, their demand shows in that hour again and again. One hour's sign is mostly noise. Thirty of them say more about which way that demand leans.
- **Why it lasts.** Lou, Polk and Skouras (2019) find that a stock's intraday return in one month predicts its intraday return in the next. They read it as groups of investors who keep trading at the same time of day. This thesis takes that idea to crypto, which the paper doesn't test.
- **Why a band.** Gârleanu and Pedersen (2013) show that a trader who pays costs must trade more slowly than the signal moves. A band with separate lines to open and to close does that.
- **Who loses.** Holders who sell to that demand early in a long buying program, and short-term traders who pay fees on each day's signal.

## The sources

- **Shen, D., Urquhart, A. and Wang, P. (2022).** Bitcoin intraday time series momentum. *The Financial Review* 57(2), 319–344 (#1210). The main source, as for the family. The family's write-ups found no sample end and no day of publication, so the spec gives the year only.
- **Lou, D., Polk, C. and Skouras, S. (2019).** A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (`docs/literature/overnight-intraday-tug-of-war.md`). It gives the one-month window.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs. *The Journal of Finance* 68(6), 2309–2340 (`docs/literature/dynamic-trading-transaction-costs.md`).
- **The family's own write-ups.** The edge before costs above was measured on the same bars that this test reads. So the idea carries hindsight, and it counts as a trial in the family.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD. The graph is built on daily closes, so it has no edge between hours of one day. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, Coinbase Exchange's hourly bars. Horizon: hourly. `family: crypto-intraday-momentum`.
- **Votes:** each 09:00 to 10:00 New York hour is a vote: +1 when its return is above 0, and −1 when it is below 0. Weekends count too.
- **Lean:** the sum of the votes over the last `month: 720` hourly bars, about 30 votes.
- **Band:** a coin opens long when its lean is above `open: 5`, and closes when its lean is at or below `close: 0`. For 30 fair coin tosses the standard deviation of the lean is about 5.5, so the opening line is about one standard deviation. The band looks back `hold: 720` bars for its last opening, so a position also closes when no bar of the last month was above the line.
- **Sizing:** each coin has its own half of the book, long only. The rest earns three-month bills. Shorts are left out because a short pays the same fees and gives up crypto's drift.
- **Benchmark:** the default, the two coins held long.
- None of the values is tuned. The window is the source's month, and the lines follow from the count of votes.

## The result expected, and what refutes it

**Expected:** fewer than 15 round trips a year for each coin, costs under one third of the Sharpe ratio before costs, and a net Sharpe ratio above the benchmark's.

**Refuted if any of these is true:**

- The mean excess over the benchmark after costs is at or below zero.
- The deflated Sharpe ratio over the family's trials is below the harness's level.

**A check on the mechanism, fixed now.** The rule could work only because a month of any hour's signs follows the trend. So the write-up runs the same votes and band on each of the 24 New York hours, before costs, on the same bars. If the 09:00 hour isn't among the best 6 of the 24, the opening hour isn't special, and the mechanism fails even if the rule earns money. No other hour becomes a unit from this check.

## The result

The test: `scripts/backtest.py crypto-new-york-open-votes-hourly`, on Coinbase Exchange's hourly bars from 2015-01-31 to 2026-12-23 (104,264 periods; ETH-USD from 2016-05-23). Fills pay Coinbase Advanced's Intro tier and a spread estimated from each bar's range (#1175). Idle cash earns three-month bills, and the returns are before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 7 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark is −0.000060 a period. The drawdown of 50.4% is just over the cap of 50%.

| Metric | Strategy, net | Buy and hold | 1/N, reset hourly |
| --- | --- | --- | --- |
| Total | +1,014.7% | +17,767.5% | +4,900.0% |
| A year | +22.5% | +54.7% | +38.9% |
| Volatility | 31.5% | 77.5% | |
| Sharpe ratio | +0.74 | +0.96 | +0.81 |
| Max drawdown | −50.4% | −90.5% | −90.2% |

The book held a coin in 31.8% of the hours, with a mean gross exposure of 20.8%. Costs took 31% of the Sharpe ratio before costs, within Carver's limit of a third.

**After the source.** The split is at the end of 2022. Before it, the Sharpe ratio was +1.11 against buy and hold's +1.15. After it, the Sharpe ratio was −0.12 against +0.53. So the rule lost money against bills in the four years after the source.

**In the market.** Over its 33,208 hours in the market, the rule earned +0.008% an hour against buy and hold's +0.015%. A random exposure of the same size does as well 16% of the time (p 0.163), so the unit is not a candidate for the shared pool.

### The trades, before costs

This reads the same cached bars outside the harness. It is a check on the same rule, not a new trial.

| Coin | Trades | Median hold | Mean gain | Mean gain to 2022 | Mean gain from 2023 |
| --- | --- | --- | --- | --- | --- |
| BTC-USD | 44 | 17 days | +6.8% | +9.3% (32) | +0.3% (12) |
| ETH-USD | 33 | 23 days | +18.0% | +25.8% (23) | −0.1% (10) |

That is about four round trips a year in bitcoin and three in ether. A round trip costs about 1.8% in fees, so the trades from 2023 didn't pay for themselves.

### The 24 hours

The thesis fixed this check before the test: the same votes and band on each New York hour, before costs, with 24 rows to rank. The table gives the best five and the worst.

| Hour voted | Sharpe | To 2022 | From 2023 |
| --- | --- | --- | --- |
| 10:00 to 11:00 | 1.50 | 1.68 | 1.06 |
| **09:00 to 10:00 (the rule)** | 1.10 | 1.42 | 0.06 |
| 12:00 to 13:00 | 1.05 | 1.12 | 0.89 |
| 13:00 to 14:00 | 0.97 | 1.07 | 0.75 |
| 15:00 to 16:00 | 0.97 | 0.99 | 0.99 |
| 20:00 to 21:00, the worst | 0.33 | 0.55 | −0.29 |
| Both coins held | 1.02 | 1.18 | 0.60 |

The 09:00 hour ranks second of 24, inside the best 6 that the thesis asked for. That is weak support. The whole lead was made before 2023, and only three of the 24 hours beat holding both coins. The hour after it ranks first, but that is the best of 24 looked at after the fact. A rule on that hour would carry this search, so none is proposed here.

## Did the thesis hold?

**No.** Both refutations apply: the mean excess after costs is below zero, and the deflated Sharpe ratio is under the level.

Two of the three expectations held. The rule made far fewer than 15 round trips a year for each coin, and its costs stayed under a third of the Sharpe ratio before costs. So the band repaired what failed in `crypto-intraday-momentum-timed`, whose daily trades took all of its capital. What is left is a slow, long-only trend rule. It cut buy and hold's drawdown from 90% to 50%, and it gave up more return than that was worth. The opening hour told nothing about the next weeks after 2022.

The family's other six members were run again to count 7 trials each. Their returns and verdicts are the same as before.

## What it did without

- **Quoted spreads (#1175).** The spread is estimated from each bar's range. `crypto-quoted-spreads` is under `wanted` in the YAML. It wouldn't change the verdict, because the trades from 2023 had almost no gain before costs.
- **The size of each hour's move.** A vote counts only the sign, as the family's signal does.
- **Opening-hour volume by type of investor.** The mechanism is about large buyers who spread orders over days, and the bars don't show who trades.

The rule needed a faster `band` to run at all. #3923 added it, with the same values, before this test.

## Literature issues opened

None. Shen, Urquhart and Wang (2022) is #1210. Lou, Polk and Skouras (2019) and Gârleanu and Pedersen (2013) are reviewed in `docs/literature/`.

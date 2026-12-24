# A month of New York sessions in bitcoin and ether, held through a band

Draw `draw-1224051618`: a revise draw for `crypto-intraday-momentum-ny-afternoon` (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** When most of the last month's New York sessions rose, bitcoin and ether go on rising long enough to beat holding both.
- **Rule:** Each coin holds a half sleeve from when its month of 09:00 to 16:00 New York votes sums above 5 until the sum is 0 or less, else bills.
- **Result:** Sharpe +0.92 against buy and hold's +0.95 from 2015 to 2026, with a drawdown of 58% against 90%; rejected.

## What failed in `crypto-intraday-momentum-ny-afternoon`

`crypto-intraday-momentum-ny-afternoon` read the sign of the 09:00 to 10:00 New York return. It held that side from 11:00 to 16:00, long or short, each day. Its Sharpe ratio was −17.61, and its costs took 98.7% of capital.

The signal was not empty. Before costs, bitcoin's afternoon followed its morning by +0.079% a day (t 3.12), and ether's by +0.038% (t 1.03). But a round trip costs about 1.8% in fees alone. No rule that opens and closes each day can pay that from such an edge.

The family's seventh trial, `crypto-new-york-open-votes-hourly`, removed the daily trade. It summed a month of signs of the opening hour, and held through a band. Its costs were small enough, but its Sharpe ratio was +0.74 against buy and hold's +0.96. One hour is a noisy sample of a day's demand.

This revision keeps the slow band and reads the whole session that `crypto-intraday-momentum-ny-afternoon` was about. The morning is the signal that the unit read, and the afternoon is the part that it held. If the afternoon carries on the morning's flow, the sign of the full 09:00 to 16:00 return measures that flow better than the first hour does.

## The claim

When most of the last month's New York sessions rose, bitcoin and ether go on rising for weeks. A position that opens on a clear majority, and closes only when the majority is gone, beats holding both coins after costs.

## The mechanism

- **Why the session.** US funds, brokers and market makers trade from about 09:00 to 16:00 New York time. A large order filled over the day pushes the morning and then the afternoon the same way. That is the continuation that the family measured before costs.
- **Why it lasts.** Lou, Polk and Skouras (2019) find that a stock's intraday return in one month predicts its intraday return in the next. They read it as groups of investors who keep trading at the same time of day. This thesis takes that idea to crypto, which the paper doesn't test.
- **Why a band.** Gârleanu and Pedersen (2013) show that a trader who pays costs must trade more slowly than the signal moves.
- **Who loses.** Holders who sell to that demand early in a long buying program, and traders who pay fees on each day's signal.

## The sources

- **Shen, D., Urquhart, A. and Wang, P. (2022).** Bitcoin intraday time series momentum. *The Financial Review* 57(2), 319–344 (#1210). The main source, as for the family. The family's write-ups found no sample end and no day of publication, so the spec gives the year only.
- **Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018).** Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414 (`docs/literature/market-intraday-momentum.md`).
- **Lou, D., Polk, C. and Skouras, S. (2019).** A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (`docs/literature/overnight-intraday-tug-of-war.md`). It gives the one-month window.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs. *The Journal of Finance* 68(6), 2309–2340 (`docs/literature/dynamic-trading-transaction-costs.md`).
- **The family's own write-ups.** They measured the numbers above on the same bars that this test reads. So the idea carries hindsight, and it counts as a trial in the family.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD. The graph is built on daily closes, so it has no edge between hours of one day. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, Coinbase Exchange's hourly bars. Horizon: hourly. `family: crypto-intraday-momentum`.
- **Votes:** at 16:00 New York time each day, the return of the last `session: 7` hours is a vote. It is +1 when that 09:00 to 16:00 return is above 0, and −1 when it is below 0. Weekends count too, as in the family.
- **Lean:** the sum of the votes over the last `month: 720` hourly bars, about 30 votes.
- **Band:** a coin opens long when its lean is above `open: 5`, and closes when its lean is at or below `close: 0`. It also closes when no bar of the last `hold: 720` was above the opening line.
- **Sizing:** each coin has its own half of the book, long only. The rest earns three-month bills.
- **Benchmark:** the default, the two coins held long.
- None of the values is tuned. The month, the lines and the sizing are those of `crypto-new-york-open-votes-hourly`, unchanged. Only the hours that vote are different.

## The result expected, and what refutes it

**Expected:** fewer than 15 round trips a year for each coin, costs under one third of the Sharpe ratio before costs, and a net Sharpe ratio above the benchmark's.

**Refuted if any of these is true:**

- The mean excess over the benchmark after costs is at or below zero.
- The deflated Sharpe ratio over the family's trials is below the harness's level.

**A check on the mechanism, fixed now.** Votes on any seven hours of the day could follow the trend. So the write-up runs the same votes and band on each of the 24 seven-hour windows of the New York day, before costs, on the same bars. If the window that ends at 16:00 isn't among the best 6 of the 24, the session isn't special. Then the mechanism fails even if the rule earns money. No other window becomes a unit from this check.

## The result

The test: `scripts/backtest.py crypto-new-york-session-votes-hourly`, on Coinbase Exchange's hourly bars from 2015-01-31 to 2026-12-24 (104,277 periods; ETH-USD from 2016-05-23). Fills pay Coinbase Advanced's Intro tier and a spread estimated from each bar's range (#1175). Idle cash earns three-month bills, and the returns are before UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 8 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark is −0.000048 a period. The drawdown of 58.3% is over the cap of 50%.

| Metric | Strategy, net | Buy and hold | 1/N, reset hourly |
| --- | --- | --- | --- |
| Total | +2,961.4% | +17,435.5% | |
| A year | +33.3% | +54.4% | +36.9% |
| Volatility | 36.9% | 77.5% | |
| Sharpe ratio | +0.92 | +0.95 | +0.79 |
| Max drawdown | −58.3% | −90.5% | −90.4% |

The book held a coin in 44.1% of the hours, with a mean gross exposure of 30.0%. Costs took 28% of the Sharpe ratio before costs, within Carver's limit of a third.

**After the source.** The split is at the end of 2022. Before it, the Sharpe ratio was +1.13 against buy and hold's +1.15. After it, the Sharpe ratio was +0.59 against +0.53. The mean excess over the benchmark was below zero in both spans.

**In the market.** Over its 45,996 hours in the market, the rule earned +0.009% an hour against buy and hold's +0.015%. A random exposure of the same size does as well 11% of the time (p 0.107), so the unit is not a candidate for the shared pool.

### The trades, before costs

This reads the same cached bars outside the harness. It is a check on the same rule, not a new trial.

| Coin | Trades | Median hold | Mean gain | Mean gain to 2022 | Mean gain from 2023 |
| --- | --- | --- | --- | --- | --- |
| BTC-USD | 40 | 31 days | +15.0% | +18.0% (27) | +8.7% (13) |
| ETH-USD | 33 | 30 days | +36.1% | +66.4% (17) | +3.8% (16) |

That is about three round trips a year for each coin. A round trip costs about 1.8% in fees, so the mean trade paid for itself in both spans. A few large gains lift the means: 60% of the bitcoin trades and 58% of the ether trades gained.

### The 24 windows

The thesis fixed this check before the test: the same votes and band on each seven-hour window of the New York day, before costs. The table gives the best six of the 24 and the worst.

| Window voted | Sharpe | To 2022 | From 2023 |
| --- | --- | --- | --- |
| **09:00 to 16:00 (the rule)** | 1.30 | 1.46 | 0.93 |
| 08:00 to 15:00 | 1.17 | 1.29 | 0.94 |
| 16:00 to 23:00 | 1.13 | 1.26 | 0.82 |
| 07:00 to 14:00 | 1.11 | 1.28 | 0.67 |
| 12:00 to 19:00 | 1.03 | 1.14 | 0.78 |
| 10:00 to 17:00 | 1.03 | 1.10 | 0.90 |
| 01:00 to 08:00, the worst | 0.33 | 0.31 | 0.47 |
| Both coins held | 1.01 | 1.17 | 0.60 |

The New York session ranks first of 24, inside the best 6 that the thesis asked for. A window chosen by chance ranks first one time in 24, so this supports the mechanism, but it isn't proof. Windows that share hours have similar votes, and the window from 16:00 to 23:00, which shares none, ranks third.

## Did the thesis hold?

**No, on the claim. Yes, on the check of the mechanism.** Both refutations apply: the mean excess after costs is below zero, and the deflated Sharpe ratio is under the level.

Two of the three expectations held. The rule made far fewer than 15 round trips a year for each coin, and its costs stayed under a third of the Sharpe ratio before costs. The third failed: the net Sharpe ratio is 0.03 below the benchmark's.

So the revision repaired what failed in `crypto-intraday-momentum-ny-afternoon`, whose daily round trip took almost all of its capital. The full session also gave a higher Sharpe ratio than the opening hour did in `crypto-new-york-open-votes-hourly` (+0.92 against +0.74). The gap comes from two trials on the same bars, so it may be chance. What is left is a slow, long-only rule with less than half of buy and hold's volatility and about the same Sharpe ratio. Its return over a random exposure of the same size isn't clear of chance (p 0.107).

The family's other seven members were run again to count 8 trials each. Their verdicts are the same as before.

## What it did without

- **Quoted spreads (#1175).** The spread is estimated from each bar's range. `crypto-quoted-spreads` is under `wanted` in the YAML.
- **The size of each session's move.** A vote counts only the sign, as the family's signal does.
- **Volume by type of investor.** The mechanism is about large buyers who spread orders over the session, and the bars don't show who trades.

## Literature issues opened

None. Shen, Urquhart and Wang (2022) is #1210. The other three sources are reviewed in `docs/literature/`.

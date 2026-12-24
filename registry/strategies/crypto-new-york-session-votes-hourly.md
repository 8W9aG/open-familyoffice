# A month of New York sessions in bitcoin and ether, held through a band

Draw `draw-1224051618`: a revise draw for `crypto-intraday-momentum-ny-afternoon` (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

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

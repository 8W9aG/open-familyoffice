# A month of New York opening hours in bitcoin and ether, held through a band

Draw `draw-1223100243`: a revise draw for `crypto-intraday-momentum-timed` (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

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

Draw `draw-1219074830`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any code or any test. It is a new unit, not a revision. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The second, `POLYMARKET-BTC-DAILY-WALLETS`, holds markets that last a day, which don't fit a monthly horizon. So this unit trades the third, `POLYMARKET-BTC-MONTHLY`, with Coinbase's daily closes of Bitcoin (`coinbase-exchange`, `BTC-USD`) as the signal.

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

## In brief

- **Claim:** Polymarket's monthly Bitcoin hit-price markets ignore Bitcoin's four-week trend, so the side that gains when the trend goes on is too cheap.
- **Rule:** After Bitcoin moves 5% in 28 days, buy the side of each strike that gains if the move goes on, at 15c to 85c, with 2% of the bankroll, and hold it.
- **Result:** Sharpe -0.07 and -2.2% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 52.2%; rejected.

## The claim

Polymarket's monthly Bitcoin hit-price markets price Bitcoin's next weeks as if it had no trend. After Bitcoin has moved 5% or more in four weeks, the side of each strike that gains when the move goes on is too cheap. Buying that side as a taker earns more than the bill rate after Polymarket's fee.

## The mechanism

Each market is a one-touch barrier: it pays yes if Bitcoin touches one strike before the month ends. A fair price for a Bitcoin with no drift depends on its volatility, the distance to the strike and the time left. Moskowitz, Ooi and Pedersen (2012) find that the past 1 to 12 months' return of a futures contract predicts its next month's return with the same sign. If Bitcoin's monthly returns persist in that way, a strike in the trend's direction is touched more often than such a price says, and a strike against it less often.

The losers are traders who price a strike from its distance alone, and traders who buy the strike on the other side because they expect a reversal.

The contrary evidence, known before this test:

- `polymarket-btc-weekly-momentum` bought the side of each strike that gained 15c in a week. It made +2.4% a year, below bills. That signal is the contract's own price, over one week, and this one is Bitcoin's return, over four.
- The open PR #2380 bets on Bitcoin's 7-day move in the daily markets, and it was rejected.
- A trend signal is public and cheap to read, and Bitcoin's deepest markets could already hold it.

**Hindsight.** The report `docs/tickers/POLYMARKET-BTC-MONTHLY.md` (`data_through` 2026-12-15) was read first. It says that Bitcoin rose to October 2025, fell to June 2026, rose to October 2026 and then fell. Long moves like those favour a trend rule. The idea doesn't come from the report, but a good result needs that caution.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), "Time series momentum", *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). Its sample ends in 2009, and it was published in 2012. So the whole backtest is after the source. It covers 58 futures, and not Bitcoin or prediction markets.
- The four-week lookback, the 5% move and the way to find a strike's direction are this unit's own.

## What the dependency graph says

The graph has no edge to or from `POLYMARKET-BTC-MONTHLY`, because the series has no price. So the thesis uses no graph edge.

## The exact rule

- **Markets:** each market of `POLYMARKET-BTC-MONTHLY` that closes within 31 days (`days_to_close: 31`), each day at 00:00 UTC.
- **Trend:** the log change of Bitcoin's close over the last 28 days (`lookback: 28`). The rule trades only after a rise or a fall of 5% or more (`move: 0.05`).
- **Direction of a strike:** the stored data doesn't say if a market is a "reach" or a "dip to" strike. So the rule takes the correlation between the daily changes in the market's last traded yes price and Bitcoin's daily log returns, over the market's last 28 days at most. It needs at least 5 changes (`min_changes: 5`). At a correlation of 0.5 or more (`link: 0.5`) yes gains when Bitcoin rises. At −0.5 or less yes gains when Bitcoin falls. Between them, the rule doesn't trade.
- **Side:** after a rise, buy yes on the first kind and no on the second. After a fall, buy no on the first kind and yes on the second.
- **Price:** only when that side's last traded price is from 15c to 85c (`low: 0.15`, `high: 0.85`).
- **Size:** 2% of the bankroll for each market (`stake: 0.02`). The replay fills the order as a taker at later taker trades on the same side, charges Polymarket's fee, buys a market at most once, and holds it to its resolution.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked after fees, and a return a year above bills', in both rising and falling trends.

Refuted: a return a year at or below bills', or a return on each dollar staked at or below zero after fees. A gain from only one direction of trend would point to Bitcoin's path in this short sample, and not to the claim.

## The test

`scripts/backtest.py polymarket-btc-monthly-bitcoin-trend` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`), with the parameters in the thesis, from 3 October 2024 to 19 December 2026. It ran again after one sentence of the module's docstring changed, because that changes the record's fingerprint. No parameter was tried twice. The breakdown below comes from the same replay in a scratch script that records each position. Its orders and fills are the same, so it isn't a second trial.

## The result

**Rejected.** The bankroll lost 4.1% a year, against bills' +4.1% a year. Its Sharpe ratio was -0.17, and its drawdown of 52.2% is over the harness's cap of 50% (`backtests/polymarket-btc-monthly-bitcoin-trend.json`). The deflated Sharpe ratio is 0.403 against the level of 0.95, over 1 trial, and StepM doesn't reject a zero alpha. The trend was 5% or more on 513 of 809 days. Of 956 orders, 167 filled at later taker trades, and fees were 0.48% of the starting capital. The mean gross exposure was 4.7%.

The thesis did not hold. Of the 167 positions, 164 had settled. Their side won 48.8% of the time, at a mean cost of 49.8c a contract with the fee. That is a loss of 6.4% on each dollar staked, and of 1.0% for the average position.

| Trend and side | Positions | Mean cost with fee | Won | Return on each dollar |
| --- | --- | --- | --- | --- |
| Rising, all | 84 | 52.3c | 47.6% | -6.4% |
| Rising, yes | 52 | 43.1c | 42.3% | +2.1% |
| Rising, no | 32 | 67.2c | 56.2% | -21.4% |
| Falling, all | 80 | 47.3c | 50.0% | -6.4% |
| Falling, yes | 48 | 33.9c | 31.2% | -19.6% |
| Falling, no | 32 | 67.3c | 78.1% | +15.0% |

- **Both directions lost the same.** The thesis expected a gain after rises and after falls. Each lost 6.4% on each dollar. The four parts under them have 32 to 52 positions each and no common sign, so none of them is evidence of an edge.
- **The prices already held the trend.** The side that the rule bought won about as often as it cost. This agrees with the calibration table in the ticker's report.
- **The months decide it.** The strikes of one month settle on one path of Bitcoin, so 164 positions are closer to 26 bets, one for each month in which they close. All 8 positions in markets that closed in November 2025 lost. The 17 that close in December 2026 and have settled won 82.4% of the time.
- **After the source.** The whole sample is after the source's sample ended in 2009. The `after the source` check warns that the mean excess is -0.013% a period, so the source's trend effect doesn't show here.

## What the unit did without

- **Each market's strike and direction.** The rule infers the direction from at least 5 daily price changes. So it can't trade a strike in its first days, when the trend has the most time to act.
- **An order book.** The replay fills an order only at later taker trades on the same side. The replay recorded 167 fills from 956 requests. The other 789 requests could include skipped repeats. Those that fill are on the side that other takers were buying.
- **A long sample.** It has 27 months, and Bitcoin had only a few long trends in them.

## Datasets that would help

Recorded under `wanted` in the spec: each market's strike and direction from Polymarket's Gamma API, and a historical order book.

## Literature

No new source. Moskowitz, Ooi and Pedersen (2012) is already reviewed in `docs/literature/time-series-momentum.md`. So no literature issue was opened.

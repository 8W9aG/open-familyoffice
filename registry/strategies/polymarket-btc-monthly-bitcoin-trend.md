Draw `draw-1219074830`: an explore draw for a monthly strategy in the prediction markets market. This thesis was written before any code or any test. It is a new unit, not a revision. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The second, `POLYMARKET-BTC-DAILY-WALLETS`, holds markets that last a day, which don't fit a monthly horizon. So this unit trades the third, `POLYMARKET-BTC-MONTHLY`, with Coinbase's daily closes of Bitcoin (`coinbase-exchange`, `BTC-USD`) as the signal.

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

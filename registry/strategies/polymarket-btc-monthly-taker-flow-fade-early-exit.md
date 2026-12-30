# Fade a week of one-sided taker buying in Polymarket's monthly Bitcoin markets, and sell a week later

Draw `draw-1230081350`: a revise draw for a monthly strategy in the prediction markets market, on `polymarket-btc-monthly-taker-flow-fade`. This thesis was written before any code and before any test of it. It is a new trial in the family `kalshi-taker-flow-fade`, the eighth.

What was known when it was written: the earlier unit's write-up, record and paper, and the write-ups of the family's other units. The paper lists each position's cost and payout. No price path after a purchase was read, and no holding period was tried.

## The claim

In Polymarket's monthly Bitcoin hit-price markets, the side that takers crowd into over a week is too dear, and most of that error is gone a week later. So the other side, bought as a taker and sold seven days after its last fill, earns more than bills after the fee on both trades, with a higher Sharpe ratio than the same purchase held to its payout.

## What failed in the earlier unit, and what changes

The earlier unit bought the same side on the same days, and held each contract to its payout. It earned +16.7% a year with a Sharpe ratio of +1.40, and it was rejected: its deflated Sharpe ratio was 0.755 over the family's seven trials, against the level of 0.95. Its result was also fragile. It had 29 settled positions, and its four best, bought at 23c to 28c, carried all of the gain.

Its mechanism is that a week of one-sided buying pushes a price too far. But its position was a bet on whether Bitcoin touches a strike before the month ends. After the price comes back, the rest of the hold is a fair bet on Bitcoin, with a payout of 0 or 1. That bet adds no expected return and most of the variance, so a few long shots can decide the result.

This unit changes one thing: it sells each position seven days after its last fill. Seven days is the span over which the rule measures the flow, so the pressure gets as long to fade as it had to build. The entry rule and every other parameter stay as they were.

## The mechanism

- **Why it should earn money.** Bürgi, Deng and Whelan (2025) find that takers on Kalshi lose much more than makers. When 85% or more of a week's taker contracts buy one side, makers must hold the other side, and they ask a price for it. When the crowd stops, makers reduce what they hold and the price comes back.
- **Who loses.** The takers who crowd into one side of a strike and pay for the liquidity.

It may fail for these reasons, known before this test:

- **Two crossings in place of one.** A payout costs no fee and no spread. A sale before it pays the taker's fee again and gets a bid. The round trip may cost more than what comes back in a week.
- **The gain may have come from the payouts.** The four best positions were long shots that paid $1. If the market corrects only when Bitcoin touches a strike, or fails to, a sale after a week gives up the gain.
- **The crowd may keep buying.** One-sided flow can last for more than a week, so the price may move further against the position before it comes back.
- **The same revision failed on another series.** `polymarket-btc-daily-quiet-jump-fade-early-exit` sold after three hours in the daily markets. Its Sharpe ratio stayed at +0.55, equal to its parent's.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19 (`docs/literature/kalshi-makers-takers.md`). Its data end in April 2025, and it gives no single day of publication, so the spec has no `source`, as for the earlier unit.
- Dujava (2026), Quantpedia, "Exploiting mean-reversion in decentralized prediction markets" (`docs/literature/polymarket-mean-reversion.md`). It sells after a fixed number of days, not at the payout. Its slow variants, with a hold of 5 days, are the ones that keep a gain after costs. This unit takes only the idea of a fixed-time exit from it.
- Bixhili (2026), `docs/literature/kalshi-contract-efficiency.md`: naive contrarian rules on Kalshi lose. It tests no order-flow rule.

This unattended run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph has no edge to or from `POLYMARKET-BTC-MONTHLY` (section 4 of `docs/tickers/POLYMARKET-BTC-MONTHLY.md`), because the series has no single price. The rule uses no edge.

## The exact rule

- **Series:** Polymarket's `bitcoin-hit-price-monthly`.
- **Decision:** once a day at 00:00 UTC, for each open market that closes within `days_to_close` = 30 days. Each market is bought at most once.
- **Signal:** add the contracts that takers bought on yes (Y) and on no (N) over the last `lookback` = 7 days. With Y + N of at least `min_volume` = 500 and (Y − N) / (Y + N) of `imbalance` = 0.7 or more, buy no. At −0.7 or less, buy yes.
- **Band:** only when the last yes price is from `low` = 15c to `high` = 85c.
- **Stake:** `stake` = 2% of the bankroll a market.
- **Fill:** as a taker, at later trades in which a taker bought the same side, within one day, with Polymarket's fee.
- **New, the exit:** `exit_days` = 7 days after the order's last fill, sell the position as a taker. The replay sells at later trades in which a taker sold the same side, and tries again each day. What isn't sold by the market's close is held to its payout. A market that settles first pays its payout.
- **Benchmark:** cash. Idle cash earns the bill rate.

No other holding period is tried.

## The result expected, and what refutes it

Expected: a positive return on each dollar staked, smaller than the earlier unit's, with a lower volatility and a higher Sharpe ratio. The family's trial count makes the harness's verdict likely to stay "rejected" even then.

The claim is refuted by any one of these:

- a return on each dollar staked, after both fees, at or below 0
- a return a year at or below bills'
- a Sharpe ratio at or below that of `polymarket-btc-monthly-taker-flow-fade` on the same days.

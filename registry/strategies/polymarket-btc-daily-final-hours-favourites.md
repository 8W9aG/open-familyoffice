# Buy the favourite of Polymarket's daily Bitcoin market in its last three hours

Draw `draw-1210125548`: an explore draw for an hourly strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset. That dataset has prices but no trades, so the contract replay can't fill an order on it. So this unit takes `POLYMARKET-BTC-DAILY`, whose markets have trades and last a day, which fits an hourly decision. This thesis was written before any test. I read no prices or outcomes of the markets in the last three hours before I wrote it.

The rule is the rule of `polymarket-btc-daily-favourites` at another time of the market's life: in its last three hours, not 12 to 17 hours before its close. So it is a new trial in that unit's family, and its spec sets `family: polymarket-btc-daily-favourites`.

## The claim

In the last three hours before a Polymarket daily Bitcoin up-or-down market resolves, the side that costs 70c to 95c wins more often than its price says, by more than Polymarket's taker fee. So buy that side as a taker, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the day before. With three hours left, Bitcoin's move since the first noon decides most markets. The favourite is the side that the move favours.

- **Who loses.** The buyer of the cheap side pays 5c to 30c for $1 if Bitcoin turns in the last hours. Bettors overpay for long shots (Snowberg and Wolfers, 2010), and on Kalshi the cheapest contracts lose most (Bürgi, Deng and Whelan, 2025). A contract that resolves in hours is the most lottery-like of all.
- **Why it might fail.** Page and Clemen (2013) explain the favourite–longshot bias on Intrade by the cost of locking up money until resolution, and find that it shrinks near expiry, where prices are close to calibrated. With three hours left, the cost of capital is near zero, so their model predicts no bias here. This test separates the two explanations: a bias that is still there in the last hours is not a cost of capital. Also, `polymarket-btc-daily-fair-value` found that the market's last price scored better than a model's chance, so the price may already be fair. And takers lose to makers, and this rule takes.

## The sources

- Bürgi, Deng and Whelan (2025), `docs/literature/kalshi-makers-takers.md`: on Kalshi, the return falls with the price. The source gives its sample end as April 2025 and its text as September 2025, with no day for either. So the spec gives no `source` dates.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias comes from misjudged chances, not from love of risk.
- Page and Clemen (2013), `docs/literature/prediction-market-calibration.md`: the bias grows with the time to expiry, and is small near it. This is the explanation that the test can refute.
- `polymarket-btc-daily-favourites`, the family's first member: at 00:00 UTC, the favourites won 2.9 points more often than their price, with +4.4% a dollar staked after fees, at a t-statistic of 1.21. Rejected on a DSR of 0.877.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge to or from `POLYMARKET-BTC-DAILY`, and there is no ticker report for it in `docs/tickers/`. The thesis uses no edge.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily`. The first outcome is Up.
- Decision: each hour, from `hours` = 3 hours before the market's noon in New York to 1 hour before it. That is three decisions a market. The replay buys a market at most once, so the rule buys at the first of these hours at which a side is in the band.
- Price: the last traded Up price, which must be at most `fresh` = 1 hour old. An older price is not read as the price now.
- Favourite: from `low` = 0.70 to `high` = 0.95, buy Up. If the Down price, rounded to the cent, is from 0.70 to 0.95, buy Down. Else buy nothing. The band is the family's, and is not tuned.
- Stake: `stake` = 5% of the bankroll per market, as in the family's first member.
- Fill: as a taker, within the hour, only at later trades in which a taker bought the same side, with Polymarket's taker fee for crypto markets from the date it began.
- Exit: none. Each contract is held to its resolution.
- Benchmark: cash. Idle cash earns the bill rate.

## The result expected, and what refutes it

- **Expected:** the favourites win more often than their mean fill price, by at least the fee, so the return on the money staked is above 0, and the Sharpe is above bills'.
- **Refuted:** the favourites win no more often than their fill price says, or the return a dollar staked is 0 or less after fees. Then the bias is gone near expiry, as Page and Clemen predict. A verdict that is not `candidate` doesn't by itself refute the claim, as in the family's first member, but it means the claim is not shown.

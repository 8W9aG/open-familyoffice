# Fade a week of one-sided taker buying in Polymarket's monthly Bitcoin hit-price markets

Draw `draw-1204122459`: an explore draw for a monthly strategy in the prediction markets market. Its suggestions put `POLYMARKET-US-ELECTIONS` first, because no strategy trades it yet. That ticker comes from the `polymarket-prices` dataset, a price history with no size and no side. The contract replay can't fill an order on it (`open_familyoffice/polymarket_prices.py`), and a fill at a price with no size would be a guess. So this unit takes the next suggestion with trades: `POLYMARKET-BTC-MONTHLY`, Polymarket's monthly Bitcoin hit-price markets. Its trades give each taker's side. No strategy has read that side on Polymarket yet. This thesis was written before any test.

## The claim

In Polymarket's monthly Bitcoin hit-price markets, the side that takers crowd into over a week is too dear. So when 85% or more of a week's taker contracts bought one side of a strike, buy the other side, as a taker who pays Polymarket's fee, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market is one strike of a ladder, such as "Will Bitcoin reach $150,000 in March?". It resolves yes when Binance's BTC/USDT one-minute candle touches the strike in the month. So each one is a one-touch barrier option on Bitcoin, sold as a binary contract.

- **Who loses.** Bürgi, Deng and Whelan (2025) find that on Kalshi, takers lose much more than makers. A taker pays the spread and the fee to get a position now. When most takers buy one side for a week, they push its price above what its chance is worth, and the makers who sell it to them earn the premium. Crypto traders chase Bitcoin's moves, so after a rally they buy yes on upside strikes, and after a fall they buy yes on the "dip to" strikes. This rule buys the side that they sell into, at the price that they moved.
- **Why it might fail.** Bitcoin trades all day, every day, on venues much deeper than Polymarket. So a taker who buys a strike after Bitcoin moves may be informed: the quotes on Polymarket are stale, and the taker takes them. Then the side that takers bought is the cheap side, not the dear one, and fading it loses. The repo's Kalshi rule found the same on payrolls, where the side the takers bought won. A barrier contract also moves sharply as Bitcoin nears its strike, so a week of one-sided flow may be the market's correct move toward 0 or 1.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates. Most of the Polymarket series' months are after April 2025, and the write-up reports that span by hand.
- The repo's `kalshi-taker-flow-fade` ran this rule, with these parameters, on Kalshi's Fed, CPI and payrolls markets. It was rejected: Sharpe +0.40 and +5.4% a year against bills' +3.7%, from 2021 to 2026. Those markets settle on a macro release that most traders read the same forecast of. This market settles on a crypto price that moves all day. So this is a test of the rule on another venue and another crowd, not a revision of that unit.
- `polymarket-btc-monthly-favourites` traded this series and was rejected. Its favourites lost on the downside strikes, where Bitcoin fell further than the market priced. That unit read the price only. This one reads the takers' side.

## The exact rule

- Series: Polymarket's `bitcoin-hit-price-monthly`, each market one strike of one month's "What price will Bitcoin hit" event.
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 30 days. Each market is bought at most once.
- Flow: over the market's trades in the last `lookback` = 7 days, add the contracts that takers bought on each side: Y on yes and N on no. A taker who sold the second outcome bought the first.
- Signal: with Y + N of at least `min_volume` = 500 contracts, the imbalance is (Y − N) / (Y + N). At `imbalance` = 0.7 or more (85% on yes), buy no. At −0.7 or less (85% on no), buy yes.
- Band: trade only when the last traded yes price is from `low` = 15c to `high` = 85c.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's crypto taker fee, 0.01 × C × p × (1 − p), is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

These are the parameters of `kalshi-taker-flow-fade`, fixed in advance and not tuned here.

## The result expected, and what refutes it

Expected: the faded side wins more often than its mean cost, so the return on each dollar staked is above 0 after fees, and the bankroll beats bills. I expect a weak result: Bitcoin's moves make much of the flow informed.

The claim is refuted if the return on the money staked is at or below 0, if the mean excess return over bills is at or below 0, or if the harness rejects it.

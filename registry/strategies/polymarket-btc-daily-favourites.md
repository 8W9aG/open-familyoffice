# Buy the favourite side of Polymarket's daily Bitcoin up-or-down markets

Draw `draw-1209052249`: an explore draw for a daily strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset. That dataset has prices but no trades, so the contract replay can't fill an order on it (`event_contracts.DATASETS` holds only `kalshi` and `polymarket`). So this unit takes the next suggestion, `POLYMARKET-BTC-DAILY`, whose markets last a day and fit the daily horizon. This thesis was written before any test. Before it, I read only how far the favourite's price was from 50c at 00:00 UTC in each market, to choose a band that trades. I didn't read the outcomes.

## The claim

At 00:00 UTC, the side of the day's Polymarket Bitcoin up-or-down market that costs 70c to 95c wins more often than its price says: the favourite–longshot bias. So buy that side as a taker who pays Polymarket's fee, and hold it to resolution. The return on the money staked, after fees, is above 0, and the bankroll earns more than bills.

## The mechanism

Each market asks whether Bitcoin's price at noon New York time is above its price at noon the day before. At 00:00 UTC, about 7 of its 24 hours are gone, so Bitcoin's move since the first noon already tilts the chance. The favourite is the side that the move favours.

- **Who loses.** The buyer of the cheap side pays 5c to 30c for a payout of $1 if Bitcoin turns. Bettors overpay for long shots (Snowberg and Wolfers, 2010), and crypto traders like lottery-like payoffs. So the cheap side's price is too high, and the favourite's price too low.
- **Why the price isn't arbitraged away.** The seller of the long shot ties up 70c to 95c to earn 5c to 30c in a day, on a venue with no historical order book and a thin market overnight.
- **Why it might fail.** Bitcoin's hourly moves have no strong drift, so a 7-hour move may not continue. The market may price the move fairly, or overreact to it. `polymarket-btc-daily-fair-value` found that the last price scored better than a model's chance. Takers also lose to makers (Bürgi, Deng and Whelan, 2025), and this rule takes. The replay fills only at later trades in which a taker bought the same side, so a fill comes at a worse price on the days that the side gains.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts, the return falls with the price: contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees. The source gives its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates. The Polymarket series starts in March 2025, so almost all of its markets are after the source's sample end.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, from misjudged chances, and the warning that it isn't an edge once the take is paid.
- `polymarket-btc-monthly-favourites` tested the same bias on Polymarket's monthly Bitcoin hit-price markets, and was rejected. Those markets are one-touch barriers over a month. These are one-day up-or-down markets with a different crowd and a different payoff. So this is a test of the bias on another series, not a revision of that unit.

## The exact rule

- Series: Polymarket's `btc-up-or-down-daily`, each market "Bitcoin up or down on <day>?", resolved from Binance's BTC/USDT at noon New York time. The first outcome is Up.
- Decision: once a day at 00:00 UTC, for each open market that closes within `days_to_close` = 1 day. That is the market that closes on the same day, about 17 hours later. Each market is bought at most once.
- Favourite: the last traded Up price before the decision. From `low` = 0.70 to `high` = 0.95, buy Up. If the Down price, rounded to the cent, is from 0.70 to 0.95, buy Down. Else buy nothing. The band is fixed here and not tuned. 0.95 keeps out the prices whose payout can't pay the fee and the spread. 0.70 is where a side is clearly the favourite.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision. There is one market a day, so at most 5% is at risk at one time.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's taker fee for crypto markets, 0.01 × C × p × (1 − p), is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.
- Code: `open_familyoffice/strategies/polymarket_btc_daily_favourites.py` uses the `step` of `kalshi_macro_favourites`, with this spec's parameters.

## The result expected, and what refutes it

- **Expected:** the favourites win more often than their mean fill price, by at least the fee and a cent. Then the return on the money staked is above 0, and the Sharpe is above bills'.
- **Refuted:** the favourites win no more often than their fill price says, or the return on the money staked is 0 or less after fees. The verdict label is not `candidate`.

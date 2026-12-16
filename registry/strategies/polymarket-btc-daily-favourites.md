# Buy the favourite side of Polymarket's daily Bitcoin up-or-down markets

Draw `draw-1209052249`: an explore draw for a daily strategy in the prediction markets market. Its first suggestion, `POLYMARKET-US-ELECTIONS`, comes from the `polymarket-prices` dataset. That dataset has prices but no trades, so the contract replay can't fill an order on it (`event_contracts.DATASETS` holds only `kalshi` and `polymarket`). So this unit takes the next suggestion, `POLYMARKET-BTC-DAILY`, whose markets last a day and fit the daily horizon. This thesis was written before any test. Before it, I read only how far the favourite's price was from 50c at 00:00 UTC in each market, to choose a band that trades. I didn't read the outcomes.

## In brief

- **Claim:** At 00:00 UTC, the favourite side of the day's Polymarket Bitcoin up-or-down market wins more often than its price says.
- **Rule:** Each day at 00:00 UTC, buy the side of the market that closes that day when it costs 70c to 95c, with 5% of the bankroll, as a taker, and hold it.
- **Result:** Sharpe +0.93 and +31.2% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 30.8%; rejected.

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

- Series: Polymarket's `btc-up-or-down-daily`, each market "Bitcoin up or down on December 1?", resolved from Binance's BTC/USDT at noon New York time. The first outcome is Up.
- Decision: once a day at 00:00 UTC, for each open market that closes within `days_to_close` = 1 day. That is the market that closes on the same day, about 17 hours later. Each market is bought at most once.
- Favourite: the last traded Up price before the decision. From `low` = 0.70 to `high` = 0.95, buy Up. If the Down price, rounded to the cent, is from 0.70 to 0.95, buy Down. Else buy nothing. The band is fixed here and not tuned. 0.95 keeps out the prices whose payout can't pay the fee and the spread. 0.70 is where a side is clearly the favourite.
- Stake: `stake` = 5% of the bankroll per market, at the time of the decision. There is one market a day, so at most 5% is at risk at one time.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size less the on-chain revert haircut, within one day. Polymarket's taker fee for crypto markets, 0.01 × C × p × (1 − p), is paid on each fill (`polymarket-economics` in `costs.py`).
- Exit: none. Each contract is held to its resolution.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.
- Code: `open_familyoffice/strategies/polymarket/polymarket_btc_daily_favourites.py` uses the `step` of `kalshi_macro_favourites`, with this spec's parameters.

## The result expected, and what refutes it

- **Expected:** the favourites win more often than their mean fill price, by at least the fee and a cent. Then the return on the money staked is above 0, and the Sharpe is above bills'.
- **Refuted:** the favourites win no more often than their fill price says, or the return on the money staked is 0 or less after fees. The verdict label is not `candidate`.

## The test

`uv run python scripts/backtest.py polymarket-btc-daily-favourites` replayed the rule on the 631 days from 2025-03-16 to 2026-12-06, with one trial. It placed 213 orders, and each one filled at later trades. The fees were 2.72% of the starting capital.

## The result

The verdict is **rejected**. The bankroll made 30.3% a year, against bills' 4.0% a year, with a Sharpe of +0.91, a Sortino of +1.15 and a drawdown of 31.3%. Three checks failed:

- **Deflated Sharpe ratio:** 0.877, under the level of 0.95, over 1 trial.
- **StepM:** at a family-wise error of 10%, it doesn't reject a zero alpha.
- **Position:** the mean gross exposure is 0.07%, under the least of 1%. This check reads the marks at 00:00 UTC. Each position opens after 00:00 and settles at noon New York time on the same day, so almost no mark sees it. Each stake is 5% of the bankroll. The check is wrong about how much the rule held, but the other two checks still reject it.

The bias was there, but it is too small for 213 bets to show it. From the replay's own positions and the markets' last prices before each decision:

| | Bets | Mean price | Won |
|---|---|---|---|
| All, at the last price before 00:00 UTC | 214 | 78.9c | 81.8% |
| 70c to 80c | 127 | 74.0c | 75.6% |
| 80c to 90c | 64 | 83.6c | 93.8% |
| 90c to 95c | 23 | 92.6c | 82.6% |
| Up | 114 | 78.8c | 79.8% |
| Down | 100 | 79.0c | 84.0% |

The favourites won 2.9 points more often than their price. At the fills, after the fee, the 213 positions made 4.4% a dollar staked on the mean, and 175 of them won. The standard deviation was 53% a dollar, so the t-statistic is 1.21. A bootstrap's 95% interval of the mean is −2.8% to +11.5%. The band from 80c to 90c gave most of the edge, and the band from 90c to 95c lost. That pattern isn't monotonic, so I don't read it as a finding, and I don't narrow the band to it. A narrower band is a new trial.

**The thesis is not refuted, and not shown.** The favourites won more often than their price, and the return a dollar was above 0 after the fee. But the edge isn't distinct from chance in this sample, and the verdict is not `candidate`.

**After the source.** Bürgi, Deng and Whelan's sample ends in April 2025. From May 2025, 197 of the 214 bets were at a mean price of 79.0c and won 81.7% of the time, the same as the whole sample. The series starts in March 2025, so nearly all of it is after the source.

## What it did without

- **No order book.** The rule reads the last trade before 00:00 UTC, which can be some hours old in a thin market overnight. It fills at later trades in which a taker bought the same side, not at the ask at the decision.
- **A short sample.** The series has 21 months of markets, so 213 bets. At this edge and this spread of returns, a t-statistic of 2 needs about 600 bets, or almost five years of days.
- **A position check that can't see intraday positions** (see the result).

## Wanted

The spec's `wanted` names a historical order book, for fills at the quote at 00:00 UTC.

## Literature issues

None. The sources are reviewed in `docs/literature/kalshi-makers-takers.md` and `docs/literature/favourite-longshot-bias.md`.

## Note, 2026-12-11

`polymarket-btc-daily-final-hours-favourites` (draw-1210125548) is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.598 against the level 0.95, over 3 trial(s). The verdict stays rejected. The summary above gives the rerun's numbers, which differ a little from the first run's in the sections below.

## Note, 2026-12-11 (draw-1211034751)

`polymarket-btc-weekend-fresh-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.594 against the level 0.95, over 4 trial(s). The verdict stays rejected.

## Note, 2026-12-17 (draw-1216210735)

`polymarket-btc-weekend-settled-favourites` is a new trial in this family, so this unit was rerun to count it. The record now reads: DSR 0.328 against the level 0.95, over 7 trial(s). The verdict stays rejected.

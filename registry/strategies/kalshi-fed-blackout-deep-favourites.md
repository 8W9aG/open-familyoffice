# Buy the favourite side of Kalshi's Fed decision markets in the blackout, up to 99c

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

## In brief

- **Claim:** In the FOMC blackout, Kalshi's Fed favourites win more often than their price says, most of all from 97c to 99c.
- **Rule:** In each Fed market's last 11 days, buy yes at 80c to 99c or no at 1c to 20c with 10% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe −0.26 and +2.8% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 10.0%; rejected.

## The claim

From the start of the FOMC's blackout to the decision, the favourite side of Kalshi's Fed markets wins more often than its price says, and most of all at the deepest favourites, from 97c to 99c. A taker who also buys those favourites fills on more days, and earns more than bills after Kalshi's taker fee.

## What failed in the family

- **`kalshi-fed-final-week-favourites`** bought favourites from 80c to 97c as a taker in each market's last 7 days, with 2% of the bankroll. Its favourites won 40 of 42 times, but only 43 of 420 orders filled, and the mean gross exposure was 0.17%, under the harness's least of 1%.
- **`kalshi-fed-final-week-maker`** bid as a maker with 10%. Its bids filled less often (34 of 420), and its two losses made the excess over bills negative.
- **`kalshi-fed-blackout-favourites`** started at the blackout, 11 days before the close, with 10%. It filled 48 of 706 orders, and its favourites won 44 of 46 times, at +1.5% on each position's cost. But the mean exposure was 0.40%, and its two losses made the excess negative. The longer window did not cost win rate, but it added only 5 fills.

So in each trial the window and the stake changed, and the fills stayed few. Each trial kept the band from 80c to 97c. In the blackout, most of a Fed market's thresholds are far from the rate that the committee signalled, so their favourites are priced above 97c. The band left out all of them.

This revision changes one thing: **`high` goes from 0.97 to 0.99.** It buys yes from 80c to 99c, and no from 1c to 20c. The window (11 days), the stake (10%), the taker fill, the series and the exit stay as in `kalshi-fed-blackout-favourites`. So the change in the result comes from the deeper favourites only.

## The mechanism

The FOMC leads traders to its decision before its blackout, and in the blackout its members say nothing in public about policy. A threshold one or two steps from the signalled rate then needs a surprise that the committee has said it will not give.

Bürgi, Deng and Whelan find that on Kalshi, contracts priced at 10c or less lost over 60% of their cost, and dear contracts won slightly more often than their price said. The bias is largest at the cheapest contracts. The buyers of a 1c to 3c long shot on a surprise move of 50 bp lose to the seller of it, and a taker who buys the favourite side at 97c to 99c takes the same side as that seller.

The risk is twofold:

- A win at 99c pays 1c on each contract, and a loss loses all of it. One loss in 100 takes the whole edge at 99c.
- Kalshi's taker fee, 0.07 × C × P × (1 − P), is rounded up to a cent on each fill. At 99c a fill of a few contracts pays a cent of fee, which can be as much as its gain. So small partial fills at the deepest prices may lose money even when they win.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other trials did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 11 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.99, buy yes. From 0.01 to 0.20, buy no. Else nothing.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, rounded up to the cent, is paid on each fill. An unfilled order is placed again the next day.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, as in the family, with this spec's parameters. So the unit has no rule code of its own.

## The result expected, and what refutes it

Expected: many more fills than the parent's 48, a mean gross exposure of at least 1%, a win rate above 97% on the new fills from 97c to 99c, and a mean excess return over bills above 0.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the deep favourites fill but lose money after the fee, the rounding of the fee on small fills takes the edge, or the deep favourites are priced fairly.

## The test

`scripts/backtest.py kalshi-fed-blackout-deep-favourites --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 4 December 2026, 1,980 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/macro/kalshi_fed_blackout_deep_favourites.py`, which is the `step` of `kalshi-macro-favourites`, with this spec's parameters. The run was the unit's only run. The family's three other trials ran again with it, so that each record counts the family's 4 trials.

## The result

**Rejected.** The bankroll earned +2.8% a year against bills' +3.7% a year, with a Sharpe ratio of −0.20, a volatility of 4.2% a year and a largest drawdown of 10.0% (`backtests/kalshi-fed-blackout-deep-favourites.json`). The mean excess over bills was below 0, so the excess check failed. The deflated Sharpe ratio was 0.12 over the family's 4 trials, and StepM does not reject. The mean gross exposure was 0.71%, still under the harness's least of 1%, and the rule held a position on 21.6% of days. Kalshi's taker fees came to 0.55% of the starting capital.

The wider band gave many more orders and some more fills. Of 4,572 daily orders, 100 filled, against `kalshi-fed-blackout-favourites`'s 48 of 707 in the same run. By 4 December 2026, 97 positions had settled. Their favourites won 95 times, and the mean of the positions' returns on their cost was +1.0% after the fee, against the parent's +1.5% on 46 positions. So the wider band added 51 settled positions, 51 wins and no loss. If the parent's 46 positions are among them, the 51 others earned a mean of about +0.6% on their cost.

**The thesis was refuted.**

- **The deep favourites won, as the mechanism said.** The band added 51 wins and no loss. So in the blackout, the thresholds far from the signalled rate paid as the committee had led traders to expect.
- **They paid too little to change the result.** A win at 97c to 99c pays 1c to 3c a contract before the fee, and the fee rounds up to a cent on each fill. Their mean of about +0.6% on cost, on positions that were often partial fills, could not pay for the two losses of up to 10% of the bankroll each. So the excess stayed negative, and a little lower than the parent's.
- **The fills stayed few.** The band added 3,865 orders but only 52 fills. Most deep favourites in the blackout found no later taker who bought their side within a day. So the exposure rose from 0.40% to 0.71%, and stayed under 1%.

Across the family's four trials, the mean return on each position stayed from +1.0% to +1.5%, and each trial's excess turned on the same few losses. A taker who trades only at later trades, at about 18 fills a year, can't hold enough of this edge for a bankroll.

**After the source.** The main source's sample ends in April 2025. The bankroll's excess over bills was −1.66% a year before May 2025 and +1.12% a year after it, with a Sharpe ratio of the excess of −0.33 before and +1.26 after. Both losses were before May 2025. The span after April 2025 has about 19 months and few FOMC meetings, so the gain after it is not evidence by itself. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

The family's other trials keep their verdicts, rejected. With 4 trials, the deflated Sharpe ratios of `kalshi-fed-final-week-favourites`, `kalshi-fed-final-week-maker` and `kalshi-fed-blackout-favourites` are 0.53, 0.14 and 0.15.

## What it had to do without

- **No order book.** A taker order fills only at later trades in which another taker bought the same side. The replay recorded 100 fills from 4,572 requests. The other 4,472 requests could include skipped repeats. A quoted ask would probably fill most of them, at a price that may be worse than the last trade.
- **No independent view of the decision.** The rule reads the favourite from Kalshi's own price.
- **No calendar of the blackout.** The window is 11 days before each market's close, which is the blackout's start for a meeting on a Tuesday and a Wednesday.
- **A short sample.** About five years of FOMC meetings, eight a year, with two losses in all, so the edge's size rests on few events.

## Datasets wanted

The family's two wanted datasets apply here too, and are in the spec: Kalshi's historical order book, for fills at the quoted ask in the blackout, and CME's 30-day Fed funds futures, for a probability of each decision from a deeper market.

## Literature

`docs/literature/kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. The FOMC's blackout rule is a policy, not a study. No new source was read, so no new literature issue was opened.

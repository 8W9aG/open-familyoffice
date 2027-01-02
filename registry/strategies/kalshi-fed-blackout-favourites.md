# Buy the favourite side of Kalshi's Fed decision markets from the start of the FOMC blackout

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203223214`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-fed-final-week-favourites`. This thesis was written before any test. This unit is the third trial of the family `kalshi-fed-final-week-favourites`, after the parent and `kalshi-fed-final-week-maker`.

## In brief

- **Claim:** From the start of the FOMC blackout, the outcome that Kalshi's Fed markets favour wins more often than its price says.
- **Rule:** In each Fed market's last 11 days, buy yes at 80c to 97c or no at 3c to 20c with 10% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe −0.21 and +2.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 10.0%; rejected.

## The claim

From the start of the FOMC's blackout to the decision, the outcome that Kalshi's Fed markets favour wins more often than its price says. A taker who buys the favourite side in that whole span, and who stakes enough to hold a real position, earns more than bills after Kalshi's taker fee.

## What failed in the family

- **`kalshi-fed-final-week-favourites`** bought the favourites as a taker in each market's last 7 days, with 2% of the bankroll. Its favourites won 40 of 42 times and earned +1.1% on each dollar staked after the fee. But only 43 of 420 orders filled, and the mean gross exposure was 0.17%, under the harness's least of 1%. So the harness rejected it.
- **`kalshi-fed-final-week-maker`** bid as a maker with 10% of the bankroll. Its bids filled less often (34 of 420), its favourites did no better (32 of 34), and the mean exposure was still 0.27%. Its excess over bills was negative, because each of the two losses took 10% of the bankroll.

So the maker fill was not the fix: a taker finds more counterparties in the last week. What stays unfixed is that the rule has too few days on which it can find a fill, and too small a stake when it does.

This revision changes two things:

1. **The window starts at the blackout, not 7 days before the close.** The blackout starts on the second Saturday before the meeting's first day. For a meeting on a Tuesday and a Wednesday, with the decision on the Wednesday afternoon, that is 11 days before the decision. The first decision at 00:00 UTC after the blackout starts is on the Sunday, about 10.8 days before the close. So `days_to_close` = 11. This is the span in which the mechanism says the committee has already spoken. The parent's 7 days were a round number, not the blackout. A longer window gives each market about four more days of trades in which a taker can fill.
2. **It stakes 10% of the bankroll on each market,** as `kalshi-fed-final-week-maker` did, not 2%. The parent's fills mostly bought their whole stake: it held a position on 8.6% of days, at a mean of about 2% of the bankroll on those days. At 10%, the same fills hold about 0.9% on average, and the longer window adds more. The value is the family's earlier one, so that no new stake is fitted. At a favourite's win rate near 95% and a price from 80c to 97c, 10% is under the Kelly fraction for an edge of 1c a contract.

The bands (80c to 97c), the taker fill, the series and the exit stay as in the parent.

## The mechanism

The FOMC avoids surprising markets. Its members speak in public until the blackout, and in that time they lead traders to the decision that the committee will take. During the blackout, members say nothing in public about policy, so the news about the decision mostly stops. The data released in the blackout, such as CPI, can still move the decision, but rarely by a full step of 25 bp once the committee has signalled. So from the start of the blackout, the favourite outcome is usually the one that the committee has signalled.

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win much less often than their price says, and dear ones slightly more often. The rule buys the dear side from the buyers of the long shot: the traders who pay a few cents for a surprise cut or hike in a span where the committee has no more to say.

The risk is the data released in the blackout's first days. If a CPI release in that span moves the decision, the extra days add losses, not only fills.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees, where takers lost. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the family's other trials did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout from the second Saturday before a meeting to midnight after it. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 11 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.97, buy yes. From 0.03 to 0.20, buy no. Else nothing.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill. An unfilled order is placed again the next day.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the `step` of `kalshi-macro-favourites`, as in the parent, with this spec's parameters. So the unit has no rule code of its own.

## The result expected, and what refutes it

Expected: more fills than the parent's 43, a mean gross exposure of at least 1%, a win rate of the favourites near the parent's 95%, and a mean excess return over bills above 0.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the rule fills more often but its favourites win less often than the parent's, the blackout's first days carry news that the last week doesn't, and the window is too long.

## The test

`scripts/backtest.py kalshi-fed-blackout-favourites --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 3 December 2026, 1,979 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/macro/kalshi_fed_blackout_favourites.py`, which is the `step` of `kalshi-macro-favourites`, with this spec's parameters. The run was the unit's only run. The family's two other trials ran again with it, so that each record counts the family's 3 trials.

## The result

**Rejected.** The bankroll earned +2.9% a year against bills' +3.7% a year, with a Sharpe ratio of −0.16, a volatility of 4.3% a year and a largest drawdown of 10.0% (`backtests/kalshi-fed-blackout-favourites.json`). The mean excess over bills was below 0, so the excess check failed. The deflated Sharpe ratio was 0.16 over the family's 3 trials, and StepM does not reject. The mean gross exposure was 0.40%, still under the harness's least of 1%, and the rule held a position on 14.7% of days. Kalshi's taker fees came to 0.59% of the starting capital.

Of 706 daily orders, 48 filled, against the parent's 43 of 420. By 3 December 2026, 46 positions had settled. Their favourites won 44 times, and the mean of the positions' returns on their cost was +1.5% after the fee, against the parent's +1.1%. That mean gives each position the same weight. The two losses each lost the whole position. The bankroll still earned less than bills, so the two losing positions were larger than the typical winning one: a fill takes at most each trade's size, and many winning fills bought less than the stake of 10%. So, as in `kalshi-fed-final-week-maker`, the two losses made the excess negative.

**The thesis was refuted.** The two changes did part of what they were for, but not enough:

- **The longer window added few fills.** It gave 286 more orders, but only 5 more fills. A taker who buys a Fed favourite at 80c to 97c rarely trades in the blackout's first days, as in its last week. So the rule still had about 9 fills a year.
- **The extra days did not cost win rate.** The favourites won 96% of the time, against the parent's 95%, and earned more on each position. So the blackout's first days did not carry news that turned the favourite. This part of the mechanism held.
- **The larger stake raised the risk more than the exposure.** With 48 fills over five years, a stake of 10% gave a mean exposure of 0.40%. The two losses took up to 10% of the bankroll each, and the drawdown went from 1.9% to 10.0%. The 44 wins, many of them partial fills, did not pay for them.

Across the family's three trials, the mean return on each position stayed from +1.0% to +1.5%, near the cost of one loss in 50. The fills are too few for a bankroll to hold the edge, whatever the stake or the fill.

**After the source.** The main source's sample ends in April 2025. The bankroll's excess over bills was −1.35% a year before May 2025 and +0.89% a year after it, with a Sharpe ratio of the excess of −0.27 before and +1.71 after. Both losses were before May 2025. The span after April 2025 has about 19 months and few FOMC meetings, so the gain after it is not evidence by itself. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

The parent and `kalshi-fed-final-week-maker` keep their verdicts, rejected. With 3 trials, their deflated Sharpe ratios are 0.55 and 0.16.

## What it had to do without

- **No order book.** A taker order fills only at later trades in which another taker bought the same side. The replay recorded 48 fills from 706 requests. The other 658 requests could include skipped repeats. A quoted ask in the blackout would probably fill most of them, at a price that may be worse than the last trade.
- **No independent view of the decision.** The rule reads the favourite from Kalshi's own price.
- **No calendar of the blackout.** The window is 11 days before each market's close, which is the blackout's start for a meeting on a Tuesday and a Wednesday. A one-day meeting or an unscheduled one starts its blackout on another day.
- **A short sample.** About five years of FOMC meetings, eight a year, with a few thresholds each.

## Datasets wanted

The parent's two wanted datasets apply here too, and are in the spec: Kalshi's historical order book, for fills at the quoted ask in the blackout, and CME's 30-day Fed funds futures, for a probability of each decision from a deeper market.

## Literature

`docs/literature/kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. The FOMC's blackout rule is a policy, not a study. No new source was read, so no new literature issue was opened.

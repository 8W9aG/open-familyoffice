# Bid for the favourite side of Kalshi's Fed decision markets in the week before the decision, as a maker

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203211932`: a revise draw of `kalshi-fed-final-week-favourites`, for a weekly strategy in the prediction markets market. This thesis was written before any test. The unit is a new trial in the family of `kalshi-fed-final-week-favourites`, which has no `family` of its own, so the spec names `family: kalshi-fed-final-week-favourites`.

## In brief

- **Claim:** A week before an FOMC decision, a maker who bids for the favourite of Kalshi's Fed markets at its last price earns more than bills.
- **Rule:** In each Fed market's last week, bid at the last price for yes at 80c to 97c or no at 3c to 20c with 10% of the bankroll, as a maker, held to payout.
- **Result:** Sharpe −0.21 and +3.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 9.9%; rejected.

## The claim

In the week before an FOMC decision, the outcome that Kalshi's Fed markets favour wins more often than its price says. A maker who bids for the favourite side at its last traded price, and who stakes enough to hold a real position, earns more than bills after Kalshi's maker fee.

## What failed in the parent

`kalshi-fed-final-week-favourites` bought the same favourites as a taker. Its favourites won 40 of 42 times, and earned +1.1% on each dollar staked after the fee. But the harness rejected it, for two reasons:

- **Too few fills.** A taker order fills only at later trades in which another taker bought the same side. The replay recorded 43 fills from 420 requests. The other 377 requests could include skipped repeats.
- **Too little exposure.** With 2% of the bankroll for each market and few fills, the mean gross exposure was 0.17%, under the harness's least of 1%. So the bankroll earned mostly the bill rate.

This revision changes the two things that failed, and nothing else:

1. **It bids as a maker.** Each order has a limit at the chosen side's last traded price. The replay fills it only at later trades in which a taker bought the other side, at a price for this side strictly below the limit. In the last week, the taker of the other side is mostly the buyer of the long shot, who is the loser in the thesis. So the maker fills on the flow that the mechanism says is wrong, and not on the flow of other buyers of the favourite. Kalshi's maker fee, 0.0175 × C × P × (1 − P), is a quarter of the taker fee.
2. **It stakes 10% of the bankroll on each market,** not 2%. At a favourite's win rate near 95% and a price from 80c to 97c, 10% is far under the Kelly fraction. A single loss costs 10% of the bankroll.

The bands (80c to 97c), the window (the last 7 days) and the series stay as in the parent.

## The mechanism

The FOMC avoids surprising markets. Its members speak in public until the blackout, which starts on the second Saturday before a meeting, and in that time they lead traders to the decision that the committee will take. A week before the decision, the favourite outcome is usually the one the committee has signalled. Bürgi, Deng and Whelan find that on Kalshi, cheap contracts win much less often than their price says, and that makers earn more than takers. The losers are the buyers of the long shot, who pay a few cents for a surprise cut or hike.

The risk is adverse selection. `kalshi-fed-favourites-maker` bid as a maker 30 to 120 days out and lost: the sellers who traded through its bid knew, or saw, that the favourite had become less likely. In the last week the committee has already spoken, so there is less news left for a seller to know. That is the test: whether the trades through the bid in the last week are long-shot buyers or informed sellers.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. Contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees, where takers lost. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand, as the parent did.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`.

## The exact rule

- Series: Kalshi's `KXFED` and its earlier `FED-` markets (`KALSHI-FED`).
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 0 to `days_to_close` = 7 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. From `low` = 0.80 to `high` = 0.97, bid for yes. From 0.03 to 0.20, bid for no. Else nothing.
- Limit: the chosen side's price at the market's last trade.
- Stake: `stake` = 10% of the bankroll per market, at the time of the decision, and never more than the cash.
- Fill: as a maker, at the limit, only at trades within one day of the decision in which a taker bought the other side at a price for this side strictly below the limit, up to each trade's size. Kalshi's maker fee is paid on each fill. An unfilled order is placed again the next day.
- Exit: none. Each contract is held to its settlement.
- Idle cash earns the bill rate. Benchmark: cash.

The step is the maker step of `kalshi-fed-favourites-maker` with this spec's parameters, so the unit has no rule code of its own.

## The result expected, and what refutes it

Expected: more fills than the parent's 43, a mean gross exposure of at least 1%, and a mean excess return over bills above 0, with a win rate of the favourites near the parent's 95%.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it. If the rule fills more often but its favourites win less often than the parent's, the trades through the bid are adversely selected, as in `kalshi-fed-favourites-maker`.

## The test

`scripts/backtest.py kalshi-fed-final-week-maker --family` replayed the rule on every `KXFED` and `FED-` market from 4 July 2021 to 3 December 2026, 1,979 daily periods, with `open_familyoffice/betting/event_replay.py`. The step is `open_familyoffice/strategies/kalshi/macro/kalshi_fed_final_week_maker.py`, which is the maker step of `kalshi-fed-favourites-maker`, with this spec's parameters. The run was the unit's only run. The parent ran again with it, so that each record counts the family's 2 trials.

## The result

**Rejected.** The bankroll earned +2.9% a year against bills' +3.7% a year, with a Sharpe ratio of −0.17, a volatility of 4.0% a year and a largest drawdown of 9.9% (`backtests/kalshi-fed-final-week-maker.json`). The mean excess over bills was below 0, so the excess check failed. The deflated Sharpe ratio was 0.19 over the family's 2 trials. The mean gross exposure was 0.27%, still under the harness's least of 1%, and the rule held a position on 6.9% of days. Kalshi's maker fees came to 0.13% of the starting capital, against the parent's 0.27%.

Of 420 daily orders, 34 filled, fewer than the parent's 42 taker fills. All 34 positions settled. Their favourites won 32 times, and the mean return on each dollar staked was +1.0% after the fee, against the parent's +1.1%. The two losses each lost the whole stake, which was now 10% of the bankroll. So the two losses, not the fees, made the excess negative.

**The thesis was refuted.** The two changes did not fix what failed in the parent:

- **The maker bid filled less often, not more.** In a Fed market's last week, a taker of the long shot rarely trades through the last price of the favourite. The trades that went through the bid did no better than the taker's fills: the favourites won 94% of the time, against the parent's 95%. This is the same result as `kalshi-fed-favourites-maker` far from the close: the maker version gives fewer fills, and no better ones.
- **The larger stake raised the risk more than the exposure.** With 34 fills over five years, a stake of 10% gave a mean exposure of only 0.27%. But each of the two losses took 10% of the bankroll, so the drawdown went from 1.9% to 9.9%.

The edge on each dollar staked stayed near +1% in both trials, which is near the fee and near the cost of one loss in 50. So this family does not show an edge that a bankroll can hold.

**After the source.** The main source's sample ends in April 2025. The bankroll's excess over bills was −1.46% a year before May 2025 and +1.20% a year after it, with a Sharpe ratio of the excess of −0.31 before and +1.96 after. Both losses were before May 2025. The span after April 2025 has about 19 months and few FOMC meetings, so the gain after it is not evidence by itself. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run.

The parent keeps its verdict, rejected. With 2 trials, its deflated Sharpe ratio is now 0.59.

## What it had to do without

- **No order book.** A maker bid fills only when a trade goes strictly through its limit, because the queue at the limit is unknown. So the replay misses the fills at the bid itself, which are probably most of a real maker's fills.
- **No independent view of the decision.** The rule still reads the favourite from Kalshi's own price.
- **A short sample.** About five years of FOMC meetings, eight a year, with a few thresholds each.

## Datasets wanted

The parent's two wanted datasets apply here too, and are in the spec: Kalshi's historical order book, for the maker fills at the bid and their place in the queue, and CME's 30-day Fed funds futures, for a probability of each decision from a deeper market.

## Literature

`docs/literature/kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. No new source was read, so no new literature issue was opened.

# Buy the favourite side of Kalshi's Fed decision markets in the week before the decision

**Correction (#5007).** The old count includes all buy requests. The replay skips repeats while a bid rests or after it buys a market. Disregard any estimate of missing trades below based on the gap between requests and fills. Exposure depends on purchase size, time held and how many markets the rule bought.

Draw `draw-1203181404`: an explore draw for a weekly strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first. The contract replay doesn't read Polymarket yet (#1752), so this draw uses Kalshi's Fed series, which the replay reads. The strategy decides once a day, but it buys each market at most once, in the market's last week, and holds it for at most that week.

## In brief

- **Claim:** A week before an FOMC decision, the outcome that Kalshi's Fed markets favour wins more often than its price says, because the committee has signalled it.
- **Rule:** In each Fed market's last week, buy yes at 80c to 97c or no at 3c to 20c with 2% of the bankroll, as a taker, and hold it to its payout.
- **Result:** Sharpe +0.36 and +4.0% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.9%; rejected.

## The claim

In the week before an FOMC decision, the outcome that Kalshi's Fed markets favour wins more often than its price says. So buy the favourite side of each Kalshi Fed decision market in its last 7 days, as a taker who pays the fee, and hold it to settlement. The return on the money staked, after Kalshi's fees, is above the bill rate.

## The mechanism

The FOMC avoids surprising markets. Its members speak in public until the blackout, which starts on the second Saturday before a meeting, and in that time they lead traders to the decision that the committee will take. During the blackout, members say nothing in public about policy, so the news about the decision mostly stops. A week before the decision, the favourite outcome is usually the one the committee has signalled.

Bürgi, Deng and Whelan find a favourite–longshot bias on Kalshi: cheap contracts win much less often than their price says, and dear contracts slightly more often. A Fed market in its last week sets the two forces together. The buyers of the cheap side bet on a surprise that the committee works to avoid, and the rule sells to them by buying the dear side. The losers are the buyers of the long shot: the traders who pay a few cents for a surprise cut or hike.

The rule is in the same family of ideas as two rejected units, and it differs from each in one way:

- `kalshi-macro-favourites` bought the favourite in the last week of the CPI and payrolls markets, and lost after fees (Sharpe −0.63). A CPI or payrolls number comes from a survey that nobody controls, and its consensus forecast is often wrong by more than one threshold step. A Fed decision is chosen by a committee that tells the market first.
- `kalshi-fed-far-favourites` and its revisions bought Fed favourites 30 to 120 days out, on a different mechanism (Page and Clemen: money tied up for months), and earned about bills. This rule buys only in the last week, where Page and Clemen expect no such bias, so it tests the guidance mechanism alone.

So this unit is a new trial, not a revision of either, and its spec names no `family`.

## The sources

- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. On Kalshi's contracts from 2021 to April 2025, the return falls with the price: contracts at 10c or less lost over 60%, and makers who bought at 50c and over earned 1.9% after fees. Takers lost much more than makers. The source states its sample end as April 2025 and its text as dated September 2025, with no day for either. So the spec gives no `source` dates, and the write-up reports the span after April 2025 by hand.
- The Federal Reserve's "FOMC Policy on External Communications of Committee Participants", which sets the blackout from the second Saturday before a meeting to midnight after it. It is a rule, not evidence of an edge.
- Snowberg and Wolfers (2010), `docs/literature/favourite-longshot-bias.md`: the bias in betting markets, and the warning that it isn't an edge by itself once the take is paid.

The main source finds that takers lose on average, so the source alone predicts that the fee cancels a small edge. The claim is that Fed guidance makes the favourite surer than the price, by more than the fee.

## The exact rule

- Series: Kalshi's `KXFED` (the Fed funds target's upper bound after each FOMC meeting, with its earlier `FED-` markets). Each market is one threshold for one meeting, such as "the upper bound is above 4.25%".
- Decision: once a day at 00:00 UTC, for each market that is open and closes within `days_to_close` = 7 days. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.80 to `high` = 0.97, buy yes. If it is from 1 − `high` = 0.03 to 1 − `low` = 0.20, buy no. Else buy nothing. Above 97c the gain is under 3c, and the fee and one loss take years of gains. The band starts at 80c, not 85c as in `kalshi-macro-favourites`, because the claim is that the guided outcome is underpriced also when the market still doubts it.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 (or the fraction that Kalshi pays) at the time of its settlement.
- Idle cash earns the bill rate. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: a return on the money staked of a few percent after fees, which gives the bankroll a small excess over bills, with rare losses of the full stake when the committee surprises.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.

## The test

`scripts/backtest.py kalshi-fed-final-week-favourites` ran the rule through the contract replay (`open_familyoffice/betting/event_replay.py`) on 660 Kalshi Fed markets, from July 2021 to 3 December 2026. The data are the pull of #1495. The step is the `step` of `kalshi-macro-favourites`, with this spec's parameters. It ran once.

## The result

**Rejected.** The bankroll earned +4.0% a year, against bills' +3.7% a year, with a Sharpe ratio of +0.28 and a drawdown of 1.9% (`backtests/kalshi-fed-final-week-favourites.json`). The deflated Sharpe ratio is 0.71, against the level of 0.95, over one trial, and StepM doesn't reject. The mean excess over bills is above 0, but the mean gross exposure was 0.17%, under the harness's least of 1%. So the rule held almost nothing, and most of its return is the bill rate on idle cash. Fees were 0.27% of the starting capital.

The rule gave 420 orders, and 43 of them filled at later taker trades. A market that got no fill on one day was ordered again the next, so the orders count each market's days, not its markets. 42 positions settled. Their favourites won 40 times. The mean return on each dollar staked was +1.1% after the fee, in about a week. The two losses each lost the whole stake.

**The thesis held, but too weakly to count.** The guided outcome won 95% of the time, and the rule earned more than the fee, where `kalshi-macro-favourites` lost 4.6% on each dollar staked in CPI and payrolls markets. This fits the mechanism: a Fed decision surprises less than a data release. But 42 positions and two losses can't separate an edge of a cent a contract from luck. Also, a taker could find a counterparty in only 1 order of 10.

**After the source.** The main source's sample ends in April 2025. Without the bills, the bankroll's excess was −0.01% a year before May 2025 and +0.81% a year after it, with a Sharpe ratio of the excess of +2.35 after it. So all of the gain is out of the source's sample. The spec gives no `source` dates, because the paper states months only, so the harness's split doesn't run. The span after April 2025 has about 19 months and few FOMC meetings, so this is not evidence by itself.

## What it had to do without

- **No order book.** An order fills only at later trades in which a taker bought the same side. The replay recorded 43 fills from 420 requests. The other 377 requests could include skipped repeats. A quoted ask would fill more often, at a price that may be worse.
- **Taker fills only.** The paper's makers earned more than its takers. `kalshi-fed-favourites-maker` bid as a maker further from the decision and lost. A maker version in the last week needs the order book to know when its limit would fill.
- **No independent view of the decision.** The rule reads the favourite from Kalshi's own price. Fed funds futures give the market's view from a far deeper market. With them, the rule could buy only where Kalshi's price is below the futures' probability.
- **A short sample.** About five years of FOMC meetings, eight a year, with a few thresholds each.

## Datasets wanted

Kalshi's historical order book, for fills at the quote and a maker version. CME's 30-day Fed funds futures, for a probability of each decision from a deeper market. Both are under `wanted` in the spec.

## Literature

`docs/literature/kalshi-makers-takers.md` and `favourite-longshot-bias.md` cover the sources. The FOMC's blackout rule is a policy, not a study. Open issues already cover the Kalshi calibration studies (#943), so no new literature issue was opened.

## Note, 3 December 2026

`kalshi-fed-final-week-maker` (draw `draw-1203211932`) revised this unit as a maker with a stake of 10%, and was rejected. With the family's 2 trials, this unit's deflated Sharpe ratio is 0.59, and its verdict stays rejected.

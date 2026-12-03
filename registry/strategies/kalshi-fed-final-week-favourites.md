# Buy the favourite side of Kalshi's Fed decision markets in the week before the decision

Draw `draw-1203181404`: an explore draw for a weekly strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first. The contract replay doesn't read Polymarket yet (#1752), so this draw uses Kalshi's Fed series, which the replay reads. The strategy decides once a day, but it buys each market at most once, in the market's last week, and holds it for at most that week.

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

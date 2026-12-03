# Buy the favourite side of Kalshi's Fed decision markets one to three months out

Draw `draw-1203114317`: an explore draw for a quarterly strategy in the prediction markets market. The draw suggested `KALSHI-FED`, which no strategy used. This thesis was written before any test. The strategy decides once a day, but it buys each contract one to three months before its FOMC meeting and holds it to the decision, so each position lasts about a quarter.

## The claim

In Kalshi's Fed decision markets, a contract priced as a favourite one to three months before the meeting wins more often than its price says, by more than the bill rate over the wait and Kalshi's taker fee. So buy the favourite side of each Fed market from 100 to 30 days before it closes, and hold it to the decision. The bankroll's mean excess return over bills is above 0.

## The mechanism

A contract bought now pays only at settlement, so a buyer gives up the interest on the price until then. Page and Clemen (2013) model traders who discount the future. Such traders don't pay the full probability for a favourite far from expiry, because the favourite ties up nearly a dollar for each contract. They also sell a long shot for less than they would near expiry. So far from expiry, favourites are underpriced and long shots overpriced, and the bias falls as expiry nears. On Intrade they found this pattern, and a coefficient on the time left that was significant at 5%.

The Fed decision markets suit the test. The meetings are scheduled, the Fed signals its path well ahead, and fed funds futures price the same event. So a contract that is a favourite a month or more out is usually right. If the discount on it is larger than the bill rate over the wait, the buyer of the favourite earns it. The losers are the buyers of the long-shot side, who pay for a rate surprise that the Fed seldom delivers, and the holders of favourites who sell early because they want the money now.

The previous unit, `kalshi-macro-favourites`, bought favourites in the last week of the CPI and payrolls markets, and lost. This unit tests a different part of the bias: the part that grows with the time to expiry, in a market that no strategy has used.

## The sources

- Page and Clemen (2013), "Do Prediction Markets Produce Well-Calibrated Probability Forecasts?", *The Economic Journal* 123(568), reviewed in `docs/literature/prediction-market-calibration.md`. On 1,787 Intrade contracts that started from August 2002 to February 2007, prices were biased toward 0.5, more so far from expiry. A rule that bought favourites, trained on markets that started before January 2005, earned 5.25% on average in the later markets with no discounting, and 2.47% at a 10% discount rate. The source gives its sample end as February 2007 and its publication as May 2013. So the spec gives `sample_end: 2007-02-28` and `published: 2013-05-01`, the last day and the first day of those months. Kalshi's Fed markets start in 2021, so the whole test is after the source.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", reviewed in `docs/literature/kalshi-makers-takers.md`: Kalshi's prices show a favourite–longshot bias, and takers lose much more than makers. Its sample looks at most 10 days before the close, so it doesn't test the horizon effect.
- Diercks, Katz and Wright (2026), "Kalshi and the Rise of Macro Markets", Federal Reserve Board FEDS 2026-010, open as #1321: the Kalshi median and mode of the Fed decision had a perfect record on the day before each meeting. That speaks for accuracy near the close, and so against an edge there, which is why this rule stops buying 30 days out.

## The exact rule

- Series: Kalshi's `KXFED`, with its earlier `FED-` markets (`KALSHI-FED`). Each market is one threshold of the fed funds target's upper bound after one FOMC meeting, such as "above 4.25% after the March meeting".
- Decision: once a day at 00:00 UTC, for each market that is open and closes from `min_days_to_close` = 30 to `days_to_close` = 100 days later. Each market is bought at most once.
- Favourite: the last traded yes price before the decision. If it is from `low` = 0.80 to `high` = 0.95, buy yes. If it is from 1 − `high` = 0.05 to 1 − `low` = 0.20, buy no. Else buy nothing. Page and Clemen's model puts no buyer above about 0.95 when the expiry is far, and above 95c the gain doesn't cover the wait.
- Stake: `stake` = 2% of the bankroll per market, at the time of the decision.
- Fill: as a taker, only at the prices of trades after the decision in which a taker bought the same side, up to each trade's size, within one day. Kalshi's taker fee, 0.07 × C × P × (1 − P) rounded up to the cent, is paid on each fill.
- Exit: none. Each contract is held to its settlement, and pays 1 or 0 at the time of its settlement.
- Idle cash earns the bill rate. Open positions earn nothing, so the rule pays the cost of the wait. Positions are marked at their last traded price each day.
- Benchmark: cash.

## The result expected, and what refutes it

Expected: favourites that win more often than their price, so a return on the money staked above the bill rate over the wait after fees, and a mean excess return over bills above 0. The return on the bankroll is small, because only a few percent of it is staked at a time, and a failed favourite costs a whole stake.

The claim is refuted if the mean excess return over bills is at or below 0, or if the harness rejects it.

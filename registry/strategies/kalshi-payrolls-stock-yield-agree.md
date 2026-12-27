# Bet on one Kalshi payrolls market a report when stocks and the 2-year yield agree

Draw `draw-1227170612`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-payrolls-stock-month`. That unit is the family's first member, so this spec names `family: kalshi-payrolls-stock-month`. This thesis was committed before any code was written or any test was run.

## In brief

- **Claim:** When stocks and the 2-year yield move the same way for a month, it is growth news that Kalshi's payrolls prices lag.
- **Rule:** When SPY moved 3% and the 2-year yield 0.10 points the same way over 28 days, buy the side that both favour in the report's market nearest 50c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -0.62 and -0.1% a year, against bills' +4.6% a year, from 2023 to 2026, with a drawdown of 22.1%; rejected.

## What failed before

`kalshi-payrolls-stock-month` bought the side that a 3% move of the S&P 500 over 28 days favoured, in every mid-priced market of a report. It was rejected, with a loss from 2023 to 2026. Its write-up gives two faults that a rule can address:

- **The signal mixes growth with interest rates.** Stocks also rise when weak jobs news raises the hope of a cut by the Fed. In those months the rule bought the wrong side.
- **It bought every threshold of a report.** Those markets lose together, so one report lost 17.8 points of the bankroll on a stake of 5% a market.

## The claim

When the S&P 500 and the 2-year Treasury yield have moved the same way over 28 days, the move is news about growth. In the last week before a payrolls report, one bet on the side that both favour earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **The pair of moves separates the two kinds of news.** Better growth lifts profits and the expected path of the Fed's rate, so stocks and the 2-year yield rise together. Worse growth lowers both. Hope of a cut lifts stocks and lowers the yield, and fear of a rise does the opposite. The rule skips those two cases.
- **Kalshi's payrolls markets are small and thin.** Wolfers and Zitzewitz (2004) list "some lag on thin markets" among a prediction market's known faults.
- **Who loses:** traders on Kalshi who keep a stale view of the economy when both deep markets have moved.
- **Why it may fail:**
  - The consensus forecast, which Kalshi's prices likely follow, uses the same news.
  - A month of growth news says little about one noisy report.
  - The same idea, two series that must agree, failed for jobless claims (`kalshi-payrolls-claims-agree`), with 6 bets.
  - Agreement leaves fewer reports, so the test has less power than the first member's.

  The expected result is therefore a rejection.

## Hindsight

This isn't an independent test. The write-ups of the first member and of `kalshi-payrolls-two-year-yield` were read first, with their results on the same markets and years. The yield's rule was above bills on that sample (Sharpe +0.36), and it was the best of the payrolls rules, so the choice of the yield as the second signal has hindsight in it. The two write-ups also show that the signals gave opposite results in 2026. The harness counts 2 trials for this family. It doesn't count the other payrolls rules, so its deflated Sharpe ratio understates the search. No price, payout or signal value was read for this thesis.

## The sources

- **Main source:** Justin Wolfers and Eric Zitzewitz, "Prediction Markets", NBER Working Paper 10504, May 2004, published in the *Journal of Economic Perspectives* 18(2), 2004 (`docs/literature/prediction-markets-survey.md`). It states no sample end. It gives no day of publication, so the spec gives `published: 2004`, which the harness reads as 31 December 2004. The whole Kalshi sample is after that date. The survey finds a payrolls market no better than the consensus, which argues against an edge from public news.

No source tests this rule. The reading of the two moves as growth news is this unit's own argument, and so are the thresholds.

## What the dependency graph says

The graph has no node for `KALSHI-PAYROLLS`. The thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market with a trade:

- **Window:** the market closes within `days_to_close: 7` days.
- **Stock signal:** the log change of `SPY`'s close (Yahoo Finance) over `lookback: 28` days, as known then. A rise of `stock_move: 0.03` or more favours yes, and a fall of 0.03 or more favours no.
- **Yield signal:** the change of the 2-year yield (FRED's `DGS2`) over the same 28 days, as known then. A rise of `yield_move: 0.10` points or more favours yes, and a fall of 0.10 or more favours no.
- **Side:** the side that both favour. Else nothing.
- **One market a report:** of the report's markets in the window whose chosen side last traded from `low: 0.15` to `high: 0.85`, buy the one whose side's last price is nearest 50c. The first in id order breaks a tie.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee. The part not filled stays in force at later trades until the market closes. The contract is held to its payout.
- **Once:** after it orders a report's market, the rule orders nothing more for that report.
- **Benchmark:** cash, as three-month Treasury bills.

Every number is an earlier unit's: the stock threshold is the first member's, the yield threshold is that of `kalshi-payrolls-two-year-yield`, and the choice of one market with an order that stays in force is that of `kalshi-payrolls-claims-agree`. None is searched.

## The result expected, and what refutes it

Expected, if the claim holds: a mean excess over bills above 0 after fees, with gains on both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The rule makes at most one bet a report, so it has far fewer than 46 bets. A rejection from too few bets doesn't show that the signal is useless.

## The test

`uv run python scripts/backtest.py kalshi-payrolls-stock-yield-agree --family`, one trial, from 2023-03-12 to 2026-12-27 (1,387 daily periods). The rule is `open_familyoffice/strategies/kalshi/payrolls/kalshi_payrolls_stock_yield_agree.py`, with its tests in `tests/test_kalshi_payrolls_stock_yield_agree.py`. It used the parameters above, with no other set tried. Kalshi's trades were copied from the Volume again before the run. The family now has 2 trials, so the first member ran again. Its verdict is still `rejected`.

## The result

**Rejected.** The figures are net of costs and before UK tax (`backtests/kalshi-payrolls-stock-yield-agree.json`).

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | -0.5% | +18.8% |
| Return a year | -0.1% | +4.6% |
| Volatility | 7.2% | 0.0% |
| Sharpe ratio | -0.62 | — |
| Max drawdown | -22.1% | 0.0% |

- **It failed the tests of skill.** The deflated Sharpe ratio is 0.108 against the level of 0.95, over 2 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%. The monthly test of the excess gives a one-sided p of 0.79 over 46 months.
- **After the source.** Every period is after Wolfers and Zitzewitz's publication, so there is no before side. The mean excess after it is -0.012% a day.

**The thesis did not hold.** The mean excess is below 0 and the verdict is `rejected`, and each of these refutes it. The two series agreed before 10 reports. The rule placed one bet on each, all 10 filled at least in part, and 3 won. The price is the side's last trade at the decision, and the excess is the sum of the daily excess over bills around the report, in points:

| Ordered | Report | SPY, 28 days (log) | 2-year yield, 28 days | Side | Price | Result | Excess |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2023-07-01 | June 2023 | +3.8% | +0.54 | yes | 69c | lost | -0.6 |
| 2024-03-02 | February 2024 | +3.8% | +0.44 | yes | 65c | won | +2.9 |
| 2025-03-01 | February 2025 | -3.4% | -0.11 | no | 48c | lost | -5.1 |
| 2025-03-29 | March 2025 | -4.7% | -0.10 | no | 65c | lost | -5.2 |
| 2025-04-26 | April 2025 | -3.7% | -0.20 | no | 51c | lost | -5.1 |
| 2025-05-31 | May 2025 | +5.5% | +0.22 | yes | 44c | lost | -5.2 |
| 2025-07-26 | July 2025 | +3.6% | +0.21 | yes | 53c | lost | -5.1 |
| 2026-05-06 | April 2026 | +8.6% | +0.11 | yes | 48c | won | +4.2 |
| 2026-05-30 | May 2026 | +4.9% | +0.11 | yes | 47c | won | +3.8 |
| 2026-11-05 | October 2026 | -3.2% | -0.18 | no | 48c | lost | -1.3 |

- **All four bets on no lost.** After stocks and yields both fell, payrolls beat the threshold each time. Three of these came in a row, from February to April 2025. The six bets on yes split evenly, three won and three lost.
- **The loss is one run of five.** Five bets in a row lost in 2025, for 25.7 points. The other years sum to +9.0 points.
- **Ten bets are too few to call the signal wrong.** At the prices above, about 5.4 wins of 10 were expected. If each price was the true chance and the reports were independent, 3 wins or fewer would come about 11% of the time. So the result doesn't show that the opposite side pays.
- **The two repairs did what they were for, and that was not enough.** With one market a report, no report cost much more than the 5% stake, against 17.8 points in the first member's worst day. The agreement of the yield removed the months of mixed news. The bets that were left still lost, so the mix of growth and rates news doesn't explain the first member's loss.
- **Fees don't explain the loss.** They came to 1.34% of the starting capital.

## What it had to do without

- **No consensus forecast.** Each side is a direction and not a level. The rule can't tell whether the price nearest 50c already holds the month's news.
- **A short sample.** The markets start in 2023, and the two series agreed before only 10 reports.
- **Trades only, no order book.** An order fills at later trades. The June 2023 and October 2026 bets lost much less than the stake, which points to partial fills.

The first and the last are under `wanted` in the spec.

## Literature

The thesis cites one source, Wolfers and Zitzewitz (2004), which `docs/literature/prediction-markets-survey.md` covers. No new issue was opened.

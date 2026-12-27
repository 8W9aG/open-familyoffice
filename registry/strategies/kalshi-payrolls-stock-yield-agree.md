# Bet on one Kalshi payrolls market a report when stocks and the 2-year yield agree

Draw `draw-1227170612`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-payrolls-stock-month`. That unit is the family's first member, so this spec names `family: kalshi-payrolls-stock-month`. This thesis was committed before any code was written or any test was run.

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

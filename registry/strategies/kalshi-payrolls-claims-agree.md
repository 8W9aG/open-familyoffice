# Bet on one Kalshi payrolls market a month when initial and continuing claims agree

Draw `draw-1210085944`: a revise draw for a weekly strategy in the prediction markets market, of `kalshi-payrolls-claims`. That unit is the family's first member, so this spec names `family: kalshi-payrolls-claims`. This thesis was committed before any code was written or any test was run.

## In brief

- **Claim:** A month in which initial and continuing claims both fell, or both rose, into the payroll survey week predicts Kalshi's payrolls markets better than their prices do.
- **Rule:** When both four-week means moved 2% the same way, buy the side they favour in the one market of the report nearest 50c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -0.61 and +2.5% a year, against bills' +4.6% a year, from 2023 to 2026, with a drawdown of 5.3%; rejected.

## What failed before

`kalshi-payrolls-claims` bought the side that a 2% move of initial claims (FRED's `ICSA`) favoured, in every mid-priced market of a report. It was rejected, with a Sharpe ratio of −0.47 from 2023 to 2026. Its write-up found three faults:

- **Both sides lost money.** So the signal was too weak, not of the wrong sign. The write-up's likely reason: initial claims count lay-offs, and the reports that lost may have turned on hiring.
- **It bought every threshold of a report.** Those markets win or lose together, so 172 markets were about 31 bets. Six reports lost $33,431, and five of them lost every market.
- **The money in one report ranged from $16 to $12,543.** An order filled only on the day after the decision, so the stake went where trades were heavy.

## The claim

When both initial claims and continuing claims for unemployment insurance fell into a month's payroll survey week, payrolls beat the threshold nearest the market's own median more often than its price says. When both rose, payrolls fall short more often. So one bet a report, on that side, earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **Continuing claims add hiring.** Continuing claims (FRED's `CCSA`) count the people who still draw benefits. They rise when the jobless find work more slowly, so they move with hiring as well as lay-offs. A fall in both series says that fewer people lose jobs and more find them. A move in only one is mixed news, and the rule skips it.
- **The markets may underreact.** Kalshi's payrolls markets are small. A trader may anchor on the last payrolls report or on the consensus, and give the weekly counts too little weight.
- **Who loses:** traders who hold or quote the other side at a price that hasn't moved with the claims.
- **Why it may fail:** both series are among the most watched US releases, so the prices may already hold them. Continuing claims for the survey week are public only about ten days before the report, so less time is left to trade.

## The sources

- **Main source:** Kliesen and Wheelock (2012), "How well do initial claims forecast employment growth over the business cycle and over time?", Federal Reserve Bank of St. Louis, *Economic Synopses* 2012, No. 7, published on 9 March 2012. It states no sample end, so the spec gives none. Its abstract is about initial claims only.
- **Second source:** Gavin and Kliesen (2002), "Unemployment insurance claims and economic activity", Federal Reserve Bank of St. Louis *Review* 84(3), 15–28.

The use of continuing claims, the rule that both series must agree, and the one market a report are this unit's own choices. No source tests them, and none tests a prediction market. No new source was read for this revision.

## What the dependency graph says

`KALSHI-PAYROLLS` has no research report in `docs/tickers/`, and the graph's edges cover price series, not event contracts. The thesis uses no edge of the graph.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market with a trade:

- **Window:** the market closes within `days_to_close: 30` days.
- **Survey week:** the month in the market's id gives the survey month. The survey week is the week, from Sunday to Saturday, that includes the 12th. FRED dates each week of `ICSA` and `CCSA` by its Saturday.
- **Signals:** for each of `ICSA` and `CCSA`, as known then from its vintages, use only the weeks up to the survey week. Skip the report until the survey week's own value of both is known. Take the mean of the last `weeks: 4` values, divided by the mean of the 4 values before them, less 1.
- **Side:** yes when both changes are −2% or less (`move: 0.02`), no when both are +2% or more, and else nothing.
- **One market a report:** of the report's markets in the window whose chosen side last traded from `low: 0.15` to `high: 0.85`, buy the one whose side's last price is nearest 50c. The first in id order breaks a tie.
- **Size:** `stake: 0.05` of the bankroll, as a taker who pays Kalshi's fee. The part not filled stays in force at later trades until the market closes, so a thin day doesn't shrink the bet. It is held to its payout.
- **Once:** after it orders a report's market, the rule orders nothing more for that report.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters are the first member's, and they are not searched. The new choices (the second series, the agreement, the one market nearest 50c and the order that stays in force) were made before the test.

## The result expected, and what refutes it

Expected: a return above bills after fees, from many reports, not from one, with the yes and the no sides both above 0.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The rule makes at most one bet a month since 2023, and the agreement skips some months, so it has at most about 40 bets and the test has little power. A `rejected` verdict from too little exposure also refutes it here: it is the cost of one bet a month.

## The test

`uv run python scripts/backtest.py kalshi-payrolls-claims-agree`, one trial, from 2023-03-12 to 2026-12-10 (1,370 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_payrolls_claims_agree.py`. It ran once, with the parameters above. The family now has 2 trials, so `kalshi-payrolls-claims` was run again with `--family`. Its result did not change: Sharpe −0.47, rejected.

## The result

**Rejected.**

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +9.5% | +18.5% |
| Return a year | +2.5% | +4.6% |
| Volatility | 3.4% | 0.0% |
| Sharpe ratio | −0.61 | — |
| Max drawdown | −5.3% | 0.0% |

- The deflated Sharpe ratio is 0.01 against the level of 0.95, over 2 trials, and StepM does not reject a zero alpha.
- The mean excess over bills is −0.0056% a period, so the excess check fails.
- The mean gross exposure is 0.03%, under the least of 1%. It held a position on 35 of 1,370 days.
- **After the source:** every period is after 9 March 2012, and the mean excess is below 0. So the edge did not hold after the source.

**The thesis did not hold.** From 2023 to 2026, the two series agreed by 2% or more in only 6 reports. The rule ordered one market in each of them, and 5 orders filled. The side's price is its last trade at the decision:

| Report | Ordered | Side | Price | Result |
| --- | --- | --- | --- | --- |
| March 2023 | 2023-04-07 | no | 30c | lost; no fill |
| July 2023 | 2023-07-28 | yes | 61c | lost |
| November 2023 | 2023-12-01 | no | 40c | lost |
| February 2024 | 2024-03-01 | no | 48c | lost |
| June 2025 | 2025-06-27 | no | 75c | won |
| December 2025 | 2025-12-25 | yes | 44c | lost |

- **The signal was wrong 5 times in 6.** One bet a report removed the false count of wins in the first member. With the bets counted honestly, agreement between the two series did not pick the side.
- **The loss came from two bets.** July 2023 lost 3.6% of the bankroll and December 2025 lost 5.3%. The November 2023 and February 2024 orders filled only a little before the report.
- **It acts late.** Continuing claims for the survey week are public about ten days before the report. So 4 of the 6 orders came six or seven days before the report, and one came on the report's day, when few trades were left to fill them.
- **Six bets can't show an edge or its absence.** The result refutes the thesis by the test set before it, but the sample is too small to say much more about claims and payrolls.

## What the unit had to do without

- **The consensus forecast.** Claims give a direction and no level, so the rule can't tell whether the price already holds the news. Issue #1405 asks for this dataset.
- **An order book.** Orders fill only at later trades, so a bet placed close to the report could fill little.
- **A long sample.** The markets start in 2023. The agreement of the two series came in only 6 reports.
- **The sources' full text.** Only the abstracts could be read, and they are about initial claims. The use of continuing claims is this unit's own choice.

These are recorded under `wanted` in the spec.

## Literature

No new source was read. Kliesen and Wheelock (2012) has issue #2280, and Gavin and Kliesen (2002) has issue #2281.

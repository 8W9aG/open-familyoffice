# Buy the side of Kalshi's payrolls markets that ADP's private payrolls favour

**Correction (#5007).** The old replay counted buy requests even when it skipped a repeat on a market it had bought or an order still on the book. The gap between requests and fills cannot tell us how often a trade was missing. Exposure depends on the number of markets bought, the size of each purchase and the time held.

Draw `draw-1212045057`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The two Polymarket Bitcoin series name no strike in their ids, and their stored bars hold no question text, so a rule can't compare their prices with a model of Bitcoin's path. This unit uses the draw's last suggestion, `KALSHI-PAYROLLS`, a monthly series. It reads a signal that no strategy reads yet: ADP's National Employment Report of private payrolls (FRED's `ADPMNUSNERSA`), which this PR registers. ADP publishes it on the Wednesday before the BLS report. This thesis was committed before any code was written or any test was run. Only the markets' ids and the ADP series' vintage dates were read first, never a price, a payout or an ADP value. The write-ups of `kalshi-payrolls-base-rate`, `kalshi-payrolls-claims` and `kalshi-payrolls-claims-agree`, which trade the same markets, were read too.

## In brief

- **Claim:** Kalshi's payrolls prices don't move far enough toward ADP's private payrolls in the two days before the BLS report.
- **Rule:** Between ADP's report and the BLS report, buy the side whose chance from ADP's change is 10c or more above its price, at 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe +0.42 and +11.9% a year, against bills' +4.6% a year, from 2023 to 2026, with a drawdown of 20.4%; rejected.

## The claim

In the two days between ADP's report and the BLS report, the prices of Kalshi's payrolls markets don't move far enough toward what ADP's private payrolls say. So the side that a forecast from ADP favours by a wide margin earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **ADP measures much of the same thing.** ADP processes the payroll of about a fifth of US private employees. Cajner et al. (2019) find that ADP's payroll data and the BLS survey come from samples of about the same size, and that a mix of the two measures true employment growth better than either.
- **So ADP's number is news about the BLS print.** The BLS report's first print is the sum of true growth and the survey's sampling error. ADP's number is correlated with the first part.
- **Who loses:** traders who discount ADP's report after the months when it missed the BLS print by a lot, and traders who set prices before Wednesday and don't revise them.
- **Why it may fail:** ADP's report is one of the most watched releases of the month, so the price may already hold it. The literature that Cajner et al. (2019) review finds that ADP's published report "does not appear to improve forecasts based on other available information, such as existing consensus forecasts (Gregory and Zhu, 2014; Hatzius et al., 2016)". Their own gain comes from ADP's microdata, not from the published report, and they write that "the main value of the ADP data is not in forecasting CES". ADP also changed its method in August 2022, with the Stanford Digital Economy Lab, so the paper's sample isn't the series that this unit reads. The expected result is therefore a rejection. The test asks whether a small Kalshi market, unlike the consensus, leaves ADP's news unpriced.

## The sources

- **Main source:** Cajner, Crane, Decker, Hamins-Puertolas and Kurz (2019), "Improving the Accuracy of Economic Measurement with Multiple Data Sources: The Case of Payroll Employment Data", Finance and Economics Discussion Series 2019-065, Federal Reserve Board, dated August 30, 2019 (https://doi.org/10.17016/FEDS.2019.065). Its forecasting tables state "Estimation period: 2007m1-2018m9", so the sample end is September 2018, given as 2018-09-30. The paper was read through the FEDS PDF.
- **Cited in it, not read:** Gregory and Zhu (2014), "Testing the Value of Lead Information in Forecasting Monthly Changes in Employment from the Bureau of Labor Statistics"; Hatzius et al. (2016).

No source tests this rule, its windows or its thresholds. They are this unit's own choices.

## What the dependency graph says

The graph has no node for `KALSHI-PAYROLLS` or for `ADPMNUSNERSA`, and there is no research report on either (`docs/tickers/`). So the thesis uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market:

- **Window:** the market closes within `days_to_close: 7` days, and its last trade is at most `fresh: 3` days old.
- **The report's month:** the month in the market's id. ADP's value for that month must be known, from its vintages, and PAYEMS's value for that month must not be known yet. So the rule trades only between ADP's report and the BLS report. FRED's store reads each vintage from the day after its release, so a Wednesday report is read from Thursday 00:00 UTC.
- **The forecast:** ADP's change in that month, in jobs, plus the mean of the gap (the PAYEMS change, in jobs, less the ADP change) over the last `months: 24` months for which both are known. The gap's sample standard deviation over the same months is the spread. Both series are read as known then. The gap's mean holds the government's jobs, which ADP doesn't count.
- **The chance of yes:** the chance that a normal draw with that mean and that spread is above the threshold in the market's id.
- **Side:** yes when the chance of yes is above the yes price by `gap: 0.10` or more. No when the chance of no is above the no price by 10c or more. Else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. The gap, the price band, the stake and the freshness are those of `kalshi-payrolls-base-rate`. Seven days holds the week of the report and no earlier month. Twenty-four months gives a spread from enough months, and still follows ADP's 2022 method.

## The result expected, and what refutes it

Expected, if the claim holds: a return above bills after fees, with gains from both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, and the rule trades at most two days a month, so the sample is about one independent bet for each month since 2023, and the test has little power.

## The test

`uv run python scripts/backtest.py kalshi-payrolls-adp-bridge`, one trial, from 2023-03-12 to 2026-12-12 (1,372 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_payrolls_adp_bridge.py`. It used the parameters above.

## The result

**Rejected.**

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +45.2% | +18.6% |
| Return a year | +10.4% | +4.6% |
| Volatility | 20.6% | 0.0% |
| Sharpe ratio | +0.36 | — |
| Max drawdown | −20.2% | 0.0% |

- The deflated Sharpe ratio is 0.77 against the level of 0.95, and StepM does not reject a zero alpha.
- The mean excess over bills is +0.020% a period, so the excess check passes.
- The mean gross exposure is 0.68%, under the least of 1%. The rule holds positions for a day or two each month, so it held a position on only 8.7% of the days.
- 130 of 267 orders filled at later trades. Fees were 5.7% of the starting capital.
- **After the source:** every period is after the sample end of September 2018, and the mean excess is above 0. With a Sharpe ratio this low, that is weak support.

**The thesis did not hold by the test set before the run,** because the verdict is `rejected`. The excess over bills has the expected sign, but it can't be told from luck. Its whole gain is from one year:

| Year | Strategy | Bills |
| --- | --- | --- |
| 2023 | +2.7% | +4.3% |
| 2024 | +3.1% | +5.2% |
| 2025 | −10.9% | +4.2% |
| 2026 | +53.9% | +3.7% |

- **Three years of four were below bills.** In 2025 the rule lost 10.9%. The gain is from the 2026 reports, and about half of it from June, July and August 2026.
- **The markets ordered won more often than their price, on both sides.** These counts were made after the test, from the last price before each order, not from the fill. Of 68 yes markets, 39 won, at a mean price of 34c. Of 65 no markets, 24 won, at a mean price of 30c. With the same money in each market, yes would have made 97% a dollar and no 26%, before fees. But only 19 of the 43 reports made money with the same money in each market, so a few reports carry the result.
- **The rule bought far from the money.** Its mean price was 32c. The forecast's spread, from 24 months of gaps between ADP and the BLS, is wide. So the forecast often gave a cheap side a chance much above its price, and the markets of one report moved together.

**The last report isn't settled in the data.** The stored Kalshi trades end before the November 2026 report, so the test marks its 7 positions at their last price.

## What the unit had to do without

- **The first prints.** The gap between the two series is read from their values as known at each decision, which are revised. The BLS's first print, which the markets settle on, has a larger error. So the spread may be too narrow or too wide.
- **The consensus forecast.** The rule can't tell whether ADP's news was already in the economists' forecast, which Cajner et al. (2019) find holds most of what ADP's report says. Issue #1405 asks for this dataset.
- **An order book.** Orders fill only at later trades, and only 130 of 267 orders filled. The exposure check fails for this reason.
- **A long sample.** The markets start in 2023, and the test has 43 settled reports.

The consensus forecast and the order book are recorded under `wanted` in the spec.

## Literature

Cajner et al. (2019) has no page in `docs/literature/`, so this unit opens #2794 to review it.

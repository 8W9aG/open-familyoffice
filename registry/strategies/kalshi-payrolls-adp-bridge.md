# Buy the side of Kalshi's payrolls markets that ADP's private payrolls favour

Draw `draw-1212045057`: an explore draw for a monthly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, reads `polymarket-prices`, a price history with no size or side, which the contract replay can't fill. The two Polymarket Bitcoin series name no strike in their ids, and their stored bars hold no question text, so a rule can't compare their prices with a model of Bitcoin's path. This unit uses the draw's last suggestion, `KALSHI-PAYROLLS`, a monthly series. It reads a signal that no strategy reads yet: ADP's National Employment Report of private payrolls (FRED's `ADPMNUSNERSA`), which this PR registers. ADP publishes it on the Wednesday before the BLS report. This thesis was committed before any code was written or any test was run. Only the markets' ids and the ADP series' vintage dates were read first, never a price, a payout or an ADP value. The write-ups of `kalshi-payrolls-base-rate`, `kalshi-payrolls-claims` and `kalshi-payrolls-claims-agree`, which trade the same markets, were read too.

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

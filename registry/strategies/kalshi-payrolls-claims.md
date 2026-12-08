# Buy the side of Kalshi's payrolls markets that weekly jobless claims favour

Draw `draw-1208211721`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it. This unit uses another suggestion, `KALSHI-PAYROLLS`, which no strategy trades by itself. It reads a weekly signal that no prediction-market strategy reads yet: initial claims for unemployment insurance (FRED's `ICSA`). This thesis was committed before any code was written or any test was run. Only the markets' ids, open dates and close dates were read first, never a price or a payout.

## The claim

When initial claims fell from one month's payroll survey week to the next, nonfarm payrolls beat the thresholds of Kalshi's payrolls markets more often than the prices say. When claims rose, payrolls fall short more often than the prices say. So the side that claims favour earns more than Treasury bills after Kalshi's fee.

## The mechanism

- **Claims measure lay-offs before the payrolls report does.** The Department of Labor publishes each week's initial claims on the Thursday after it. The Bureau of Labor Statistics counts payrolls for the pay period that includes the 12th of the month, and publishes them about three weeks later. So the claims that cover the survey month are public for about two weeks before the market closes.
- **The markets may underreact.** Kalshi's payrolls markets are small. A trader may anchor on the last payrolls report or on the consensus, and give a public weekly count too little weight.
- **Who loses:** traders who hold or quote the other side at a price that hasn't moved with the claims.
- **Why it may fail:** claims count only lay-offs, and payrolls also depend on hiring. Claims are also among the most watched US releases, so the prices may already hold them.

## The sources

- **Main source:** Kliesen and Wheelock (2012), "How well do initial claims forecast employment growth over the business cycle and over time?", Federal Reserve Bank of St. Louis, *Economic Synopses* 2012, No. 7, published on 9 March 2012. Its abstract says: "Initial claims may now be useful for forecasting employment growth during periods of increasing economic activity." Only the abstract could be read. It states no sample end, so the spec gives none.
- **Second source:** Gavin and Kliesen (2002), "Unemployment insurance claims and economic activity", Federal Reserve Bank of St. Louis *Review* 84(3), 15–28. Its abstract says that claims "help to predict changes in monthly labor variables". Only the abstract could be read.

Neither abstract gives the sign, the size or the transformation of claims. The sign here comes from the mechanism: more lay-offs mean fewer jobs added. The windows are this unit's own choice. Neither source tests a prediction market.

## The exact rule

At 00:00 UTC each day, for each open `KALSHI-PAYROLLS` market with a trade:

- **Window:** the market closes within `days_to_close: 30` days.
- **Survey week:** the month in the market's id gives the survey month. The survey week is the week, from Sunday to Saturday, that includes the 12th. `ICSA` dates each week by its Saturday.
- **Signal:** use `ICSA` as known then, from its vintages, and only the weeks up to the survey week. Skip the market until the survey week's own value is known. Take the mean of the last `weeks: 4` values, divided by the mean of the 4 values before them, less 1.
- **Side:** yes when the change is −2% or less (`move: 0.02`), no when it is +2% or more, and else nothing.
- **Price:** buy the side when its last traded price is from `low: 0.15` to `high: 0.85`.
- **Size:** `stake: 0.05` of the bankroll for each market, as a taker who pays Kalshi's fee, held to its payout. The replay buys each market at most once. A market with no fill is tried again the next day.
- **Benchmark:** cash, as three-month Treasury bills.

The parameters were chosen before the test and are not searched. Four weeks is the average that the Department of Labor reports.

## The result expected, and what refutes it

Expected: a return above bills after fees, with gains from both sides and from many reports, not from one.

Refuted if the mean excess over bills is at or below 0 after fees, or if the harness's verdict is `rejected`. The markets of one report share one outcome, so the sample is about one independent bet for each month since 2023, and the test has little power.

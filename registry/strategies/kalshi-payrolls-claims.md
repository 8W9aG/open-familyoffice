# Buy the side of Kalshi's payrolls markets that weekly jobless claims favour

Draw `draw-1208211721`: an explore draw for a weekly strategy in the prediction markets market. The draw's first suggestion, `POLYMARKET-US-ELECTIONS`, has prices with no size or side, so the contract replay can't fill it. This unit uses another suggestion, `KALSHI-PAYROLLS`, which no strategy trades by itself. It reads a weekly signal that no prediction-market strategy reads yet: initial claims for unemployment insurance (FRED's `ICSA`). This thesis was committed before any code was written or any test was run. Only the markets' ids, open dates and close dates were read first, never a price or a payout.

## In brief

- **Claim:** Initial jobless claims up to the payroll survey week predict Kalshi's payrolls markets better than their prices do.
- **Rule:** Once the survey week's claims are known, buy yes after a 2% fall in their four-week mean or no after a 2% rise, at 15c to 85c, with 5% of the bankroll, and hold it.
- **Result:** Sharpe -0.47 and +0.5% a year, against bills' +4.6% a year, from 2023 to 2026, with a drawdown of 16.5%; rejected.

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

## The test

`uv run python scripts/backtest.py kalshi-payrolls-claims`, one trial, from 2023-03-12 to 2026-12-08 (1,368 daily periods). The rule is `open_familyoffice/strategies/kalshi/kalshi_payrolls_claims.py`. It ran once, with the parameters above.

## The result

**Rejected.**

| Metric | Strategy, net | Treasury bills |
| --- | --- | --- |
| Total return | +2.0% | +18.5% |
| Return a year | +0.5% | +4.6% |
| Volatility | 7.9% | 0.0% |
| Sharpe ratio | −0.47 | — |
| Max drawdown | −16.5% | 0.0% |

- The deflated Sharpe ratio is 0.16 against the level of 0.95, and StepM does not reject a zero alpha.
- The mean excess over bills is −0.010% a period, so the excess check fails.
- The mean gross exposure is 0.96%, just under the least of 1%. It held a position on 34.5% of the days.
- **After the source:** every period is after 9 March 2012, and the mean excess is below 0. So the edge did not hold after the source.

**The thesis did not hold.** The rule ordered 177 markets and bought 172 of them, in 31 monthly reports. All 172 settled. The table gives the profit after fees on the money paid:

| Side | Markets | Won | Paid | Profit | Per dollar |
| --- | --- | --- | --- | --- | --- |
| yes, after a fall of claims | 109 | 76 | $53,430 | −$4,192 | −7.8% |
| no, after a rise of claims | 63 | 34 | $38,672 | −$10,736 | −27.8% |
| both | 172 | 110 | $92,102 | −$14,928 | −16.2% |

- **Both sides lost money.** So the failure is not one of the sign.
- **The count of wins misleads.** The rule won 64% of its markets, at a mean price of 53c, and 19 of the 31 reports made money. But the markets of one report win or lose mostly together, and the dollars went where trading was heavy. Six reports lost $33,431 between them: May and June 2024, January, July and September 2025, and July 2026. Five of those six lost every market.
- **2026 doesn't rescue it.** Its markets won 70 of 83, because Kalshi listed more thresholds for each report. They are seven reports, not 83 bets. A rule with equal dollars in each market would look better, but that would be chosen after seeing this result.
- **A likely reason** is that claims count lay-offs, while the reports that lost may have turned on hiring. This test can't show that.

## What the unit had to do without

- **The consensus forecast.** Claims give a direction and no level. So the rule bought each mid-priced threshold, whether or not the price already held the news. Issue #1405 asks for this dataset.
- **An order book.** Orders fill only at later trades, so the money in one report ranged from $16 to $12,543.
- **A long sample.** The markets start in 2023, and the test has 31 reports with a fill.
- **The sources' full text.** Only the abstracts could be read, so the windows are not the authors' own.

The first two are recorded under `wanted` in the spec.

## Literature

- Kliesen and Wheelock (2012): issue #2280.
- Gavin and Kliesen (2002): issue #2281.

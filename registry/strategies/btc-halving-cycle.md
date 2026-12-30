# Bitcoin for 18 months after each halving

Draw `draw-1203204430`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin rises most in the 18 months after each halving of the miners' reward, so holding it only then beats holding it always.
- **Rule:** At the start of each month, hold BTC-USD while a halving happened in the last 18 months, else bills.
- **Result:** Sharpe +1.21 against BTC-USD's +1.01 from 2015 to 2026, with a drawdown of 59% against 84%; candidate.

## The claim

Bitcoin's price has risen most in the months after each halving of the miners' reward, and fallen in the long spells between. So at the start of each month, hold BTC-USD while a halving happened in the last 18 months, and bills otherwise. The book earns a higher Sharpe ratio than holding BTC-USD throughout, with a smaller drawdown.

## The mechanism

A halving cuts the new supply of bitcoin by half on a known block. Miners sell much of their new coins to pay their costs, so after the halving they sell half as much each day. When demand stays the same, a smaller flow of new coins for sale lifts the price over the following months. The halving is also a story that brings attention and new buyers. When the rise ends, the price falls in a long bear market before the next halving. The ones who lose to the rule are the holders who stay in through the bear market in the third and fourth year of the cycle.

The supply shock is known years ahead, so an efficient market would price it in before the halving. This test asks whether it doesn't.

## The sources

- Meynkhard, A. (2019). Fair market value of bitcoin: halving effect. *Investment Management and Financial Innovations* 16(4), 72–85. DOI 10.21511/imfi.16(4).2019.07. Published on 2019-11-28 (Crossref). Only its abstract was read, through Crossref: the publisher's page failed with a certificate error. The abstract says that the halving of the miners' reward every four years goes with a higher market value of bitcoin, by a Kendall rank correlation. It doesn't state the last day of its data, so the spec gives only the publication date. The backtest splits there, so the halving of May 2020 and that of April 2024 are out of sample.
- The `macro-calendar` dataset's `market.btc_halving` (registered as the untradable ticker `MARKET-BTC-HALVING`): each halving at its block's time, known only when the block is mined. In BTC-USD's span on Coinbase, from 2015-07-20, the halvings are 2016-07-09, 2020-05-11 and 2024-04-20.

## The exact rule

- Ticker: BTC-USD.
- Horizon: monthly.
- Signal: hold while `after(macro-calendar.market.btc_halving, hours: window)`, that is, while a halving happened in the last `window` hours, with `window: 13152` (548 days, 18 months).
- Sizing: the whole book in BTC-USD while the signal holds, else bills.
- Benchmark: the default, BTC-USD bought and held.

The 18 months are this thesis's choice, not tuned on this data. They come from the common account of the cycles that ended before the source: the peaks of 2013 and 2017 came 12 and 17 months after their halvings. The 2017 peak is in this backtest's span, so the window is not free of the in-sample data. Only three halvings fall in the span, so the test has three cycles, not many independent trials.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above BTC-USD's and a smaller drawdown, by stepping out of the bear markets of 2018 and 2022, and a mean excess over BTC-USD above 0 after the source's date.

Refuted if the net Sharpe ratio is at or below BTC-USD's, or the deflated Sharpe ratio is below the harness's level. Also refuted, for the claim that the cycle still holds, if the mean excess after 2019-11-28 is at or below 0.

## The result

The harness ran the spec from 2015-08-02 to 2026-12-02, 4,141 daily periods (`backtests/btc-halving-cycle.json`). The verdict is **candidate**.

| | The rule, net | BTC-USD bought and held |
|---|---|---|
| Return a year | +57.4% | +60.1% |
| Volatility | 44.3% | 66.4% |
| Sharpe ratio | +1.19 | +1.01 |
| Maximum drawdown | −59.2% | −83.8% |

- The rule was in the market 39.7% of the time. Its beta to BTC-USD is 0.44.
- The deflated Sharpe ratio is 1.000 over 1 trial, above the level of 0.95, and StepM rejects a zero alpha at a family-wise error of 10%.
- Its mean excess over BTC-USD is −0.05% a day, so the "excess after costs and tax" check fails. The rule earns a higher Sharpe ratio with less risk, not a higher return.
- Costs take 45% of its Sharpe ratio before costs, over Carver's limit of a third. That is a warning, not a fail. The rule trades about twice a cycle, so this share is high for so few trades. This run did not find which part of the cost causes it.

**After the source.** The backtest splits at the publication, 2019-11-28. Before it, over 1,580 days and one halving, the rule's Sharpe ratio is +1.49 against BTC-USD's +1.37. After it, over 2,561 days and two halvings, the rule's Sharpe ratio is +1.07 against BTC-USD's +0.80. So the edge in Sharpe ratio held, and grew, after the source. But the mean excess over BTC-USD after the date is −0.01% a day, below 0.

**Did the thesis hold?** In part. The rule beat BTC-USD on Sharpe ratio and on drawdown, as expected, before and after the source. It stepped out of most of the bear markets of 2018 and 2022. But the thesis also named a mean excess after the source above 0, and that is not so: the rule is out of the market 60% of the time, and bitcoin also rose in the years between the cycles' peaks, such as 2019 and 2023. So the rule is a way to hold bitcoin with less risk, not a way to earn more than bitcoin. The 18-month window is not free of in-sample data: the 2017 peak, inside the span, was one of the two peaks it came from. The two halvings after the source are out of sample, and the rule kept its edge in Sharpe ratio through both.

## What it had to do without

- **Three cycles.** Only three halvings fall in BTC-USD's span on Coinbase, so the result rests on three cycles. The DSR counts one trial, and three cycles are a small sample. A longer series from a regulated venue would add the 2012 halving (`wanted` in the spec).
- **The source.** Only the abstract of Meynkhard (2019) was read. It states no sample end and no span after a halving, so the 18 months are the thesis's choice.
- **Costs.** The spread is the harness's estimate from daily ranges, not a quoted spread.

## Literature

- Meynkhard (2019), Fair market value of bitcoin: halving effect: #1797.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0043 a period, and its mean excess is -0.000471 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 3 of 4,154 days change by more than 0.02 points, and the largest change is 0.04 points. The Sharpe ratio stays +1.207, the return a year stays 57.1%, and the largest drawdown stays 59.4%. The verdict stays *candidate*. The text above keeps the figures of the earlier run.

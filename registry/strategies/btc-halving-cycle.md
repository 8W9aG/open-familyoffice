# Bitcoin for 18 months after each halving

Draw `draw-1203204430`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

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

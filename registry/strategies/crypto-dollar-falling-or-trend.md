# BTC and ETH in quarters after the dollar falls or the coin rises

Draw `draw-1204095412`: a revise draw (`strategies`, `crypto`, `quarterly`) of `crypto-dollar-falling`. It is a new trial in that family. This thesis is committed before any test.

## In brief

- **Claim:** Crypto is worth holding in a quarter unless the dollar rose and the coin fell, so the gate keeps more of crypto's mean than the dollar gate alone.
- **Rule:** At the start of each quarter, hold each of BTC-USD and ETH-USD when the broad dollar fell over 63 values or the coin rose over 90 days, else bills.
- **Result:** Sharpe +1.03 against 1/N's +0.96 from 2016 to 2026, with a drawdown of 85% against 89%; candidate.

## The claim

At the start of each quarter, hold each of `BTC-USD` and `ETH-USD` when the Federal Reserve's nominal broad dollar index (`fred` `DTWEXBGS`) fell over its last 63 daily values, as known then, **or** when the coin's own return over the last 90 days is above zero. Hold three-month Treasury bills only when both say no: the dollar rose and the coin fell. The claim is that this beats `1/N` buy-and-hold of the two coins after costs and tax, also on the arithmetic mean excess that `crypto-dollar-falling` failed.

## What failed in `crypto-dollar-falling`

`crypto-dollar-falling` is a candidate with a Sharpe ratio of +1.39, but its mean excess over `1/N` after costs and tax was −0.000115 a period, which was the first refutation that its thesis set. It held the coins in only about half of the quarters (48% mean gross exposure). It missed strong quarters in which the dollar rose but crypto was already in a rally, such as 2015-Q4 (+82%), 2020-Q2 (+42%), 2023-Q4 (+57%) and 2026-Q3 (+43%). So it got about half of crypto's high arithmetic mean.

This revision keeps the dollar gate and adds a second way in. The rule goes to bills only in quarters when both the funding signal and the coin's own trend are negative, such as 2018 and 2022. It should hold more of the time, and so keep more of the arithmetic mean, but still avoid the worst quarters.

## The mechanism

- **The dollar.** A strong dollar tightens global bank leverage and risk-taking (Avdjiev, Du, Koch and Shin, 2019). Leveraged, risk-seeking buyers hold most crypto, so they sell it when dollar funding tightens.
- **The coin's own trend.** Crypto returns continue at horizons of weeks to months, from investor attention and slow adoption (Liu and Tsyvinski, 2021). A rally that is driven by crypto's own demand can continue while the dollar rises.
- **Both negative.** When funding tightens and the coin already falls, no buyer group supports the price. The losers are the holders who stay in through these quarters. The rule's gain is the bills it holds then.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The dollar mechanism. It tests no crypto rule.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727. Time-series momentum in crypto. It tests no rule that combines momentum with the dollar, so the spec gets no `source` and the backtest no split by its date.
- The parent unit, `crypto-dollar-falling`, and its write-up.
- The windows are fixed before the test, with no sweep: 63 business days of the dollar index as in the parent, and 90 calendar days of the coin's price, which is one quarter of crypto's seven-day trading and the lookback of `crypto-momentum-90d`.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then.
- Horizon: `quarterly`.
- Family: `crypto-dollar-falling`.
- Parameters: `window: 63`, `trend: 90`, `zero: 0`.
- Score: `price`.
- When: `return(series(fred.DTWEXBGS), window) < $zero or return(price, trend) > $zero`, for each coin.
- Sizing: `weights: equal`, `side: long`. Bills for a coin when its gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: mean gross exposure well above the parent's 48%, perhaps 65% to 75%. The net Sharpe ratio above `1/N`'s and near the parent's. The maximum drawdown smaller than `1/N`'s. The mean excess over `1/N` after costs and tax above zero.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, as for the parent, or if the net Sharpe ratio is below `1/N`'s. If the Sharpe ratio falls below the parent's +1.39 while the excess stays at or below zero, the second way in only added risk.

## The result

The test: `scripts/backtest.py crypto-dollar-falling-or-trend`, on Coinbase Exchange daily bars for `BTC-USD` and `ETH-USD` and FRED's `DTWEXBGS` as known at each bar, from 2016-01-02 to 2026-12-03 (3,989 periods). The 90-day trend needs its history, so the test starts three months after the parent's. Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay the venue's costs. The returns are before UK tax.

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (**DSR 0.993** against 0.95, over 2 trials), position (81.6% mean gross exposure) and UK tax passed. **StepM failed**: it doesn't reject zero alpha at a 10% family-wise error rate. **Excess after costs and tax failed**: the mean excess over the benchmark was −0.000143 a period, below the parent's −0.000115. The competitor check (`BTC-USD`) gives −0.000128.

| Metric | Strategy, net | `BTC-USD` buy and hold | 1/N | Parent, net |
| --- | --- | --- | --- | --- |
| A year | +52.5% | +54.9% | +53.0% | +84.0% |
| Volatility | 69.1% | 66.7% | | |
| Sharpe ratio | +0.93 | +0.96 | +0.95 | +1.38 |
| Sortino ratio | +1.35 | +1.42 | | |
| Max drawdown | −92.3% | −83.8% | −88.7% | −75.7% |

Costs are small: they take 5% of the Sharpe ratio before costs, and turnover is 0.57% of the book a day.

**Where the second way in lost.** Exposure rose from the parent's 48% to 82%, as expected. But the quarters that the trend gate added were mostly the quarters after a peak. A 90-day return read at the start of a quarter is highest just after a rally, so the gate entered when the rally was over:

| Quarter | Rule | Parent |
| --- | --- | --- |
| 2018-Q1 | −49% | −2% |
| 2018-Q3 | −50% | −2% |
| 2019-Q3 | −30% | −2% |
| 2020-Q2 | +66% | +1% |
| 2022-Q1 | −12% | +0% |
| 2022-Q4 | −13% | +1% |

The maximum drawdown, −92.3%, ran from 2018-01-13 to 2018-12-15. The parent was in bills for most of 2018, and its drawdown in that span was smaller. The trend gate caught 2020-Q2 (+66%), one of the quarters that the parent missed. Like the parent, it gained little in 2023-Q4 (+4%) and 2026-Q3 (+1%).

**Did the thesis hold?** No. Each of its refutations is true: the mean excess over `1/N` after costs and tax is below zero, the net Sharpe ratio (+0.93) is below `1/N`'s (+0.95), and it is below the parent's (+1.38 on the rerun) while the excess stays below zero. The second way in only added risk. The dollar gate alone sat out the post-peak quarters because the dollar rose in 2018 and 2022, and the coin's own trend undid that. At a quarterly rebalance, a 90-day trend in crypto is late. The unit has no `source`, so the harness makes no out-of-sample split.

The verdict label is candidate, though two required checks failed. The label is the one that `backtests/crypto-dollar-falling-or-trend.json` records.

**The family.** This is the family's second trial. The rerun of `crypto-dollar-falling` over two trials keeps its verdict, candidate (Sharpe +1.38).

## What it did without

- **A small sample.** About 44 quarters, so few decisions. A handful of quarters (2017-Q4, 2020-Q4, 2021-Q1, 2019-Q2) carry much of the mean.
- **Survivors.** Both coins are survivors.
- **Estimated spreads.** Spreads are estimated from each bar's range. Quoted spreads are listed under `wanted`.
- **No source for the combination.** No paper tests the dollar gate together with a crypto trend. Both windows were fixed before the test and not swept.

## Literature issues opened

None. Liu and Tsyvinski (2021) is issue #1158, and Avdjiev, Du, Koch and Shin (2019) is issue #1604.

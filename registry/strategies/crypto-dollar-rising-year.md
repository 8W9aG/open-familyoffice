# BTC and ETH unless the dollar rose over a quarter and over a year

Draw `draw-1210141235`: a revise draw (`strategies`, `crypto`, `quarterly`) of `crypto-dollar-falling-or-trend`. It is a new trial in the `crypto-dollar-falling` family. This thesis is committed before any test.

## In brief

- **Claim:** Crypto is worth holding in a quarter unless the dollar rose over both a quarter and a year, so the dollar gate keeps more of crypto's mean.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD in equal shares when the broad dollar fell over 63 or over 252 values, else bills.
- **Result:** Sharpe +1.25 against BTC-USD's +1.02 from 2015 to 2026, with a drawdown of 80% against 84%; candidate.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when the Federal Reserve's nominal broad dollar index (`fred` `DTWEXBGS`), as known then, fell over its last 63 daily values, **or** fell over its last 252 daily values. Hold three-month Treasury bills only when the dollar rose over both windows. The claim is that this beats `1/N` buy-and-hold of the two coins after costs and tax, on the net Sharpe ratio and on the arithmetic mean excess that `crypto-dollar-falling` and `crypto-dollar-falling-or-trend` failed.

## What failed in `crypto-dollar-falling-or-trend`

`crypto-dollar-falling-or-trend` added a second way into crypto, the coin's own 90-day return, to the parent's dollar gate. Its exposure rose from 48% to 82%, but its net Sharpe ratio fell to +0.93, below `1/N`'s +0.95, and its mean excess over `1/N` after costs and tax was −0.000143 a period. The trend gate was late. A 90-day return read at the start of a quarter is highest just after a rally, so the gate entered the quarters after a peak: 2018-Q1 (−49%), 2018-Q3 (−50%), 2019-Q3 (−30%), 2022-Q1 (−12%) and 2022-Q4 (−13%). In those quarters the dollar was rising, and the dollar gate alone had kept the parent in bills.

So the second way in must not come from the coin's own price. This revision takes it from the dollar again, on a slower window. A dollar that rose over the last quarter but is still lower than a year ago is a pause in a weak dollar, not a tightening. A dollar that rose over the quarter and over the year, as through 2018 and 2022, is a tightening. The rule goes to bills only then.

## The mechanism

- **The dollar.** A strong dollar tightens global bank leverage and risk-taking (Avdjiev, Du, Koch and Shin, 2019). Leveraged, risk-seeking buyers hold most crypto, so they sell it when dollar funding tightens.
- **Two windows.** The banks' balance sheets respond to the dollar's level over time, not only to its last quarter. A one-quarter rise after a year of decline leaves dollar funding easier than it was a year ago. So the funding channel is closed only when the dollar rose over both windows. The losers are the holders who stay in through a sustained dollar rally. The rule's gain is the bills it holds then.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The dollar mechanism. It tests no crypto rule, so the spec gets no `source` and the backtest no split by its date.
- The family's three earlier members, `crypto-dollar-falling`, `crypto-dollar-falling-or-trend` and `crypto-dollar-rising-half`, and their write-ups.
- The windows are fixed before the test, with no sweep: 63 business days of the dollar index, as in every earlier member, and 252 business days, one year of the index's daily values.

## What the dependency graph says

No research report covers `BTC-USD` or `ETH-USD` in `docs/tickers/`, so this thesis reads no edge into the two coins. The rule uses no edge from the graph: the dollar gate comes from the paper above and from the family's earlier members.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then.
- Horizon: `quarterly`.
- Family: `crypto-dollar-falling`.
- Parameters: `window: 63`, `year: 252`, `zero: 0`.
- Score: `price`.
- When: `return(series(fred.DTWEXBGS), window) < $zero or return(series(fred.DTWEXBGS), year) < $zero`.
- Sizing: `weights: equal`, `side: long`. Bills when the gate is closed.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: mean gross exposure between the parent's 48% and `crypto-dollar-falling-or-trend`'s 82%, perhaps 60% to 70%. The rule should stay in bills through most of 2018 and 2022, like the parent. The net Sharpe ratio above `1/N`'s and near the parent's. The maximum drawdown smaller than `1/N`'s. The mean excess over `1/N` after costs and tax above zero.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, or if the net Sharpe ratio is below `1/N`'s. If the rule holds crypto in 2018-Q1, 2018-Q3 or 2022-Q4 and loses there, as `crypto-dollar-falling-or-trend` did, the year window does not tell a tightening from a pause.

## The result

The test: `scripts/backtest.py crypto-dollar-rising-year`, on Coinbase Exchange daily bars for `BTC-USD` and `ETH-USD` and FRED's `DTWEXBGS` as known at each bar, from 2015-10-02 to 2026-12-09 (4,087 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay the venue's costs. The returns are before UK tax.

**Verdict label: candidate.** The look-ahead oracle, the deflated Sharpe ratio (**DSR 1.000** against 0.95, over 4 trials), StepM (it rejects zero alpha at a 10% family-wise error rate), position (59.7% mean gross exposure) and UK tax passed. **Excess after costs and tax failed**: the mean excess over the benchmark was −0.000088 a period. The benchmark that the verdict reads is buy and hold, which holds `BTC-USD` only, because `ETH-USD` lists later (#1903). The competitor check (`BTC-USD`) gives −0.000083 a period.

The family was rerun over four trials on the same data. Each member keeps its verdict label:

| Metric | Strategy, net | `BTC-USD` buy and hold | 1/N | `crypto-dollar-falling` | `crypto-dollar-falling-or-trend` | `crypto-dollar-rising-half` |
| --- | --- | --- | --- | --- | --- | --- |
| A year | +78.6% | +61.2% | +59.0% | +92.2% | +59.3% | +94.8% |
| Volatility | 58.7% | 66.9% | | | | |
| Sharpe ratio | +1.25 | +1.02 | +0.97 | +1.49 | +1.00 | +1.40 |
| Sortino ratio | +1.88 | +1.51 | | | | |
| Max drawdown | −79.8% | −83.8% | −88.7% | −67.5% | −85.2% | −66.6% |
| Mean gross exposure | 59.7% | | | 46.3% | 79.4% | 73.1% |
| Excess a period | −0.000088 | | | −0.000027 | −0.000056 | +0.000170 |
| Verdict label | candidate | | | candidate | candidate | paper trade |

Costs are small: they take 4% of the Sharpe ratio before costs, and turnover is 0.51% of the book a day.

**Where the year window added and lost.** Exposure rose from the parent's 46% to 60%, inside the range expected. The quarters in which the rule differs most from the parent:

| Quarter | Rule | Parent | `crypto-dollar-falling-or-trend` | 1/N |
| --- | --- | --- | --- | --- |
| 2018-Q1 | −49% | −2% | −49% | −50% |
| 2021-Q2 | −11% | −0% | −11% | −40% |
| 2023-Q4 | +47% | +2% | +4% | +57% |
| 2025-Q4 | −26% | +6% | −26% | −23% |
| 2026-Q2 | −20% | −1% | +0% | −14% |

The year window caught 2023-Q4 (+47%), which every earlier binary member missed: the dollar had risen over the third quarter of 2023 but was still below its level of a year before. It stayed in bills through 2018-Q3, 2018-Q4 and all of 2022, as expected. But it entered 2018-Q1, the first quarter after the peak of 2017, because the dollar had fallen through 2017 and rose only in its last quarter. That quarter lost 49%, as for `crypto-dollar-falling-or-trend`, and it began the maximum drawdown. It also held crypto in 2025-Q4 and 2026-Q2, when the dollar had risen over the last quarter but was lower than a year before, and lost there.

**Did the thesis hold?** No. The net Sharpe ratio, +1.25, is above `1/N`'s +0.97 and the maximum drawdown, −79.8%, is smaller than `1/N`'s −88.7%. But the mean excess over the benchmark after costs and tax is below zero, which the thesis set as a refutation. It is also below the parent's, so the year window added more risk than mean. The third refutation is true too: the rule held crypto in 2018-Q1 and lost 49%, so a year of dollar decline does not tell a pause from the start of a tightening. The unit has no `source`, so the harness makes no out-of-sample split.

In the family, only `crypto-dollar-rising-half` passes the excess check. Its gain over the binary members comes from holding crypto at half size in every quarter, not from a better dollar signal: each binary gate, fast or slow, misses some strong quarters and holds some weak ones.

## What it did without

- **A small sample.** About 44 quarters, so few decisions. A handful of quarters carry much of the mean, and the 252-value window changes the gate in only a few of them.
- **Survivors.** Both coins are survivors.
- **Estimated spreads.** Spreads are estimated from each bar's range. Quoted spreads are listed under `wanted`.
- **No source for the rule.** No paper tests a two-window dollar gate on crypto. Both windows were fixed before the test and not swept.

## Literature issues opened

None. Avdjiev, Du, Koch and Shin (2019) is issue #1604.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0029 a period, and its mean excess is -0.000326 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".

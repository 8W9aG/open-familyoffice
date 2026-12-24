# BTC and ETH at half size in quarters after the dollar rises

## In brief

- **Claim:** Crypto is worth holding at half size, not zero, in a quarter after the dollar rose, so the dollar gate keeps more of crypto's mean.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD in equal shares, at full size when the broad dollar fell over 63 values and at half size otherwise.
- **Result:** Sharpe +1.40 against +1.08 for BTC-USD and ETH-USD reset each quarter, from 2015 to 2026, with a drawdown of 67% against 88%; candidate.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares at full size when the Federal Reserve's nominal broad dollar index (`fred` `DTWEXBGS`) fell over its last 63 daily values, as known then. When the dollar rose, hold each coin at half size and put the other half in three-month Treasury bills. Never go fully to bills. The claim is that this beats `1/N` buy-and-hold of the two coins after costs and tax, also on the arithmetic mean excess that both earlier members of the family failed.

## What failed in `crypto-dollar-falling-or-trend`

`crypto-dollar-falling-or-trend` added a second way in to the dollar gate of `crypto-dollar-falling`: hold a coin also when its own 90-day return is above zero. Its exposure rose from the parent's 48% to 82%, but the net Sharpe ratio fell from +1.38 to +0.93, below `1/N`'s +0.95, and the mean excess over `1/N` after costs and tax fell to −0.000143 a period. The quarters that the trend gate added were mostly the quarters just after a peak, such as 2018-Q1 (−49%), 2018-Q3 (−50%) and 2019-Q3 (−30%). A 90-day return read at the start of a quarter is highest just after a rally, so the trend gate chose the wrong quarters.

The parent's own failure was the other side. It held bills in about half of the quarters, so it missed strong quarters in which the dollar rose, such as 2015-Q4, 2023-Q4 and 2026-Q3, and its mean excess over `1/N` was below zero.

This revision drops the trend gate, so no coin signal chooses the quarters. It keeps only the dollar gate, and makes the gate shrink the book in place of closing it. In a quarter after the dollar rose, it holds half of each coin. So it keeps half of a rally that the parent missed, and takes half of a loss such as 2018's in place of all of it, as `crypto-dollar-falling-or-trend` did.

## The mechanism

- **The dollar.** A strong dollar tightens global bank leverage and risk-taking (Avdjiev, Du, Koch and Shin, 2019). Leveraged, risk-seeking buyers hold most crypto, so they sell it when dollar funding tightens. That makes a quarter after the dollar rose worse on average, not always bad.
- **Half, not none.** The dollar signal is noisy at one quarter, and crypto's mean is high. A signal that changes the mean but not the sign earns most when it changes the size of the position, not its existence. The losers are the holders who stay at full size through quarters of tight dollar funding.

## The sources

- Avdjiev, S., Du, W., Koch, C. and Shin, H. S. (2019). The dollar, bank leverage, and deviations from covered interest parity. *American Economic Review: Insights* 1(2), 193–208. The dollar mechanism. It tests no crypto rule, so the spec gets no `source` and the backtest no split by its date.
- The family's two earlier members, `crypto-dollar-falling` and `crypto-dollar-falling-or-trend`, and their write-ups.
- The parameters are fixed before the test, with no sweep: 63 business days of the dollar index, as in both earlier members, and a half size, the midpoint between the parent's bills and full size.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DTWEXBGS`, read at each bar as its last value visible then.
- Horizon: `quarterly`.
- Family: `crypto-dollar-falling`.
- Parameters: `window: 63`, `zero: 0`, `one: 1`, `two: 2`.
- Score: `price`. No `when`: both coins are always held.
- Sizing: `weights: equal`, `side: long`.
- Scale: `difference($one, ratio(return(series(fred.DTWEXBGS), window) > $zero, $two))`. It is 1 when the dollar did not rise over the window, and 0.5 when it rose. The rest of each coin's share is in bills.
- Benchmark: the default, `1/N` buy-and-hold of the two coins.

## The result expected, and what refutes it

Expected: mean gross exposure near 75%, between the parent's 48% and `crypto-dollar-falling-or-trend`'s 82%. A net Sharpe ratio above `1/N`'s and above `crypto-dollar-falling-or-trend`'s +0.93, but below the parent's +1.38. A maximum drawdown smaller than `1/N`'s −88.7%. A mean excess over `1/N` after costs and tax above both earlier members' and above zero.

Refuted if the mean excess over `1/N` after costs and tax is at or below zero, or if the net Sharpe ratio is at or below `1/N`'s. If the mean excess is below the parent's −0.000115, then a half size kept less of the mean than the parent's bills, and the dollar signal does not separate the quarters well enough to pay for a half position.

## The result

The test: `scripts/backtest.py crypto-dollar-rising-half`, on Coinbase Exchange daily bars for `BTC-USD` and `ETH-USD` and FRED's `DTWEXBGS` as known at each bar, from 2015-10-02 to 2026-12-08 (4,086 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay the venue's costs. The returns are before UK tax.

**Correction (2026-12-10, #1422).** Buy and hold now buys ETH-USD when it lists, with an equal share of the book. Before, it held BTC-USD alone. The verdict now reads the quarterly reset of both coins. Its Sharpe ratio is lower than the rule's, but its mean return a period is higher. The mean excess over it after costs and tax is −0.000053 a period, so the label is now candidate. The paragraphs below give the first run's numbers.

**Verdict label: paper trade.** Every required check passed: the look-ahead oracle, the deflated Sharpe ratio (**DSR 1.000** against 0.95, over 3 trials), StepM (it rejects zero alpha at a 10% family-wise error rate), the excess after costs and tax (a mean excess of +0.000133 a period over the benchmark), position (74.4% mean gross exposure) and UK tax. The competitor check (`BTC-USD`) gives +0.000139 a period.

| Metric | Strategy, net | `BTC-USD` buy and hold | 1/N | `crypto-dollar-falling`, net | `crypto-dollar-falling-or-trend`, net |
| --- | --- | --- | --- | --- | --- |
| A year | +88.6% | +60.3% | +58.2% | +82.0% | +50.8% |
| Volatility | 59.5% | 66.8% | | | |
| Sharpe ratio | +1.33 | +1.01 | +0.97 | +1.36 | +0.91 |
| Sortino ratio | +2.03 | +1.50 | | | |
| Max drawdown | −78.1% | −83.8% | −88.7% | −75.7% | −92.3% |
| Mean gross exposure | 74.4% | | | 48.6% | 81.7% |
| Mean excess over the benchmark | +0.000133 | | | −0.000113 | −0.000142 |

The verdict reads `BTC-USD` buy and hold as its benchmark (#1903), because `ETH-USD` lists later. So the mean excess in the table is over `BTC-USD`, not over `1/N`. The net Sharpe ratio, +1.33, is above `1/N`'s +0.97. Costs are small: they take 3% of the Sharpe ratio before costs, and turnover is 0.43% of the book a day.

**The quarters that decided it.** A quarter's return, compounded from the daily records:

| Quarter | This rule | `crypto-dollar-falling` | `crypto-dollar-falling-or-trend` | Benchmark |
| --- | --- | --- | --- | --- |
| 2015-Q4 | +39% | +0% | +0% | +78% |
| 2018-Q1 | −25% | −2% | −49% | −50% |
| 2018-Q3 | −11% | −2% | −50% | +3% |
| 2019-Q3 | −16% | −2% | −30% | −23% |
| 2020-Q2 | +28% | +1% | +66% | +42% |
| 2022-Q2 | −30% | +0% | +4% | −56% |
| 2023-Q4 | +25% | +3% | +4% | +57% |
| 2026-Q3 | +28% | +1% | +1% | +43% |

The half position took about half of each loss that `crypto-dollar-falling-or-trend` took after a peak, and about half of each rally that the parent missed. It gained more in those rallies than it lost in those losses, so its mean excess turned positive. Quarters after the dollar fell, such as 2017-Q4 (+181%) and 2021-Q1 (+132%), are the same in all three members.

**Did the thesis hold?** Yes, on each of its tests. The mean excess after costs and tax is above zero (+0.000133 a period) and above both earlier members' (−0.000113 and −0.000142). The net Sharpe ratio, +1.33, is above `1/N`'s +0.97 and above `crypto-dollar-falling-or-trend`'s +0.91, and just below the parent's +1.36, as expected. The maximum drawdown, −78.1%, is smaller than `1/N`'s −88.7%. The mean gross exposure, 74.4%, is near the 75% expected. The unit has no `source`, so the harness makes no out-of-sample split.

The result is not evidence that the dollar signal is strong. A rule that holds crypto at three quarters of full size on average keeps most of crypto's high mean, and the parent's Sharpe ratio, at 48.6% exposure, is almost the same. The quarterly equal-weight rebalance of two volatile coins can also add return that buy and hold of `BTC-USD` does not get. The harness's excess over an exposure-matched buy and hold is +0.000593 a period, but it does not separate the dollar gate from the rebalance.

**The family.** This is the family's third trial. The reruns over three trials keep both earlier members' verdicts: `crypto-dollar-falling` is a candidate (Sharpe +1.36), and `crypto-dollar-falling-or-trend` is a candidate (Sharpe +0.91).

## What it did without

- **A small sample.** About 45 quarters, so few decisions. A handful of quarters (2017-Q4, 2021-Q1, 2015-Q4, 2023-Q4) carry much of the mean.
- **Survivors.** Both coins are survivors.
- **Estimated spreads.** Spreads are estimated from each bar's range. Quoted spreads are listed under `wanted`.
- **No test of the half size.** The half was fixed before the test, as the midpoint between bills and full size, and was not swept. Another size is another trial in this family.
- **No source for the rule.** No paper tests a dollar-scaled crypto position.

## Literature issues opened

None. Avdjiev, Du, Koch and Shin (2019) is issue #1604.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0122 a period, and its mean excess is -0.000068 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".

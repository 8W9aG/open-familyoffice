# Crypto 90-day momentum on BTC and ETH, smoothed over four weeks, half the book a coin

Draw `draw-1204052222`: a revise draw for `crypto-momentum-90d-capped` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, with `crypto-momentum`, `crypto-momentum-90d`, `crypto-momentum-180d`, `bitcoin-momentum-180d` and `crypto-momentum-90d-capped`, which stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Smoothing the 90-day return over four weeks cuts the flips of `crypto-momentum-90d-capped`, so its Sharpe ratio after costs rises.
- **Rule:** At the start of each ISO week, hold each of BTC-USD and ETH-USD at 50% while the 28-day mean of its 90-day return is above zero, else bills.
- **Result:** Sharpe +1.03 against 1/N's +1.00 from 2015 to 2026 on Coinbase's prices, with a drawdown of 74% against 89%; rejected.

## What failed in `crypto-momentum-90d-capped`

It holds each of BTC-USD and ETH-USD at 50% of the book while the coin's 90-day return is above zero, and bills otherwise. It is a candidate: Sharpe +1.01 against 1/N's +1.00, with a drawdown of 67% against 89%. But three things failed or warned:

- **Costs.** The `trading speed` warning says the costs take 92% of the Sharpe ratio before costs. Its turnover is 1.61% a period, and the costs are far above Carver's ceiling.
- **Excess and StepM.** Its mean excess over the benchmark after costs and tax is below zero, and StepM doesn't reject zero alpha.
- **After the source.** From 2022 to 2026 its Sharpe ratio was +0.01, against 1/N's +0.31.

Its write-up names the cause that it left: a coin near a 90-day return of zero can flip each week. The raw 90-day return is noisy at the threshold. Each week it adds seven new daily returns and drops the seven from 90 days ago, so a large move that leaves the window can flip the signal although the price this week did nothing. Each flip trades half the book.

## The claim

Replace the raw 90-day return with its mean over the last 28 daily bars (four weeks). A coin holds its half of the book while that smoothed signal is above zero. The smoothed signal changes sign less often, so the rule flips fewer times, its turnover and costs fall, and its Sharpe ratio after costs rises above `crypto-momentum-90d-capped`'s +1.01.

## The mechanism

The signal is still crypto's time-series momentum: returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). Who loses to it is as before: holders through long crypto bear markets.

The change is in the filter. A time-series momentum signal and a moving-average signal are each a weighted sum of past returns (Levine and Pedersen 2016). The raw 90-day return gives each of the last 90 days the same weight and then drops a day at once. The mean of the 90-day return over 28 bars gives the most recent and the oldest days a lower weight: the weight rises over the first 28 days, is flat to day 90, and falls to zero by day 117. So a day's return enters and leaves the signal over four weeks, not in one step. That removes the drop-off flips. The cost is lag: the smoothed signal turns about two weeks later than the raw one, so it gives up some return at each real turn.

## The sources

- Liu and Tsyvinski (2021), *Risks and returns of cryptocurrency*, *The Review of Financial Studies* 34(6), 2689–2727, as the family cites it. #1158 holds its review. Its sample end is not stated in the parts read, so the spec gives only the year it was published, as `crypto-momentum-90d-capped`'s does.
- Levine and Pedersen (2016), *Which trend is your friend?*, *Financial Analysts Journal* 72(3), for trend signals as weighted sums of past returns. Only AQR's abstract page was read (posted 30 May 2016). It says the paper unifies "time series momentum, moving-average crossovers, and other popular filters" in one framework. The weighted-sum reading is mine, from that framing, and #1901 asks for a review of the full text.
- Moskowitz, Ooi and Pedersen (2012), *Time series momentum*, reviewed in `docs/literature/time-series-momentum.md`, for sizing each asset on its own signal.
- Carver (2015), *Systematic Trading*, reviewed in `docs/literature/systematic-trading-carver.md`, for the ceiling on costs.
- `crypto-momentum-90d-capped`'s run and write-up.

## The exact rule

`crypto-momentum-90d-capped`'s rule with the condition smoothed.

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange.
- Horizon: weekly, at the start of each ISO week.
- Parameters: `lookback: 90`, `smooth: 28`, `zero: 0`, `cap: 0.5`.
- Condition: `mean(return(price, lookback), smooth) > zero`.
- Sizing: `weights: equal`, `side: long`, `cap: 0.5`. Both coins qualify: 50% each. One coin qualifies: 50% in it and 50% in bills. None: 100% bills.
- Benchmark: 1/N of BTC-USD and ETH-USD, bought and held.
- `family: crypto-momentum`.

## The result expected, and what refutes it

Expected: turnover under `crypto-momentum-90d-capped`'s 1.61% a period, lower costs, and a Sharpe ratio after costs above its +1.01. The drawdown should stay near its 67%, since the cap is the same.

Refuted if the Sharpe ratio after costs is not above +1.01, or if turnover doesn't fall below 1.61%. The weekly trades back to 50% each, as prices drift, are not changed by this rule, so the turnover can't fall to zero. The DSR now counts six trials in the family, so a pass of the DSR is a higher bar than for `crypto-momentum-90d-capped`. Beating 1/N on return is not expected.

## The result

The test: `scripts/backtest.py crypto-momentum-90d-smoothed`, on Coinbase Exchange's daily BTC-USD and ETH-USD bars from 2015-11-17 to 2026-12-03 (4,035 periods). It starts four weeks after `crypto-momentum-90d-capped`, since the smoothed signal needs 117 bars. Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax.

**Verdict label: rejected.** The look-ahead oracle, position, tax, survivorship and regulated venues passed. The deflated Sharpe ratio failed: DSR 0.940 against 0.95, over the family's 6 trials. StepM failed: it doesn't reject zero alpha at a family-wise error of 10%. Excess after costs and tax failed: −0.000429 a period against the benchmark.

| Metric | This rule (smoothed) | `crypto-momentum-90d-capped` | `crypto-momentum-180d` | The harness's benchmark | 1/N, held |
| --- | --- | --- | --- | --- | --- |
| A year | +51.8% | +52.7% | +63.1% | +58.0% | +56.0% |
| Volatility | 56.5% | 54.2% | 62.8% | 66.6% | — |
| Sharpe ratio | +0.98 | +1.01 | +1.06 | +0.99 | +0.98 |
| Max drawdown | −73.4% | −66.9% | −86.0% | −83.8% | −88.7% |
| Turnover a period | 1.07% | 1.61% | 1.66% | — | — |
| Mean gross exposure | 56.6% | 55.4% | 72.6% | 100% | 100% |
| DSR | 0.940 | 0.957 | 0.960 | — | — |

The benchmark and 1/N columns are over this rule's span. The other units' numbers are from their reruns in this PR, on the same data.

**Did the thesis hold? No.** The smoothing did the first part: turnover fell by a third, from 1.61% to 1.07% a period, and the harness's total of costs fell from 76.0 to 59.5. But the Sharpe ratio after costs fell from +1.01 to +0.98, under the bar of +1.01 that the thesis set, and the drawdown deepened from 67% to 73%. The costs still take 90% of the Sharpe ratio before costs, by the `trading speed` warning, against 92% for the capped rule. So the lag cost about what the smoothing saved: the signal turns about two weeks late at each real turn, and that gave up as much return as the fewer flips saved in costs.

**After the source.** The edge did not hold after Liu and Tsyvinski's publication. From 2022 to 2026 (1,798 periods), the Sharpe ratio was −0.14 against the benchmark's +0.31, worse than the capped rule's +0.01. Before it, +1.58 against +1.43. So the smoothing helped only in the years of long trends before 2022, and hurt in the choppier years after.

## Its family's trials (2026-12-04, #1256)

This trial makes the family of `crypto-momentum` six trials. The rerun of the five earlier members counts 6 trials. No verdict changes: `crypto-momentum-180d` (DSR 0.960) and `crypto-momentum-90d-capped` (0.958 to 0.957) stay candidates, and `crypto-momentum`, `crypto-momentum-90d` and `bitcoin-momentum-180d` stay rejected.

## What it did without

- **A cross-section of coins with dead coins in it (#663).** The rule holds two survivor coins, so holding them is a hard benchmark to beat on return.
- **A cost model for a crypto exchange.** The harness's spread estimate from daily high-low ranges is wide on volatile crypto bars, so the costs may be overstated. With costs at 90% of the Sharpe ratio before costs, the family's ranking rests on this estimate.
- **A buffer with state.** A band that enters above one level and leaves below a lower one cuts flips without the lag of a smoothed signal. The grammar has no state, so it can't say this rule. #1429 asks for signal-scaled sizing and a buffer.
- **Drift trades.** Each week the rule trades each coin back to 50%. A rule that trades only when a weight drifts past a band would cut those trades too.

## Literature issues opened

- #1901: Levine and Pedersen (2016), *Which trend is your friend?*. Only its abstract was read.

#1158 holds the review of Liu and Tsyvinski (2021). Moskowitz, Ooi and Pedersen (2012) and Carver (2015) are reviewed in `docs/literature/`.

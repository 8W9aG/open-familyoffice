# Bitcoin 180-day time-series momentum, rebalanced weekly

Draw `draw-1202082149`: a revise draw for `crypto-momentum-180d` (weekly, crypto), in the `crypto-momentum` family. `crypto-momentum-180d` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin's 180-day trend continues, and holding BTC-USD alone costs less to trade than holding BTC-USD and ETH-USD.
- **Rule:** Each week, hold BTC-USD while its return over the last 180 daily bars is above zero, else bills.
- **Result:** Sharpe +0.98 against BTC-USD's +0.99 from 2016 to 2026 on Coinbase's prices, with a drawdown of 72% against 84%; rejected.

## What failed in `crypto-momentum-180d`

It held BTC-USD and ETH-USD each week where the coin's 180-day return was above zero, in equal shares, and bills otherwise. It is a candidate: a net Sharpe ratio of 0.98, above 1/N's 0.94, and a DSR of 0.997 over its family's 3 trials. But costs took 79% of its Sharpe ratio before costs, more than the 90-day rule's 67%, though its turnover fell from 2.23% to 1.38% a rebalance. Its write-up left that unexplained.

## The claim

The costs come mostly from rebalancing, not from the trend flipping. With both coins held, the rule trades them back to equal shares every week as their prices drift apart, and on these coins' spreads that costs as much as the signal earns. Holding BTC-USD alone, on the same signal, removes that rebalancing. Its trades are then only the trend's entries and exits, so costs fall well under the 79% share, and the net Sharpe ratio stays near 0.98.

## The mechanism

As in `crypto-momentum-180d`: crypto returns continue over months, from attention, adoption and leverage cycles (Liu and Tsyvinski 2021). The cost claim is mechanical: a book of one asset held at a full share has no weights to restore between signal changes.

## The sources

- Liu and Tsyvinski (2021), as `crypto-momentum-180d` cites it. #1158 holds its review.
- `crypto-momentum-180d`'s run.

## The exact rule

`crypto-momentum-180d`'s rule with one change: the ticker is BTC-USD alone, not BTC-USD and ETH-USD. Each ISO week, hold BTC-USD while its return over the last 180 daily bars is above zero, and bills otherwise. `family: crypto-momentum`. Benchmark: BTC-USD bought and held, the default for one ticker.

Dropping ETH also changes what the book can earn. ETH-USD's rise from 2016 is no longer in it. So the return can fall for that reason alone, which is why the thesis is judged on costs and the Sharpe ratio.

## The result expected, and what refutes it

Expected: costs well under 79% of the Sharpe ratio, ideally under a third, and a net Sharpe ratio of at least 0.9.

Refuted if costs still take more than half of the Sharpe ratio, or the net Sharpe ratio is below 0.9, or the deflated Sharpe ratio, over its family's trials, is below the harness's level.

## The result

The test: `scripts/backtest.py bitcoin-momentum-180d`, on Yahoo's daily BTC-USD from 2014-09-18 to 2026-12-02 (4,458 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.997 against the level 0.95, over its family's 4 trials (#1217). StepM doesn't reject a zero alpha, and the mean excess over BTC-USD held is −0.000333 a period.

| Metric | This revision, net | `crypto-momentum-180d`, net | BTC-USD bought and held |
| --- | --- | --- | --- |
| A year | +49.0% | +49.5% | +49.1% |
| Volatility | 52.8% | 59.3% | 65.8% |
| Sharpe ratio | +1.02 | +0.98 | +0.94 |
| Max drawdown | −69.6% | −87.7% | −83.4% |
| Turnover a rebalance | 0.67% | 1.38% | |
| Costs' share of the Sharpe ratio | 57% | 79% | |

Mean gross exposure was 62.0%. Costs came to 8.8 times the starting capital over the run, as a sum in currency on a book that grew 130-fold.

**The thesis held in part and fails its own test.** It claimed the costs came mostly from rebalancing two coins. Holding one coin halved the turnover and cut costs' share of the Sharpe ratio from 79% to 57%, and the net Sharpe ratio rose to 1.02, with a drawdown 18 points smaller. So the rebalancing was a large part of the cost, as claimed. But the thesis named costs above half the Sharpe ratio as a refutation, and 57% is above it, so by its own test it is refuted. What makes up the rest, the entries and exits on BTC-USD's range-estimated spread (#1175), wasn't split out.

## What it did without

- **ETH-USD.** Dropping it removes the rebalancing and ETH's own return.
- **A crypto cost model and quoted spreads.** BTC-USD's spread is range-estimated (#1175). Whether crypto fills share FX's per-share fee problem (#1189) wasn't checked.
- **A cross-section with dead coins.** One surviving coin (#663).

## Literature issues opened

None new. #1158 holds the review of Liu and Tsyvinski (2021).

**2026-12-03 (#1701):** BTC-USD now takes their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-01-19, not 2015-03-24. The Sharpe ratio went from +0.96 to +0.98. The verdict changed from candidate to rejected: the deflated Sharpe ratio went from 0.964 to 0.946, against the level of 0.95.

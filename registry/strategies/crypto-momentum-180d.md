# Crypto 180-day time-series momentum on BTC and ETH, rebalanced weekly

Draw `draw-1202050025`: a revise draw for `crypto-momentum-90d` (weekly, crypto). It is a new trial in the same family as `crypto-momentum` and `crypto-momentum-90d`, which stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** A coin that rose over the last 180 days keeps rising, so a slower momentum rule beats `crypto-momentum-90d`.
- **Rule:** At the start of each ISO week, hold each of BTC-USD and ETH-USD in equal shares while its 180-day return is above zero, else bills.
- **Result:** Sharpe +1.06 against 1/N's +0.99 from 2016 to 2026 on Coinbase's prices, with a drawdown of 86% against 84%, under decision rule version 6 (#1562); rejected.

## What failed in `crypto-momentum-90d`

It held BTC-USD and ETH-USD each week where the coin's 90-day return was above zero, and bills otherwise. It was a candidate (DSR 0.993 over 1 trial), but:

- **Costs still took 67% of its Sharpe ratio** before costs, over the limit of a third.
- **Its net Sharpe ratio, 0.71, trailed 1/N's 0.94**, and the excess over 1/N was negative.
- **Its own slice table shows why:** coin-weeks with a negative 90-day return still earned +0.66% a week on average before costs, with a t-statistic of 1.39. Stepping out after a 90-day dip skipped weeks that paid.

## The claim

A 180-day lookback flips less often and stays in through dips shorter than half a year. So it pays less in costs, under a third of the Sharpe ratio, and keeps more of the coins' up-weeks, lifting the net Sharpe ratio above `crypto-momentum-90d`'s 0.71.

## The mechanism

As in `crypto-momentum-90d`: crypto returns continue over weeks to months, through attention, slow adoption and leverage cycles (Liu and Tsyvinski 2021). A longer lookback reads the slower of those cycles. It exits only on falls that last, such as 2018 and 2022, and holds through the sharp but brief drops inside bull markets. The ones who lose to it are the holders through long bear markets.

## The sources

- Liu and Tsyvinski (2021), *The Review of Financial Studies* 34(6), 2689–2727, as `crypto-momentum-90d` cites it. #1158 holds its review.
- Liu, Tsyvinski and Wu (2022), reviewed in `docs/literature/crypto-risk-factors.md`.
- `crypto-momentum-90d`'s run and its slice table.

## The exact rule

`crypto-momentum-90d`'s rule with one value changed: `lookback: 180` in place of 90. At the start of each ISO week, hold BTC-USD and ETH-USD where the coin's return over the last 180 daily bars is above zero, in equal shares, and bills otherwise. Benchmark: 1/N of the two. The rule's shape is unchanged, so it is a trial in the same family. The ledger keys trials by unit id, so its DSR will count 1 trial, not the family's 3 (#1217).

## The result expected, and what refutes it

Expected: lower turnover than the 90-day rule's 2.23% a rebalance, costs at or under a third of the Sharpe ratio, and a net Sharpe ratio above 0.71.

Refuted if costs still take more than a third of the Sharpe ratio, or the net Sharpe ratio is at or below 0.71, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py crypto-momentum-180d`, on Yahoo's daily BTC-USD and ETH-USD from 2014-09-18 to 2026-12-02 (4,458 periods), with idle cash at the three-month bill rate and UK tax.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/crypto-momentum-180d.json`) has a DSR of 0.936, against 0.950 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, but over 1 trial, not the family's 3 (#1217). StepM doesn't reject a zero alpha, and the mean excess over 1/N after costs and tax is −0.000215 a period.

| Metric | This revision, net | `crypto-momentum-90d`, net | 1/N of the two, held |
| --- | --- | --- | --- |
| Total | +13,411.6% | +1,751.1% | +13,036.3% |
| A year | +49.5% | +27.0% | +49.1% |
| Volatility | 59.3% | 58.0% | 65.8% |
| Sharpe ratio | +0.98 | +0.71 | +0.94 |
| Max drawdown | −87.7% | −80.6% | −83.4% |
| Turnover a rebalance | 1.38% | 2.23% | |
| Costs' share of the Sharpe ratio | 79% | 67% | |

Mean gross exposure was 67.8%.

**The thesis held on return and failed on costs.** It named costs over a third of the Sharpe ratio as a refutation, and they take 79%, more than the 90-day rule's 67%, though turnover fell by about 40%. So by its own test the thesis is refuted. But the rest of the claim held: the net Sharpe ratio rose from 0.71 to 0.98, above 1/N's 0.94, and the yearly return matched 1/N's with less volatility. The mean excess over 1/N per period is still negative, while the compounded return is higher, because the rule's lower volatility loses less to compounding. Its drawdown was deeper than the 90-day rule's, at −87.7%.

**The costs are likely overstated.** BTC-USD and ETH-USD have no quoted spread in the registry, so their spreads come from the range estimator, which #1175 found measures volatility, not the spread, and #1189 found the harness charges crypto fills on the stock venue. Why costs' share of the Sharpe ratio rose while turnover fell wasn't measured.

## What it did without

- **The family's trial count.** The DSR counts 1 trial, not the 3 in its family (#1217).
- **A crypto cost model and quoted spreads.** See #1175 and #1189.
- **A cross-section with dead coins.** Two surviving coins (#663).

## Literature issues opened

None new. #1158 holds the review of Liu and Tsyvinski (2021).

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2016-01-19, not 2015-03-24. The Sharpe ratio went from +0.88 to +1.06. The verdict changed from rejected to candidate: the deflated Sharpe ratio went from 0.936 to 0.965, against the level of 0.95.

**2026-12-09 (draw-1209162107):** `crypto-momentum-cross-section-3w` makes 10 trials in the family. Over 10 trials the deflated Sharpe ratio falls from 0.954 to 0.893, under the level of 0.95, so the verdict changed from candidate to rejected. The new trial's Sharpe ratio, +0.10, is far below the others, so it widens the spread of the family's Sharpe ratios, and the DSR's bar rises with that spread. The rule, the data and the Sharpe ratio, +1.06, are unchanged.

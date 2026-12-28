# The same four asset classes, each sized from its own past risk, with idle capital in bills

Draw `draw-1228103302`: a revise draw for a weekly portfolio in the equities market. It drew `inverse-volatility-four-assets`. This unit is a new trial in that unit's family, which starts at `inverse-volatility`. A portfolio spec has no `family` field, so the description names the family. The old units and their results stay published. This thesis was written before any test of this unit.

## In brief

- **Claim:** Fixed shares of the risk, with idle capital in bills, beat the parent's inverse-volatility weights on the same four sleeves.
- **Rule:** Hold each sleeve at 2.5% a year over its volatility so far, and keep what it doesn't use in bills.
- **Result:** +6.13% a year against bills' +2.57% from 1993 to 2026, with Sharpe +0.84 and a drawdown of 7.7%; candidate.

## What failed in the parent

`inverse-volatility-four-assets` is a candidate, but its claim was refuted. Its Sharpe ratio over bills is +0.54, its maximum drawdown is 42%, and an equal mix of the same four sleeves did better. Its write-up gives the main reason:

- **An idle sleeve's capital went to the other sleeves.** The parent gives a sleeve in cash a weight of 0, and scales the rest up to 100% of the capital. `volatility-managed-spy` always holds some SPY. So it had 68% of the weight and about 75% of the risk.
- **Before 2004, SPY was the whole portfolio.** The other three sleeves had no data yet, so SPY took all of the capital through the fall of 2000 to 2002.

The write-up ends with a proposal: keep each inactive sleeve's share in cash. This unit tests it.

## The claim

If each sleeve has a fixed share of the risk, and its unused capital stays in bills, the same four sleeves have a higher Sharpe ratio over bills and a much smaller drawdown than the parent.

## The mechanism

- **A signal to hold cash is information.** `hyg-lending-standards`, `gold-real-yield` and `crypto-momentum-180d` go to bills when their own rule expects a poor return. The parent turned each exit into a larger SPY position, which no signal asked for. Here an exit lowers the portfolio's risk.
- **Volatility persists, and past returns say little about later returns.** So a size from past volatility gives each source about the same say in the result, with no forecast of returns. With sleeves that move little together, equal risk is close to the best mix when their Sharpe ratios are close (Maillard, Roncalli and Teïletche, 2010).
- **The volatility reads the whole past, not 60 bars.** The parent's 60-bar volatility falls to near zero after a sleeve sits in cash, so its weight was large just after it came back. The volatility so far, with the cash days in it, doesn't jump like that.

Who loses: holders of credit through a tightening of bank lending, holders of gold through a rise of the real yield, buyers of coins in a downtrend, and investors who hold a full equity position through volatile months.

**The weak point.** The portfolio holds much less than 100% of the capital, so its return a year is low. It is a claim about return for risk, not about return.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`. The review read the working paper of May 2009, whose data end in 2008. Its best case for equal risk rests on 2008, by the authors' own account.
- Harvey and others (2018), reviewed in `docs/literature/impact-of-volatility-targeting.md`: scaling to a constant volatility cuts the left tail in each asset class. It raises the Sharpe ratio only for equities and credit.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for the equal mix as the rival to beat.

No source tests this mix. A portfolio spec has no `source` field, so the harness gives no split at a source's date.

**The choice carries hindsight.** I read the records of the four sleeves and of the parent first. I knew that the equal mix of these sleeves had a Sharpe ratio of +0.76, against +0.45 for the parent in the same run. An equal mix also leaves idle capital in bills. So I expect a gain over the parent, and that gain alone is weak evidence. The spec sets `chosen_by_results`, so the portfolio can't earn "paper trade" until later returns pass on their own. Its `search` states five trials: `inverse-volatility`, the parent, the parent's equal mix, `futures-weekly-three-sources-invvol` and this unit.

## What the dependency graph says

Of the five tickers, only `GLD` has a research report (`docs/tickers/GLD.md`, data through 2026-12-10). Its section 4 says that the latest build has no usable edge into `GLD`. The portfolio rests on no edge of the graph.

## The exact rule

- **Sleeves, unchanged:** `hyg-lending-standards` (HYG, quarterly), `volatility-managed-spy` (SPY, monthly), `gold-real-yield` (GLD, weekly) and `crypto-momentum-180d` (BTC-USD and ETH-USD, weekly).
- **Weighting:** `shared_pool`, with a budget of 100% of the capital.
- **Size:** each sleeve has a target volatility of 2.5% a year. Its size is 2.5% over the volatility of its daily returns over the bills so far, from its first position to the day before. Four sleeves that don't move together then give a portfolio volatility of 5% a year. I set the number from that sum, and tried no other.
- **Warm-up:** 365 days after a sleeve's first position. Its share is in bills until then.
- **Band:** a new size takes effect only when it is more than 5% from the size in use. The pool pays the cost of each change.
- **Pro rata:** when the sleeves ask for more than 100% together, each new request is scaled down.
- **Benchmark:** three-month bills, the harness's benchmark for a pool. The parent's benchmark was its own tickers bought and held, so the two verdicts don't compare. The Sharpe ratios over bills do.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills of about +0.7 for the full run, a volatility of 3% to 5% a year and a maximum drawdown under 12%.

I compare it with the parent on the days that both records share. I also compare it with an equal mix of the same four sleeves, made from the record's member series with no costs of its own. That second comparison starts on 2017-02-01, when all four sleeves have a size.

Refuted if one of these is true:

- The Sharpe ratio over bills is at or below the parent's on the shared days.
- The Sharpe ratio over bills is at or below the equal mix's from 2017-02-01.
- The maximum drawdown is more than 15%, three times the target volatility.
- One sleeve gives more than half of the portfolio's variance from 2017-02-01.
- The deflated Sharpe ratio is below the harness's level.

## The result

The harness says **candidate**. The run covers 1993-04-02 to 2026-12-27, 12,487 periods. It was the only run. All figures here are net of costs and before UK tax, with dividends net of the tax withheld at source. Sharpe ratios are over bills.

| Metric | This unit | Bills |
| --- | --- | --- |
| A year | +6.13% | +2.57% |
| Volatility | 4.1% | 0.2% |
| Sharpe ratio | +0.84 | |
| Maximum drawdown | 7.7% | 0.0% |

None of the five refutations is true, but the second one is a tie. The comparisons use daily returns, so the Sharpe ratio for the full run is a little below the record's:

| Test | Limit | Result |
| --- | --- | --- |
| Sharpe ratio, on the 9,724 days shared with the parent | above the parent's +0.53 | +0.82 |
| Sharpe ratio, from 2017-02-01 | above the equal mix's +1.118 | +1.124 |
| Maximum drawdown | at most 15% | 7.7% |
| Largest share of the variance, from 2017-02-01 | at most half | 36%, `volatility-managed-spy` |
| Deflated Sharpe ratio | at least 0.95 | 1.000, over 5 trials |

**Why it isn't "paper trade".** One check fails: no period ends after the day when I chose the sleeves by their results. Each other check that decides the verdict passes. The benchmark here is bills, and the parent's was its own tickers bought and held. So this verdict is not a better one than the parent's.

## Did the thesis hold?

**Against the parent, yes.** The gap in the Sharpe ratio is about 0.29. I drew 4,000 bootstrap samples of the paired daily returns, in blocks of 63 days. The 95% interval of the gap is +0.08 to +0.50. The interval doesn't correct for what I knew before the test: that an equal mix with idle cash had beaten the parent.

**Against the equal mix, it is a tie.** The lead of 0.006 is far inside the noise: the 95% interval is −0.35 to +0.36. The sign itself isn't stable. Without the 12 days of this record that the parent's record doesn't have, the Sharpe ratio is +1.11 against +1.12. The equal mix also pays no costs for its own rebalancing, which this unit does. So this test doesn't show that sizes from past risk are better than equal weights. It supports keeping idle capital in bills, which both of them do.

| Days shared with the parent | This unit | Parent | Equal mix, no costs |
| --- | --- | --- | --- |
| Full run | +0.82 | +0.53 | +0.80 |
| To 2004-11-22, SPY alone | +0.46 | +0.35 | +0.36 |
| 2004-11-23 to 2017-01-31 | +0.83 | +0.54 | +0.95 |
| From 2017-02-01, all four sized | +1.11 | +0.79 | +1.12 |
| of which to November 2021 | +1.44 | +1.18 | +1.57 |
| of which from December 2021 | +0.75 | +0.45 | +0.46 |

I chose the split at December 2021 after the test.

## What changed in the portfolio

- **SPY no longer sets the risk alone.** Rebuilt from the sleeves' daily returns, `volatility-managed-spy` gives 36% of the variance from February 2017, crypto 26%, gold 19% and high-yield bonds 19%. The parent's SPY sleeve had about 75% over its full run. In the equal mix, crypto has 87% of the variance from 2017.
- **The drawdown fell from 42% to 7.7%, mostly because the portfolio is smaller.** Its volatility is 4.1%, against the parent's 11.8%. The parent's drawdown is 3.5 times its volatility, and this unit's is 1.9 times. So the fall is more than the smaller size alone gives. The worst loss is from February to April 2020.
- **The return is lower.** On the shared days it earned 6.1% a year, against the parent's 8.4%. On average, 37% of the capital was invested.
- **The pool never had to scale its sleeves down.** The requests never summed to more than 100%.
- **The high-yield sleeve earned little lately.** From 2017 its Sharpe ratio alone is +0.17, and it gave 5% of the return for 19% of the risk. Dropping it now would be a choice made from this result.

## What it did without

- **A second sleeve before 2005.** `GLD` starts in 2004, `HYG` in 2007 and the coins in 2015. So until November 2005 the pool holds only its SPY sleeve, at about a fifth to a quarter of its size.
- **A paper trade.** A pool with `risks` can't be `live` yet, because the paper records are too short to size from.

## Datasets that would make it better

The spec's `wanted` names the ICE BofA US High Yield total return index, from 1986. It would give the pool a second sleeve through the fall of 2000 to 2002.

## Literature issues opened

None. Each source is reviewed in `docs/literature/`.

# Gold held while it moves against stocks

## In brief

- **Claim:** Gold earns more after spells in which it moved against US stocks than after spells in which it moved with them.
- **Rule:** Hold GLD when it and SPY moved in opposite directions on most of the last 60 days, else bills.
- **Result:** Sharpe +0.02 against GLD's +0.50 from 2004 to 2026, with a drawdown of 47% against 46%; rejected.

## The claim

Gold earns more in the days after a spell in which it moved against US stocks than in the days after a spell in which it moved with them. So holding `GLD` only when gold and `SPY` moved in opposite directions on more than half of the last 60 trading days, and holding three-month Treasury bills otherwise, earns a higher Sharpe ratio than holding `GLD` all the time.

## Why this revision

The family `gold-vix-safe-haven` has five trials, and all five are rejected. `gold-out-after-stock-crash` is the trial revised here. Its write-up names what failed:

- **Equity stress does not time gold, at any size of stress tested.** In the 15 days after a fall of 3% or more in `SPY`, `GLD` averaged +5.83 bps a day, against +4.17 bps on other days. The earlier trials found the same for VIX spikes and for trailing z-score shocks. The family has tried buying gold after stress, selling it after stress, and rotating out of stocks into it.
- **Its write-up says that a sixth trial on this sample needs a new mechanism, not a new trigger.**

So this revision drops the stress trigger. Baur and Lucey (2010) define two roles for gold. Gold is a *hedge* when it is uncorrelated or negatively correlated with stocks on average, and a *safe haven* when it is so in extreme falls. The five earlier trials all tested the safe-haven role, through a stress event. This trial tests the hedge role, through gold's own recent co-movement with stocks, and asks whether gold earns more when it acts as a hedge than when it acts as a risk asset.

The hindsight in this choice must be stated. It is chosen after the five earlier trials, and with general knowledge of some years: in 2013 gold fell by about a quarter while stocks rose, and in 2022 both fell. So this is a sixth trial of the family, and the deflated Sharpe ratio counts all six.

## The mechanism

Gold has two kinds of buyer. Hedgers hold it against stocks and against the currency. Their demand rises when stocks are weak, so the price moves against stocks. Speculators and leveraged funds hold it as one more risk asset, financed with borrowed money. Their demand rises and falls with risk appetite, so the price moves with stocks. When gold moves with stocks, the marginal holder is the speculator, and gold is exposed to the same deleveraging that hits stocks: margin calls force joint sales, as in March 2020. When gold moves against stocks, the marginal holder is the hedger, whose demand is slow to reverse. So gold's return should be higher, or its risk lower, after spells of opposite moves. Those who lose to the rule are the leveraged holders of gold who sell it in a joint deleveraging, and the buyers who buy it from them during a co-movement spell.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. The working paper, IIIS Discussion Paper No. 198 (December 2006), was read for `gold-out-after-stock-shock`. That write-up quotes it: its sample runs from 1995-11-30 to 2005-11-30. The definitions of a hedge (uncorrelated or negatively correlated with stocks on average) and of a safe haven (so in extreme falls) are the paper's. The sample end is 2005-11-30, the working paper's. The publication date used is 2010. No web source was read for this trial: it is an unattended run.
- The rule that uses the hedge role as a timing signal is this thesis's own. The paper does not test it.
- The window of 60 trading days (about three months) and the bar of one half are this thesis's own choices, not tuned. One half is the bar at which gold moved with stocks as often as against them. The grammar has no correlation operator, so the share of days with returns of the same sign stands in for the correlation. Both are zero for independent returns with a median of zero.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. So the thesis uses no graph edge. The same report gives `GLD`'s correlation with `SPY` as 0.075, with a beta of 0.07. So over the whole sample gold was close to a hedge in Baur and Lucey's sense, and the rule turns on the spells in which it departed from that.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), which is held, and `SPY` (SPDR S&P 500), which is only read. A when-clause that is true only on `GLD` (its price over `GLD`'s price is exactly 1) keeps `SPY` out of the book, as in the trial that it revises.
- Horizon: `daily`.
- Parameters: `one: 1`, `zero: 0`, `window: 60`, `half: 0.5`.
- Same-sign day: both one-day returns are above zero, or both are below zero: `(return(price, one) > $zero and return(ticker(SPY), one) > $zero) or (return(price, one) < $zero and return(ticker(SPY), one) < $zero)`. A day with a zero return in either is not a same-sign day.
- Condition (`when`): the ticker is `GLD`, and the share of same-sign days in the last 60 days is below one half: `mean(same-sign day, window) < $half`.
- Sizing: `weights: equal`, `side: long`. That is 100% `GLD` when the condition holds, and 100% three-month Treasury bills otherwise.
- Timing: the rule acts on day d with the closes up to day d − 1, and fills at day d's close.
- Benchmark: `GLD` bought and held.
- `family: gold-vix-safe-haven`, and `source` with `sample_end: 2005-11-30` and `published: 2010`.

## The result expected, and what refutes it

Expected: the correlation of 0.075 puts the share of same-sign days near 52% on average, so the rule holds gold on somewhat less than half of the days. `GLD`'s mean daily return on the days that the rule holds it is above its mean on the other days, and its volatility there is no higher. So the net Sharpe ratio is above `GLD`'s, with a smaller drawdown.

Refuted if the net Sharpe ratio is below `GLD` bought and held, if the deflated Sharpe ratio fails the 0.95 level over the family's six trials, or if the mean excess return over `GLD` after costs and tax is at or below zero. The edge is refuted after the source if the mean excess over `GLD` after 2005-11-30 is at or below zero. It is refuted at its root if `GLD`'s mean daily return on the days that the rule holds it is not above its mean on the days that the rule is in bills. A rule out of gold on half of the days gives up about half of gold's long rise from 2005 to 2026, so the Sharpe ratio can beat buy and hold only if the root split is large. The root comparison is the more informative result.

## The result

The test: `scripts/backtest.py gold-held-while-hedging-stocks`, on Yahoo Finance daily `GLD` and `SPY` bars from 2004-11-22 to 2026-12-17 (5,553 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax. Then `--family` reran the five earlier trials, so that each record counts the family's six trials. All five stay rejected, and their Sharpe ratios do not change.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.118 against the level 0.95, over 6 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` bought and held after costs and tax is −0.000111 a period, matched for exposure.

| Metric | This trial, net | `gold-out-after-stock-crash`, net | Buy and hold (`GLD`) |
| --- | --- | --- | --- |
| Total | +37.9% | +392.9% | +657.4% |
| A year | +1.5% | +7.5% | +9.6% |
| Volatility | 11.3% | 16.1% | 18.4% |
| Sharpe ratio | +0.02 | +0.43 | +0.50 |
| Max drawdown | −47.5% | −43.7% | −45.6% |

The rule held gold on 40.7% of days, in 68 spells. Turnover was 2.4% a rebalance, and costs, summed over the run as a share of capital, were 25.6%.

**The root claim is refuted, with the wrong sign.** On the 2,262 days that the rule held gold, `GLD` averaged +1.87 bps a day (standard deviation 111.3 bps, t = +0.80, hit rate 52.2%). On the 3,231 days that it held bills, `GLD` averaged +6.26 bps a day (standard deviation 119.4 bps, t = +2.98, hit rate 53.9%). So gold earned more, not less, after the spells in which it moved with stocks. The difference has t ≈ −1.4, so it is not significant. But the harness's exposure null puts the rule at the 1.1th percentile of random timings that hold gold as often. Gold's volatility was about the same in the two states, so the rule did not buy lower risk either.

**Where it lost.** The rule was in bills through most of gold's long rises, because in those years gold rose with stocks: 2006 to 2009 (it held gold on 3% to 14% of days in 2006, 2007 and 2009, while gold rose 18% to 28% in its days out), and 2024 to 2026 (gold rose 27.9% and 43.4% in its days out in 2024 and 2025). It held gold through 2014 and 2015, when stocks rose and gold fell, and through most of 2013 (−18.9% in its days in). It did well in 2016, 2017, 2018 and 2021, when gold moved against stocks and rose, but those gains were small next to the rises that it missed.

**After the source.** Over the 5,294 periods after the sample end, 2005-11-30, the Sharpe ratio was +0.17 against `GLD`'s +0.60, and the mean excess was −0.036% a period. The 259 periods before it gave +0.74 against +0.78. The edge was absent after the source.

**The thesis did not hold.** Each refutation holds: the net Sharpe ratio is far below `GLD`'s, the deflated Sharpe ratio fails, the mean excess over `GLD` is below zero, and gold earned less, not more, on the days that the rule held it. The mechanism had the sign wrong for 2005 to 2026. Gold's largest gains came when it rose with stocks, in spells of a weak dollar and easy money, which lift both. A spell of opposite moves was more often one in which stocks rose and gold fell than one in which gold rose as a hedge. The exposure null hints that the opposite rule, gold only after spells of moves with stocks, would have done better here. That observation is made after the test, so a trial of it would be a seventh trial of the family, with this hindsight stated.

## What it did without

- **A correlation.** The grammar has no correlation operator, so the share of days with returns of the same sign stood in for the correlation of the two returns. It ignores the size of each move.
- **The paper's sample.** `GLD` starts in November 2004, so Baur and Lucey's sample, 1995 to 2005, is not covered. The `wanted` entry, the LBMA gold price from 1968, would add the spells of 1980 to 2004.
- **The paper's markets.** The paper uses MSCI price indices for the US, the UK and Germany. This trial reads `SPY` alone, as the US market.

## Literature issues opened

None. #1079 already asks for a full review of Baur and Lucey (2010). No new source was read: this was an unattended run.

# Gold held while it moves against stocks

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

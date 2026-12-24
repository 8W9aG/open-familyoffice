# Gold held except in the 15 days after a stock fall of 3% or more

Draw `draw-1216123241`: a revise draw for a daily strategy in the commodities market, of `gold-out-after-stock-shock`. This thesis is committed before any test.

## In brief

- **Claim:** Gold earns less than usual in the 15 trading days after a day when US stocks fall 3% or more.
- **Rule:** Hold GLD each day unless SPY fell more than 3% in a day in the last 15 days, else bills.
- **Result:** Sharpe +0.43 against GLD's +0.50 from 2004 to 2026, with a drawdown of 44% against 46%; rejected.

## The claim

Gold earns less than its usual return in the 15 trading days after a truly extreme fall in US stocks: a day when SPY falls 3% or more. So holding `GLD` every day except in the 15 trading days after such a day, and holding three-month Treasury bills in those windows, earns a higher Sharpe ratio than holding `GLD` all the time.

## Why this revision

The family `gold-vix-safe-haven` has four trials, and all four are rejected. `gold-out-after-stock-shock` is the trial revised here. Its write-up names two failures:

- **The trigger fired on 42% of days, not on extreme shocks.** It marked a shock when SPY's one-day return was more than 1.645 standard deviations below its trailing 252-day mean. After calm spells the trailing deviation is small, so ordinary falls passed the bar, and each started a 15-day window. The windows were mostly ordinary weeks, not the weeks after a crash. Baur and Lucey's shocks are fixed quantiles of the whole sample, so a calm spell cannot lower the bar.
- **Gold earned more, not less, in those windows** (+7.09 bps a day against +2.19 bps). That refutes the claim for the trigger that was tested. It does not say what gold does after the few days that are extreme by a fixed measure.

This revision changes only the trigger. A fixed bar on the one-day return cannot drift with a trailing deviation, and it needs no 252-day warm-up, so the rule also covers 2005 from its start. Everything else stays as it was: the hold of 15 days, the bills in the windows, and the benchmark.

The hindsight in this choice must be stated. The trigger is chosen after the earlier trial's diagnostic, and with general knowledge that gold fell in the weeks after the crashes of October 2008 and March 2020. So this trial is a fifth trial of the family, and the deflated Sharpe ratio counts all five.

## The mechanism

In a crash, investors who must meet margin calls or cut risk sell what they can sell at a good price, and gold is liquid and often in profit. So after the shock day, gold is sold with everything else, for some days or weeks, until the forced selling ends. This is a liquidity channel, and only the largest falls set it off. Smaller falls bring the flight to safety that the earlier trial found, in which gold rises. Those who lose to the rule are the investors who hold gold through a crash and are then forced to sell it, or who buy it as a hedge in the panic.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. The working paper, IIIS Discussion Paper No. 198 (December 2006), was read for `gold-out-after-stock-shock`. That write-up quotes it: its sample runs from 1995-11-30 to 2005-11-30, it marks shocks by the 5%, 2.5% and 1% quantiles of stock returns, and it finds that investors who hold gold more than 15 trading days after an extreme negative shock lose money. The sample end is 2005-11-30, the working paper's. The publication date used is 2010. No web source was read for this trial: it is an unattended run.
- The bar of −3% is this thesis's own choice, not tuned. SPY's daily standard deviation over 2004 to 2026 is about 1.2%. The 1% lower quantile of a normal distribution with that deviation is about −2.8%, and −3% is the round number next to it. So the bar stands in for the paper's most extreme quantile, 1%, at a fixed level.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. So the thesis uses no graph edge. The same report says that `GLD`'s correlation with `SPY` is 0.075, and that gold's daily mean was +0.032% ± 0.071% on the 430 most turbulent days. That mean is below gold's mean on calmer days, but not reliably.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares), which is held, and `SPY` (SPDR S&P 500), which is only read. A when-clause that is true only on `GLD` (its price over `GLD`'s price is exactly 1) keeps `SPY` out of the book, as in `gold-out-after-stock-shock`.
- Horizon: `daily`.
- Parameters: `one: 1`, `floor: -0.03`, `hold: 15`, `zero: 0`.
- Crash day: `return(ticker(SPY), one) < $floor`, that is, SPY's one-day return is below −3%.
- Condition (`when`): the ticker is `GLD`, and none of the last 15 days was a crash day: `mean(crash, hold) <= $zero`.
- Sizing: `weights: equal`, `side: long`. That is 100% `GLD` when the condition holds, and 100% three-month Treasury bills otherwise.
- Timing: the rule acts on day d with the closes up to day d − 1, and fills at day d's close, as in the trial that it revises.
- Benchmark: `GLD` bought and held.
- `family: gold-vix-safe-haven`, and `source` with `sample_end: 2005-11-30` and `published: 2010`.

## The result expected, and what refutes it

Expected: crash days are rare, about 1% to 2% of days, and they cluster in 2008, 2011, 2020 and 2022. So the rule is out of gold on about 5% to 10% of days. `GLD`'s mean daily return in those windows is below its mean on the other days, so the net Sharpe ratio is above `GLD`'s, and the maximum drawdown is no larger.

Refuted if the net Sharpe ratio is below `GLD` bought and held, if the deflated Sharpe ratio fails the 0.95 level over the family's five trials, or if the mean excess return over `GLD` after costs and tax is at or below zero. The edge is refuted after the source if the mean excess over `GLD` after 2005-11-30 is at or below zero. It is also refuted at its root if `GLD`'s mean daily return in the 15 days after a crash day is not below its mean on other days. The windows are few, so the test has little power. A rule that differs from buy and hold on fewer than one day in ten can beat it by only a little, and the deflated Sharpe ratio will likely fail even if the root claim holds. So the likely verdict is rejected, and the root comparison is the more informative result.

## The result

The test: `scripts/backtest.py gold-out-after-stock-crash`, on Yahoo Finance daily `GLD` and `SPY` bars from 2004-11-22 to 2026-12-15 (5,551 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax. Then `--family` reran the four earlier trials, so that each record counts the family's five trials. All four stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.773 against the level 0.95, over 5 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` bought and held after costs and tax is −0.000179 a period.

| Metric | This trial, net | `gold-out-after-stock-shock`, net | Buy and hold (`GLD`) |
| --- | --- | --- | --- |
| Total | +392.9% | +95.2% | +657.2% |
| A year | +7.5% | +3.1% | +9.6% |
| Volatility | 16.1% | 12.3% | 18.4% |
| Sharpe ratio | +0.43 | +0.16 | +0.50 |
| Max drawdown | −43.7% | −36.6% | −45.6% |

The column for `gold-out-after-stock-shock` is its record after this family rerun.

Mean gross exposure was 88.5%, and turnover was 0.9% a rebalance. Costs, summed over the run as a share of capital, were 22.4%.

**The trigger did what the revision asked.** The rule was out of gold on 11.8% of days from its first day, in 26 windows, against 42% for the trial that it revises. The windows fall where crashes fell: 2008 to 2009, 2010, August 2011, August 2015, 2018, March 2020, 2022, April 2025 and November 2026.

**The root claim is refuted.** `GLD`'s return on the days that the rule spent in bills averaged +5.83 bps a day (n = 652, standard deviation 164.5 bps, t = +0.91, hit rate 50.6%). On the days that it held gold, the mean was +4.17 bps a day (n = 4,884, standard deviation 107.7 bps, t = +2.71, hit rate 53.4%). So gold earned a little more, not less, in the 15 days after a crash. The difference is far from significant either way. Gold was also more volatile in the windows, which is why the rule's volatility and drawdown are a little smaller than `GLD`'s.

**The hindsight was wrong too.** The thesis expected gold to fall after the crashes of 2008 and 2020. In the windows from September 2008 to May 2009, gold gained +5.4%, +13.7% and +0.8%. In the window from February to May 2020, it gained +3.5%. Gold fell in the window after the crash of early November 2026 (−9.7%) and in most windows of 2022. But the gains of 2009, 2011 and 2025 (+13.7%, +10.0% and +7.1%) outweigh them.

**After the source.** Over the 5,292 periods after the sample end, 2005-11-30, the Sharpe ratio was +0.53 against `GLD`'s +0.60, and the mean excess was −0.010% a period. The 259 periods before it hold no crash day, so the rule held gold throughout. The edge was absent after the source.

**The thesis did not hold.** Each refutation holds: the net Sharpe ratio is below `GLD`'s, the deflated Sharpe ratio fails, the mean excess over `GLD` is below zero, and `GLD` earned more, not less, in the windows. The fixed bar fixed the trigger, and it brought the Sharpe ratio from +0.16 to +0.43, close to buy and hold. But that gain came from holding gold more of the time, not from an edge in the windows. Read with the earlier trial, the result is that in 2005 to 2026, gold did not lose in the weeks after equity stress, at any size of stress tested. The family has now tried buying gold after stress, selling it after stress, and rotating out of stocks into it. None beat its benchmark. A sixth trial on this sample would need a new mechanism, not a new trigger.

## What it did without

- **The paper's sample.** `GLD` starts in November 2004, so Baur and Lucey's sample, 1995 to 2005, is not covered, and neither are the crashes of 1987, 1997, 1998 and 2001. The `wanted` entry, the LBMA gold price from 1968, would add them.
- **A true quantile.** The paper marks shocks by quantiles of the whole sample, which look ahead. A fixed bar of −3% stood in for its 1% quantile.
- **The paper's markets.** The paper uses MSCI price indices for the US, the UK and Germany. This trial reads SPY alone, as the US market.
- **Few windows.** The 26 windows hold 652 days, but those days are not independent, so the test of the root claim has little power.

## Literature issues opened

None. #1079 already asks for a full review of Baur and Lucey (2010). No new source was read: this was an unattended run.

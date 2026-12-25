# Gold, moved into silver that fell further in a stock crash

Draw `draw-1225062232`: a revise draw for a daily strategy in the commodities market, of `gold-out-after-stock-crash`. This thesis is committed before any test.

## In brief

- **Claim:** After a stock crash, forced selling pushes silver further down than gold, and silver then recovers part of the gap.
- **Rule:** Hold GLD, but hold SLV in the 15 days after SPY falls over 3% in a day, while silver's 15-day return trails gold's.
- **Result:** Sharpe +0.18 against GLD's +0.43 from 2006 to 2026, with a drawdown of 54% against 46%; rejected.

## The claim

In the weeks after a stock crash, forced selling pushes silver further down than gold, and silver then recovers part of that gap. So a holder of gold who moves into silver in the 15 trading days after `SPY` falls more than 3% in a day, whenever silver's 15-day return trails gold's, earns a higher Sharpe ratio than one who holds `GLD` all the time.

## Why this revision

The family `gold-vix-safe-haven` has seven trials, and all seven are rejected. `gold-out-after-stock-crash` is the trial revised here. It sold gold for bills in the 15 days after a stock crash. Its write-up names what failed:

- **Forced selling did not hold gold down.** `GLD` averaged +5.83 bps a day in the crash windows, against +4.17 bps on the other days. So the days in bills gave up return.
- **The trigger was right, and the asset was wrong.** The fixed bar of −3% found the crashes, in 26 windows and 11.8% of days. The write-up asks for a new mechanism, not a new trigger.

This revision keeps the trigger, the bar, the hold and the benchmark. It never leaves the precious metals, so it does not give up gold's return in the windows. It moves the liquidity claim from gold, which has a deep market, to silver, which has a thinner one.

**The hindsight in this choice must be stated.** It is chosen after the seven earlier trials. It also comes with general knowledge that silver fell much more than gold in the autumn of 2008 and in March 2020, and rose strongly in the months after each. So this is the family's eighth trial, and the deflated Sharpe ratio counts all eight.

## The mechanism

- **Who sells.** After a crash, leveraged investors must raise cash. They sell what they hold, whatever its value. Silver is a smaller market than gold, with more leveraged and fewer official holders, so the same selling moves its price further.
- **Why it comes back.** Part of silver's extra fall is the price of immediate cash, not news. When the selling ends, that part reverses. The buyer of silver in the window supplies the cash and is paid for it. The sellers who had no choice lose.
- **What the margin model says.** Gârleanu and Pedersen (2011) find that in a funding crisis the required return rises most for the assets that need the most margin (`docs/literature/margin-based-asset-pricing.md`). A volatile metal needs more margin than gold. The paper does not test metals.
- **The case against it.** About half of silver's demand is industrial. So a crash that signals a recession is real news for silver, and its extra fall need not reverse. Silver is also about twice as volatile as gold. A higher mean in the windows can still lower the Sharpe ratio. And the first crash day often starts the selling, so the rule can buy too early.

Three rejected or weaker relatives are known. `gold-silver-ratio-weekly-rotation` holds the cheaper metal at all times, and scored +0.31 against +0.35 for both metals held. `metals-etf-weekly-reversal` buys the metal that fell most each week, and lost money. `silver-cheap-against-gold` holds silver when it is cheap against three years, and is a candidate. None of them reads stocks. If this rule works and they do not, the crash is what matters.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. It gives the hold of 15 trading days after an extreme stock fall. The working paper (IIIS Discussion Paper No. 198, December 2006) was read for `gold-out-after-stock-shock`. The sample end used is 2005-11-30, the working paper's, and the publication date is 2010. The paper does not study silver. #1079 asks for a full review.
- Gârleanu, N. and Pedersen, L. H. (2011). Margin-based asset pricing and deviations from the law of one price. Its review is `docs/literature/margin-based-asset-pricing.md`. It gives the mechanism only.
- The switch into silver, and the condition that silver trails gold, are this thesis's own. No source tests them. No web source was read for this trial: it is an unattended run.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. `SLV` has no report. The thesis uses no graph edge.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares) and `SLV` (iShares Silver Trust), one held at a time. `SPY` is only read.
- Horizon: `daily`.
- Parameters: `one: 1`, `floor: -0.03`, `hold: 15`, `zero: 0`. All come from the trial that it revises. None is new, and none is tuned.
- Crash window: `SPY`'s one-day return was below −3% on at least one of the last 15 days.
- Silver trails: `SLV`'s return over the last 15 days is below `GLD`'s.
- Position: 100% `SLV` when both are true, and 100% `GLD` otherwise. Before `SLV` has 15 days of prices, from its start in 2006, the rule holds `GLD`.
- Timing: the rule acts on day d with the closes up to day d − 1, and fills at day d's close.
- Benchmark: `GLD` bought and held.
- `family: gold-vix-safe-haven`, and `source` with `sample_end: 2005-11-30` and `published: 2010`.

## The result expected, and what refutes it

Expected: the rule holds silver on about 6% to 9% of days. On those days `SLV`'s mean return is above `GLD`'s, but with about twice the volatility. The net Sharpe ratio is a little above `GLD`'s, and the maximum drawdown is no smaller, because silver falls further.

The thesis is refuted if any of these holds:

- The net Sharpe ratio is not above `GLD`'s, bought and held.
- The mean excess return over `GLD` after costs and tax is at or below zero.
- **At its root:** `SLV`'s mean daily return on the days that the rule holds it is not above `GLD`'s mean on the same days.

The deflated Sharpe ratio must also pass 0.95 over the family's eight trials for a good verdict. I expect it to fail, because the rule equals its benchmark on more than nine days in ten. So the likely verdict is rejected or, at best, candidate.

One more reading is fixed now. The gain of silver over gold is summed for each window. If the root claim holds only because of the windows of 2008 to 2009 and 2020, the result is those two events, which I knew of before the test, and not a rule.

## The result

The test: `scripts/backtest.py gold-into-silver-after-stock-crash`, on Yahoo Finance daily `GLD`, `SLV` and `SPY` bars from 2006-05-23 to 2026-12-24 (5,181 periods). Fills pay IBKR US stock costs. The verdict's excess check also takes UK tax. Then the seven earlier trials were rerun at their own record times, so that each record counts the family's eight trials. All seven stay rejected, and their Sharpe ratios do not change.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.190 against the level 0.95, over 8 trials. StepM does not reject zero alpha at a 10% family-wise error rate. The mean excess return over `GLD` after costs and tax is −0.000254 a period.

| Metric, after costs and before tax | This trial | Buy and hold (`GLD`) |
| --- | --- | --- |
| Total | +89.1% | +406.2% |
| A year | +3.1% | +8.2% |
| Volatility | 21.5% | 18.4% |
| Sharpe ratio | +0.18 | +0.43 |
| Sortino ratio | +0.24 | +0.60 |
| Max drawdown | −54.2% | −45.6% |

The test starts in May 2006, when `SLV` has its first 15 days of prices, and not in 2004 as the thesis said. No crash day fell in the part that is missing, so the rule would have held `GLD` there.

**The root claim is refuted.** The rule held silver on 8.2% of days (424 days, in 51 spells), as expected. The figures below are daily means before costs:

| Days | `SLV` | `GLD` | Silver less gold |
| --- | --- | --- | --- |
| The rule holds silver (424) | +4.61 bps | +7.38 bps | −2.77 bps (t = −0.29) |

Silver earned less than gold on the days that it was held, not more, and its volatility was 1.7 times gold's. A block bootstrap with blocks of 21 days gives the gap a 95% interval of −18 to +12 bps. So the test shows no recovery, but it cannot rule out a small one.

**Costs made a bad rule worse, but did not decide it.** Before costs, the Sharpe ratio is +0.34, which is still below `GLD`'s. Costs then halve it. Each switch sells one metal and buys the other. It cost about 76 bps before 2024, where the harness estimates the spread from the bars' ranges, and about 6 bps from 2024, where it uses the funds' quoted spreads. The estimate is most likely too high for such liquid funds, and highest in a crash. With no cost at all, the thesis still fails.

**Window by window.** `SPY` made 26 crash windows, and the rule held silver in 25 of them. Silver's daily returns less gold's, summed over the held days:

- **Positive in 15 windows.** The largest were November 2020 (+5.9%), autumn 2022 (+5.4%) and July 2010 (+4.3%).
- **Negative in 10 windows.** The largest were February to May 2020 (−13.8%), September 2020 (−9.4%), November 2026 (−8.9%) and June 2022 (−5.6%).
- **The sum is −11.7%.** So silver recovered a little in most windows, and fell much further in a few.

**The hindsight was wrong.** The thesis feared that 2008 and 2020 would carry the result. They did the opposite. From September to December 2008 the switch lost 3.8%, and from February to May 2020 it lost 13.8%. Silver did rise strongly after both crashes, but the rule bought it too early. On 2020-03-16 `SLV` fell 12.3% in one day. The thesis named this risk: the first crash day often starts the selling. The gains in 2009 and 2010 came in smaller falls, after the worst was over.

**After the source.** All 5,181 periods fall after the sample end, 2005-11-30. The Sharpe ratio was +0.26 against `GLD`'s +0.53, by the harness's split, which does not subtract the bills. The mean excess was −0.016% a period. The edge was absent.

**The thesis did not hold.** Each refutation holds: the net Sharpe ratio is below `GLD`'s, the mean excess is below zero, and silver earned less than gold on the days that it was held. Silver's extra fall in a crash was not a price for cash that reversed within 15 days. It fits the case against the thesis at least as well: silver has industrial demand, and a crash is real news about it.

**What the family has now shown.** After a fall in stocks, it has tried buying gold, selling gold, and now moving from gold into silver. None beat its benchmark. A rule that waits for the selling to end before it buys silver is the obvious next idea. This write-up suggests it only after seeing 2008 and 2020, so it would be a ninth trial with that hindsight. The 26 windows are too few to test it well.

## What it did without

- **More crashes.** `SLV` starts in April 2006, so the test has 26 windows, and most of the loss comes from four of them. The `wanted` entry, the daily London prices of both metals from 1968, would add the crashes of 1987, 1998 and 2001.
- **A quoted spread before 2024.** The registry gives each fund's spread only from 2024. The estimate before that takes about half of the Sharpe ratio before costs, but it does not change the verdict.
- **A measure of forced selling.** The rule reads only prices. It cannot tell a sale for cash from a sale on bad news about industrial demand.

## Literature issues opened

None. #1079 already asks for a full review of Baur and Lucey (2010), and `docs/literature/margin-based-asset-pricing.md` reviews Gârleanu and Pedersen (2011). No new source was read: this was an unattended run.

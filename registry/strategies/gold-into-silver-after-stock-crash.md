# Gold, moved into silver that fell further in a stock crash

Draw `draw-1225062232`: a revise draw for a daily strategy in the commodities market, of `gold-out-after-stock-crash`. This thesis is committed before any test.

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

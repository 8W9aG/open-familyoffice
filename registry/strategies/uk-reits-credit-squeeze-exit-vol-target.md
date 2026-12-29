# UK property companies at a 12% volatility target, out only in a credit squeeze

Draw `draw-1228194916`: a revise draw for a quarterly strategy in real estate. This is trial 2 in the family of [`uk-reits-mortgage-easing-trend`](uk-reits-mortgage-easing-trend.md). This thesis was written before any test of this rule.

## In brief

- **Claim:** UK property companies lose money only when their price falls while mortgages get dearer, and a volatility target limits the losses that the exit misses.
- **Rule:** Each quarter, hold Land Securities and British Land at 12% volatility, but leave one while its year is negative and the two-year mortgage rate has risen, else bills.
- **Result:** Sharpe +0.23 against the benchmark's +0.18 from 1995 to 2026, with a drawdown of 54% against 86%; rejected.

## What failed in `uk-reits-mortgage-easing-trend`

The first rule held Land Securities and British Land, each only while its 252-day return was positive **and** the two-year mortgage rate was no higher than six months before. It was rejected for two reasons:

- **It was out too often.** It held the companies for 35% of the time, and missed the rises of 2003, 2004, 2006 and 2012. The state that it sat out most wrongly was a falling share while the rate did not rise: +3.2% over bills in the next quarter, with a standard error of 1.9%. The only state with a loss was a falling share while the rate rose: -0.4%, with an error of 2.5%.
- **It held a full position in a crash.** It lost 51% in 2020, and its drawdown was 61%, over the harness's cap of 50%. A rule that acts once a quarter can't leave in the middle of a fall, so the size of the position must limit the loss.

## The claim

A dearer mortgage hurts UK property companies only when their price already falls. So hold each company by default, and leave it only while both signals are bad. Keep the book at 12% volatility, so that a crash inside a quarter costs less. The rule has a higher Sharpe ratio than the two companies held, and a drawdown under 50%.

## The mechanism

- **A credit squeeze needs both signals.** Rates often rise because the economy grows, and then rents rise too. A falling share price says that growth does not pay for the dearer debt. When both are true, a property company must refinance at a higher rate against buildings that are worth less.
- **A falling share alone is not a reason to leave.** When the price has fallen and lenders do not charge more, the worst of the squeeze is over, and the price is low against the buildings. The holder is paid to carry the risk that forced sellers and nervous holders pass on.
- **Volatility clusters.** The last quarter's volatility says something about the next one's. So a target cuts the position in a long crisis, such as 2008 to 2009.

The ones who lose are the holders who sell after the fall, when credit already eases.

**The reasons for doubt.**

- **The first change comes from the parent's results.** I read the table of four states before I wrote this rule. No state's return there is two standard errors from zero. So the condition carries hindsight over the whole backtest.
- **The same idea failed on US REITs.** `vnq-real-yield-unpaid-rise` left `VNQ` only while the real yield rose and `VNQ` was in a downtrend. It was rejected.
- **A volatility target does not see a sudden crash.** Volatility was low before the first quarter of 2020, so the target can only cut that loss by the share that it already left in bills.
- **A low target sells after a fall.** The rule can then hold little in the first quarters of a recovery, which is the state that the first change wants to hold.

## The sources

- [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md) is the main source: a portfolio that takes less risk after high volatility earns an alpha over the unscaled one. The sample ends in 2015, and the paper was published in 2017. It scales by variance and each month, and not by volatility and each quarter.
- [Cederburg et al. (2020)](../../docs/literature/volatility-managed-portfolios-reply.md) is the evidence against: in real time, over 103 strategies, scaling helps about as often as it hurts.
- [Harvey et al. (2018)](../../docs/literature/impact-of-volatility-targeting.md): a constant volatility raised the Sharpe ratio of US equities and cut the left tail.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): US REITs mostly rose when yields rose, and growth explains their weak periods better than yields do.

The step on the refinancing of a falling company is my own reasoning, and no source here tests it.

## What the dependency graph says

`LAND.L` and `BLND.L` have no research report, and the draw suggests no edge. The rule uses no graph edge, so it names no `edges`.

## The exact rule

- **Tickers:** `LAND.L` and `BLND.L`, as in the first trial. Both were chosen in 2026, so the set is survivor-biased. The benchmark has the same bias.
- **Horizon:** quarterly, on daily bars.
- **Condition, for each company:** hold it, unless its `return(price, 252)` is at or below 0 and the two-year mortgage rate (`IUMBV34`, as known then) is above its value 6 months before.
- **Sizing:** equal shares of the companies held, long only. The book is then scaled down to 12% annual volatility over the last 63 daily bars, and never up. The rest is in bills.
- **Benchmark:** the two companies in equal shares, bought and held, and `1/N`.

The 252 days and the 6 months are the first trial's. The 12% is the target that this repository's REIT rules use, and 63 days is one quarter, the holding period. No other value is tried.

## The result expected, and what refutes it

Expected: some position in about three quarters of all quarters, with about half of the capital in the companies when invested, and a Sharpe ratio near +0.3. I expect a drawdown of 30% to 45%. The deflated Sharpe ratio will probably stay below 0.95, because the companies themselves earned only +0.18.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of the two companies held.
- The maximum drawdown is over 50%.
- **On a company that neither trial read:** the quarters of `SGRO.L` (Segro) with both signals bad did not earn less than its other quarters. The first trial's table did not include it. It is not an independent sample, because UK property companies move together, but no result of its states is known to me.

## The result

The harness says **rejected**. It ran on 1995-10-02 to 2026-12-24, 7,977 daily periods, as the second trial of its family. The figures are in US dollars, net of costs and before UK tax. The payouts are net of the 20% that a REIT withholds.

| Metric | Strategy, net | The two companies, held | Trial 1, net |
| --- | --- | --- | --- |
| A year | +4.7% | +3.5% | +1.5% |
| Volatility | 13.3% | 29.1% | 14.4% |
| Sharpe ratio | +0.23 | +0.18 | +0.01 |
| Max drawdown | -54.1% | -85.5% | -61.0% |

Four deciding checks failed:

- **Deflated Sharpe ratio:** 0.798 over 2 trials, against the level of 0.95.
- **StepM:** it does not reject zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** its monthly Sharpe ratio over bills is 0.006 above the benchmark's, with a one-sided p of 0.43.
- **Maximum drawdown:** 54.1%, over the cap of 50%.

It had some position for 82% of the time, with a mean of 51% of the capital in the companies. Its return is no better than chance for that much exposure: the harness's null gives a p of 0.38. The costs took 9% of the Sharpe ratio before costs, against 22% for trial 1.

### Where the money went

- **It earned everything before 2016.** The book's highest value was on 2015-05-18. It then fell 54% to 2022-07-04, and it has not recovered.
- **The slow fall did the damage, not a crash.** It lost 15% in 2016, 23% in 2018, 18% in 2020 and 9% in 2022. In 2018 the volatility was low, so the mean position was 88% of the book, and the target gave no protection.
- **It avoided most of the financial crisis.** It lost 17% in 2007 and 7% in 2008, when the benchmark lost 38% and 54%.
- **It lost less than trial 1 in 2020,** 18% against 51%. It held 41% of the book in the first quarter. It then sat in bills from July, and missed the rebound.
- **The recovery of 2009 was small for it.** The target left 15% of the book in the companies on average, so it lost 1% in a year when the benchmark gained 12%.

### The state that the rule leaves

A scratch script put each quarter in one of four states, by the signals at its start, as in trial 1. The figures are the return over bills in the quarter that followed, in pounds, with payouts and before costs. The error is one standard error. `SGRO.L` is the company that neither trial read.

| The company's year | The mortgage rate over six months | Land Securities and British Land | Segro |
| --- | --- | --- | --- |
| rose | not higher | +0.8% ± 1.7% (44) | +2.3% ± 1.7% (43) |
| rose | higher | +1.5% ± 2.1% (32) | +2.3% ± 1.8% (41) |
| fell | not higher | +3.4% ± 1.9% (36) | +4.8% ± 3.4% (28) |
| fell | higher (left) | -1.1% ± 2.6% (30) | -5.7% ± 4.0% (13) |

The number of quarters is in brackets. The first column differs a little from trial 1's table, because I wrote the script again and it takes each quarter's return from the last close before it.

Segro has the same pattern. Its quarters with both signals bad earned 8.6 points less than the others, with an error of 4.1 points. The sign is the same to 2015 and from 2016. This is weak support for the exit, for two reasons. There are only 13 such quarters, and they fall in the same crises as the quarters of the other two companies.

### After the source

The backtest is split at the end of 2015, where the sample of Moreira and Muir (2017) ends. These ratios do not subtract the bill return. Before the split, the ratio is +0.73 against +0.37 for the benchmark. After it, it is -0.16 against +0.08. So the edge did not hold after the source.

### Whether the thesis held

**The thesis is refuted**, by one of its three conditions:

- **The Sharpe ratio** is above that of the companies held, by 0.05. That is far too small a gap to tell from luck.
- **The drawdown** is 54%, over 50%. I expected 30% to 45%. This condition fails.
- **Segro's quarters** with both signals bad did earn less than its others.

A volatility target limits the loss in one quarter. It does not limit a loss that builds over seven years, and that is how these companies fell from 2015. No further change to the entry or the size is likely to rescue the rule, because after 2015 the companies themselves earned almost nothing.

## What it had to do without

- **A rate for property companies.** The mortgage rate is what a household pays. A rate for loans on commercial property is under `wanted`.
- **A universe as it was then.** The two companies were chosen in 2026. The benchmark shares this bias, and so does Segro.
- **Known release times.** To June 2026, the time at which each month's mortgage rate became public is an estimate, the 10th of the next month.
- **An out-of-sample span for the exit.** The condition came from trial 1's results over the whole backtest.

## Literature issues

None was opened. Each source has a page in `docs/literature/`. This was an unattended run with no web search.

## Later trials

**2026-12-29:** [`uk-reits-strongest-squeeze-exit-vol-target`](uk-reits-strongest-squeeze-exit-vol-target.md) is trial 3 of this family. It adds Segro and holds the strongest of the three companies, with the same exit and volatility target. With three trials, this rule's deflated Sharpe ratio is 0.741. Its verdict is still `rejected`.

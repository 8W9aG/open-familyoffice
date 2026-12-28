# UK property companies at a 12% volatility target, out only in a credit squeeze

Draw `draw-1228194916`: a revise draw for a quarterly strategy in real estate. This is trial 2 in the family of [`uk-reits-mortgage-easing-trend`](uk-reits-mortgage-easing-trend.md). This thesis was written before any test of this rule.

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

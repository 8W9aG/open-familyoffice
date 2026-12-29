# The strongest UK property company at a 12% volatility target, out in a credit squeeze

Draw `draw-1229090539`: a revise draw for a quarterly strategy in real estate. This is trial 3 in the family of [`uk-reits-mortgage-easing-trend`](uk-reits-mortgage-easing-trend.md), and it revises [`uk-reits-credit-squeeze-exit-vol-target`](uk-reits-credit-squeeze-exit-vol-target.md). This thesis was written before any test of this rule.

## What failed in `uk-reits-credit-squeeze-exit-vol-target`

The rule held Land Securities and British Land by default, left one only in a credit squeeze, and kept the book at 12% volatility. It was rejected for two reasons:

- **A slow fall.** The book lost 54% from May 2015 to July 2022, over the harness's cap of 50%. Volatility was low for much of that time, so the target held up to 88% of the book in the companies.
- **Nothing to earn after 2015.** Both companies own offices and shops, and both earned almost nothing after 2015. A rule that can hold only these two can't avoid a fall that belongs to their kind of building.

## The claim

A slow fall in property belongs to a kind of building, and it lasts for years. So a rule that holds the UK property company with the best last 12 months moves out of a weak kind and into a strong one. The rest of trial 2 stays as it was. The rule has a higher Sharpe ratio than the three companies held, and a drawdown under 50%.

## The mechanism

- **Rents and values move slowly.** Leases last for years and buildings are valued a few times a year. So news on one kind of building, such as shops that lose sales to the web, reaches earnings over many quarters.
- **Holders react late.** Those who judge a company by its reported asset value see a cheap share, and hold it or buy more while the values still fall. They lose to the holder who follows the price.
- **The squeeze exit still matters.** In a credit squeeze all three companies fall together, and choosing between them does not help. So the exit of trial 2 stays.

**The reasons for doubt.**

- **The change comes from the parent's results.** I read that the loss after 2015 was a slow one, so the change carries hindsight.
- **Segro carries hindsight too.** The first trial left it out because its rise as a warehouse company is known. Without a company that owns another kind of building, the claim can't be tested. The benchmark holds it as well, so the rule must gain from the choice, and not from the company.
- **Three companies are few.** One company is a third of the set, so one company's news can decide a quarter. The volatility target limits this risk, but does not remove it.
- **The best company can turn.** Momentum loses after a market's low, when the weakest companies rise most. 2009 is the danger here.
- **More trades.** Each change of company pays the stamp duty of 0.5%, the commission and the spread.

## The sources

- [Chui, Titman and Wei (2003)](https://ideas.repec.org/a/bla/reesec/v31y2003i3p451-479.html), *The Cross Section of Expected REIT Returns*, is the main source. Its abstract says that momentum is the dominant predictor of US REIT returns after 1990. It was published in September 2003. I read the abstract only. It doesn't state the last day of the data, so none is given here.
- [Moskowitz and Grinblatt (1999)](../../docs/literature/industry-momentum.md): much of the momentum in single shares is momentum in their industries. Here the kind of building takes the place of the industry.
- [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md) is the source of the volatility target, as in trial 2. [Cederburg et al. (2020)](../../docs/literature/volatility-managed-portfolios-reply.md) is the evidence against it.

No source here tests UK companies. The step from an industry to a kind of building is my own reasoning.

## What the dependency graph says

`LAND.L`, `BLND.L` and `SGRO.L` have no research report, and the draw suggests no edge. The rule uses no graph edge, so it names no `edges`.

## The exact rule

- **Tickers:** `LAND.L`, `BLND.L` and `SGRO.L`. They are all the registered UK property companies with prices from the 1990s. `BBOX.L` is left out because it listed only in 2013. All were chosen in 2026, so the set is survivor-biased.
- **Horizon:** quarterly, on daily bars.
- **Score:** each company's return over the last 252 daily bars, with dividends reinvested. Hold the one company with the highest score.
- **Condition, for each company:** as in trial 2. It can be held, unless its `return(price, 252)` is at or below 0 and the two-year mortgage rate (`IUMBV34`, as known then) is above its value 6 months before. A company that fails leaves the ranking, so the best of the others is held.
- **Sizing:** one company, long only, scaled down to 12% annual volatility over the last 63 daily bars, and never up. The rest is in bills.
- **Benchmark:** the three companies in equal shares, bought and held, and `1/N`.

The 252 days are also the parent's own lookback. One company of three is the top third. No other value is tried.

## The result expected, and what refutes it

Expected: a position in about 85% of quarters, with about 45% of the capital in the company when invested, and a Sharpe ratio near +0.35. I expect a drawdown of 35% to 50%. The deflated Sharpe ratio will probably stay below 0.95, because this is the third trial.

The thesis is refuted if one of these is true:

- The net Sharpe ratio is at or below that of the three companies held.
- The maximum drawdown is over 50%.
- From 2004, after the source was published, the company with the best 12 months earned no more in the next quarter than the mean of the three.

One more check does not refute the thesis, but limits it: whether the better of Land Securities and British Land also beat the other. If only Segro makes the choice pay, the result rests on one company that was picked in 2026.

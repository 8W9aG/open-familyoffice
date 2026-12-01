# Weekly short-term reversal in metal futures

Draw `draw-1201234251`: an explore draw for a weekly strategy in the futures market. This thesis is committed before any test.

## The claim

At the start of each week, rank COMEX gold (`GC`), silver (`SI`) and copper (`HG`) futures on their trailing five-day return. Hold long the single worst performer if its trailing five-day return is negative. Hold three-month Treasury bills when all three metals rose over the past week. This rule captures weekly liquidity-provision reversals after impatient selling shocks, earning a positive gross signal and beating 1/N buy-and-hold of the three metals if trading and roll costs do not consume the edge.

## The mechanism

Kang, Rouwenhorst and Tang (2020) decompose commodity futures hedging pressure into two forces acting at different horizons. Long-term hedging pressure reflects commercial hedgers buying price insurance, while short-term weekly position shifts reflect impatient liquidity demand by speculators.

When speculators liquidate positions abruptly over a week, they push futures prices temporarily below fundamental value. Traders who step in to buy last week's steepest decliner provide liquidity and earn a short-term reversal premium as prices rebound over the following week, analogous to Lehmann's (1990) weekly equity reversal (`docs/literature/weekly-reversal-lehmann.md`). Those who lose to the rule are impatient speculators and stop-loss sellers demanding immediacy during weekly drawdowns.

Crude oil (`CL`) is excluded because Yahoo's `CL=F` series includes the real negative settlement price of −37.63 on 2020-04-20, which breaks percentage-return calculations (#1069). The rule stays long-only (holding bills when all three metals rose) to avoid short-drift capital ruin (#1069) and keep UK tax in scope.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A tale of two premiums: The role of hedgers and speculators in commodity futures markets. *The Journal of Finance* 75(1), 377–417. <https://doi.org/10.1111/jofi.12845>. Only its citation, RePEc record and summary findings were read here. A literature issue will be opened for a full review.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics* 105(1), 1–28 (`docs/literature/weekly-reversal-lehmann.md`, already reviewed), which documents weekly return reversals in equities and warns that transaction costs often absorb them.
- The five-day lookback and long-only top-1 loser selection are un-tuned choices fixed before testing to match the weekly draw horizon.

## The exact rule

- Tickers: `GC` (gold), `SI` (silver) and `HG` (copper), Yahoo Finance continuous front-month futures.
- Horizon: `weekly`. The rule acts at the start of each week.
- Parameters: `lookback: 5`, `zero: 0`, `holdings: 1`.
- Signal (`score`): `difference(value(zero), return(price, lookback))` (higher score means a larger weekly drop).
- Condition (`when`): `return(price, lookback) < $zero` (only hold a metal that actually declined over the past five bars).
- Sizing: `weights: equal`, `side: long`, `top: holdings` (100% in the single steepest weekly decliner, or 100% in three-month Treasury bills if none declined).
- Benchmark: the default, 1/N buy-and-hold of `GC`, `SI` and `HG`.

## The result expected, and what refutes it

Expected: a positive gross reversal spread (last week's losing metal outperforming last week's winning metal over the next week before costs). Because Yahoo's continuous metal futures lack quoted spreads and carry 33 to 53 bps estimated close-high-low spreads plus contract roll costs (`papers/time-series-momentum`), weekly rebalancing is expected to suffer heavy cost drag that may turn net excess return negative.

Refuted as a tradable strategy if mean excess return over 1/N buy-and-hold after costs and tax is at or below zero, if DSR fails 0.95, or if costs consume more than Carver's one-third limit of gross Sharpe. Refuted as an empirical signal if last week's losing metal underperforms last week's winning metal even before costs.

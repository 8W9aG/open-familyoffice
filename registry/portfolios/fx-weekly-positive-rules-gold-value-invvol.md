# Three weekly currency rules and gold's real value, under inverse-volatility weights

Draw `draw-1225061800`: an explore draw for a weekly portfolio in the currency market. This thesis was written before any test.

The draw suggested `fx-negative-skew-side`, `gold-real-value-zscore`, `hyg-vol-target-hourly` and `tlt-auction-cycle`, with `inverse_volatility` weighting. The weighting is the draw's own.

## The members

Two rules choose the members:

1. **Every family of weekly strategies that trades a US dollar pair or its future, and has a member with a Sharpe ratio over bills above zero in its own record.** Each family gives its member with the highest Sharpe ratio. The other weekly currency families have only negative Sharpe ratios.
2. **Every suggested strategy that acts weekly or less often.** Only `gold-real-value-zscore` does. The other three act daily or hourly, so each would make the portfolio finer than the draw's weekly horizon.

They give four members:

| Member | Acts | What it holds | Sharpe over bills, own record |
| --- | --- | --- | ---: |
| `gold-dollar-trend-long-dollar` | weekly | `GLD`, but short `EURUSD` when the dollar index is at or above its 126-day mean and gold is at or below its own | +0.59 |
| `euro-futures-speculator-extremes-weekly` | weekly | `6E` long or short with the speculators, when their net position is more than one standard deviation from its three-year mean, and bills otherwise | +0.24 |
| `fx-illiquid-minus-liquid` | weekly | the two most volatile of seven currencies long against the dollar, and the two calmest short | +0.12 |
| `gold-real-value-zscore` | quarterly | `GLD` while its price over US CPI is below its five-year mean, and bills otherwise | +0.27 |

**This choice carries hindsight.** The first rule reads the members' results over the same years that this test uses. So the portfolio's Sharpe ratio is biased upward, and the trial count of 1 does not correct that. A good result here would need new data to confirm it. The three weekly members have verdicts "candidate", "rejected" and "rejected", and `gold-real-value-zscore` is rejected.

## The claim

With weights in inverse proportion to each member's volatility, the four rules give a portfolio whose Sharpe ratio over cash is higher than that of each member alone in the same run.

## The mechanism

- **Four signals from four kinds of data.** They are the trend of the dollar and gold, the futures positions of speculators, the rank of currencies by volatility, and gold's price against consumer prices. If each earns a premium of its own, their gains and losses should come at different times.
- **Two currency members are close to neutral in the dollar.** `fx-illiquid-minus-liquid` is long and short in equal halves, and the speculator rule goes both ways. So neither should move much with gold.
- **Trend and value on gold disagree.** The value rule buys gold after it fell for years, and the trend rule sells it while it falls. They should hold gold together only in a recovery.
- **Equal risk keeps gold small.** Gold is about four times as volatile as the long and short currency book. Equal weights would leave a portfolio of gold with some currencies added.

Who loses: hedgers in currency futures who pay speculators to take their risk, holders of volatile currencies who pay to leave them in a crisis, and holders of gold who stay in while the dollar rises.

**The weak point.** The weights add to 1, with no leverage. So the calmest member, `fx-illiquid-minus-liquid`, gets the most capital, and it has the lowest Sharpe ratio of the four. The portfolio can beat its best member only if the correlations are close to zero and the other three earn as they did. The two gold members also share one asset, so four members are fewer than four independent bets.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample. So a rule that estimates only volatilities is the cautious choice.
- The members' sources, as each member's spec gives them: Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`; Mancini, Ranaldo and Wrampelmeyer (2013), reviewed in `docs/literature/fx-liquidity.md`; Tornell and Yuan (2012) (#1800); and Erb and Harvey (2013) (#1075).

No source tests this combination, so there is no `after the source` split.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md`, `docs/tickers/EURUSD.md` and `docs/tickers/CADUSD.md` reports no usable edge into those tickers in the latest build. The other tickers have no research report under the symbol that the members trade. The portfolio uses no graph edge.

## The exact rule

- **Members:** the four strategies above, each with the parameters of its registered spec.
- **Weighting:** `inverse_volatility`, with `window: 252`. At each decision, a member's volatility is that of the positions it holds now, over the last 252 daily bars. A member in bills has weight 0, and the others share its capital. No other window is run.
- **Horizon:** weekly, the finest horizon of the members. The quarterly member keeps its positions between its own decisions, and the weights are set again each week.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

Expected: the claim does not hold. I expect these four things:

1. The portfolio's Sharpe ratio over cash is between +0.1 and +0.5, below that of `gold-dollar-trend-long-dollar`.
2. `fx-illiquid-minus-liquid` has the largest mean weight.
3. The mean pairwise correlation of the members' daily returns is below +0.2, and the largest is between the two gold members.
4. The verdict is `rejected`.

The claim is refuted if the portfolio's Sharpe ratio over cash is not above that of every member alone in the same run. The rule will not change after the test, whatever the result.

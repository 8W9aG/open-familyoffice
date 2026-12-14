# Three quarterly rules on Kalshi's far Fed markets, with equal weights

Draw `draw-1214003620`: an explore draw for a quarterly portfolio in the prediction markets market, with `equal` weighting suggested and `kalshi-fed-long-dated-favourites` among the suggested strategies. This thesis is committed before any test.

Two limits of the harness and the registry shape this portfolio:

1. **No price strategy can join.** The harness can't hold contract strategies and price strategies in one portfolio (`betting_portfolios.held_kind`). The suggested `ief-real-yield-value` trades IEF and `yen-calm-filter-smoothed` trades USDJPY, so neither joins. The portfolio holds Kalshi contract strategies only.
2. **Every member must be quarterly.** A portfolio rebalances at the finest horizon of its members (`schedule.finest`). So each member is a quarterly strategy.

## The claim

Equal shares of the three quarterly Kalshi rules that trade only Fed decision markets one to six months before the decision, each from a different mechanism, give a Sharpe ratio over cash above that of the best member alone.

## How the members were chosen

The members are every quarterly Kalshi strategy that meets all of these conditions:

- It trades only Kalshi's Fed decision markets (`KALSHI-FED`).
- It trades only markets that close 30 days or more later.
- It buys as a taker. Maker rules fill on another schedule, so they are a different bet.
- It is the suggested member of its family, or the only member. In the `kalshi-fed-far-favourites` family, the draw suggested `kalshi-fed-long-dated-favourites`. So `kalshi-fed-far-favourites` and `kalshi-fed-favourites-maker` don't join. Two members of one family would count the same idea twice.

`kalshi-far-momentum` also trades GDP markets, so it doesn't join. The three members are each rejected alone, and I saw their recorded results before this choice. The rule above doesn't look at the results, but this portfolio is not free of that hindsight.

## The mechanism

Each member takes a different mispricing in the same far Fed markets:

- `kalshi-fed-long-dated-favourites` (lock-up premium): far from expiry, buyers won't lock up money for months, so prices are pulled toward 50c and favourites are cheap (Page and Clemen 2013). From 120 to 30 days before the close, it buys yes at 75c to 95c or no at 5c to 25c, with 2% of the bankroll.
- `kalshi-fed-bill-lead` (cross-market lead): Treasury bill yields reprice the policy path at once, while a far Kalshi market may trade only every few days (Diercks, Katz and Wright 2026). After a 28-day move of 0.15 points or more in the 3-month bill yield, it buys the side that the move favours, in markets 30 to 100 days out priced from 15c to 85c, with 2% of the bankroll.
- `kalshi-fed-employment-premium` (risk premium): fed funds futures priced the policy rate too high, and by more while employment growth was low (Piazzesi and Swanson 2008). While payrolls grew less than 1.35% over 12 months, it buys no in markets 60 to 180 days out priced from 15c to 85c, with 3% of the bankroll.

The first rule buys the favourite, whatever its direction. The other two buy a direction, from two different signals, and only at prices from 15c to 85c, where the first rule never buys. So the first rule's bets seldom overlap the others'. The bill and payroll rules can agree: both buy no when the economy slows. So I expect a low correlation between the favourite rule and the other two, and a positive one between those two.

The losers are the traders who quote a far Fed market without the latest bill move, the ones who sell the favourite cheap because they won't lock up money, and the hedgers who pay a premium for protection against higher rates.

## The sources

- Page and Clemen (2013), reviewed in `docs/literature/prediction-market-calibration.md`: prices far from expiry are biased toward 50c.
- Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`: the favourite–longshot bias on Kalshi, and takers' losses.
- Diercks, Katz and Wright (2026) and Piazzesi and Swanson (2008), the members' sources. Their reviews are open issues #1321 and #2316.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for 1/N. Its tests are on stock and index portfolios, not on event contracts.
- The members' recorded runs (`backtests/<id>.json`), from July 2021 to December 2026. Their net Sharpe ratios are +0.37 (`kalshi-fed-long-dated-favourites`), +0.23 (`kalshi-fed-bill-lead`) and +0.05 (`kalshi-fed-employment-premium`), with volatilities of 2.3%, 1.8% and 0.6% a year.

The portfolio spec has no `source`. The members already split their own runs at their sources' dates, and a split of the mix at one paper's date would say nothing more about the weighting.

## What the dependency graph says

The graph has no edges into Kalshi's contract series: its nodes are price and macro series, and a Fed market is a set of contracts that each live for months. The bill rule uses one relation, from DTB3 to the Fed markets, but that relation is the rule's own thesis, not an edge from the graph. So the portfolio uses no graph edge.

## The exact rule

- Strategies: `kalshi-fed-bill-lead`, `kalshi-fed-employment-premium` and `kalshi-fed-long-dated-favourites`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `equal`, a third to each sleeve, with no window.
- Rebalance: once each quarter, the members' horizon. Between rebalances, the sleeves drift.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the sleeves' excess returns over cash are small and positive, and the employment sleeve has a third of the volatility of the others, so it adds little risk and little return. If the favourite sleeve's correlation with the other two is near zero, the mix's Sharpe ratio could pass the best member's. But equal weights give a third of the bankroll to the weakest sleeve, so the most likely result is a Sharpe ratio over cash near +0.3, below the best member's +0.37, and the verdict `rejected`.

Refuted if the Sharpe ratio over cash is at or below +0.37, the best member's. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over cash is above 0.

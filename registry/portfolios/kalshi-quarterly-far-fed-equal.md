# Three quarterly rules on Kalshi's far Fed markets, with equal weights

Draw `draw-1214003620`: an explore draw for a quarterly portfolio in the prediction markets market, with `equal` weighting suggested and `kalshi-fed-long-dated-favourites` among the suggested strategies. This thesis is committed before any test.

Two limits of the harness and the registry shape this portfolio:

1. **No price strategy can join.** The harness can't hold contract strategies and price strategies in one portfolio (`betting_portfolios.held_kind`). The suggested `ief-real-yield-value` trades IEF and `yen-calm-filter-smoothed` trades USDJPY, so neither joins. The portfolio holds Kalshi contract strategies only.
2. **Every member must be quarterly.** A portfolio rebalances at the finest horizon of its members (`schedule.finest`). So each member is a quarterly strategy.

## In brief

- **Claim:** Equal shares of three quarterly rules on Kalshi's far Fed markets, each from its own mechanism, beat the best member's Sharpe ratio over cash.
- **Rule:** Hold the long-dated favourite, bill-lead and employment-premium rules as sleeves of one bankroll, a third each, set again each quarter.
- **Result:** Sharpe +0.48 and +4.1% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 1.0%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-quarterly-far-fed-equal --store <folder>`, one run, through the contract-portfolio harness (`betting_portfolios.evaluate_contracts`). The store held the stored Kalshi Fed pull that the members read, FRED's three-month bill rate (`DTB3`) and nonfarm payrolls (`PAYEMS`). The run has 1,990 daily periods, from 4 July 2021 to 14 December 2026, and 404 filled orders. Each sleeve kept a third of the bankroll, from 33.31% to 33.36% on average.

| (net, 2021-07-04 to 2026-12-14) | Sharpe | A year | Volatility | Max drawdown | Share of the portfolio's risk |
| --- | --- | --- | --- | --- | --- |
| **The portfolio** | **+0.48** | **+4.1%** | **1.0%** | **−1.0%** | |
| `kalshi-fed-long-dated-favourites` (recorded) | +0.37 | +4.5% | 2.3% | −2.0% | 58% |
| `kalshi-fed-bill-lead` (recorded) | +0.23 | +4.1% | 1.8% | −1.8% | 34% |
| `kalshi-fed-employment-premium` (recorded) | +0.05 | +3.8% | 0.6% | −1.2% | 7% |
| Bills | | +3.7% | | | |

The harness's daily Sharpe ratio over cash on the same dates is 0.0202 for the portfolio, 0.0166 for `kalshi-fed-long-dated-favourites`, 0.0110 for `kalshi-fed-bill-lead` and 0.0029 for `kalshi-fed-employment-premium`. On both measures, the portfolio's Sharpe ratio is above the best member's.

The correlations of the sleeves' daily excess returns over cash:

| | bill lead | employment premium | long-dated favourites |
| --- | --- | --- | --- |
| bill lead | 1 | 0.00 | −0.06 |
| employment premium | 0.00 | 1 | +0.15 |
| long-dated favourites | −0.06 | +0.15 | 1 |

Its verdict is **rejected** (`backtests/portfolios/kalshi-quarterly-far-fed-equal.json`):

- The look-ahead oracle was caught.
- The deflated Sharpe ratio is 0.87, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over cash after costs and tax is above 0, at +0.000010 a day.
- The position check passes: the mean gross exposure is 2.25%, above the least of 1%.

## Did the thesis hold?

The claim held: the mix's Sharpe ratio over cash, +0.48, is above the best member's +0.37, and the harness's same-date daily figures agree. That is the result that I did not expect. The correlations explain it. The favourite sleeve's correlation with the bill sleeve is −0.06, and with the employment sleeve +0.15, so the low overlap that the mechanism predicted is there. But I predicted a positive correlation between the bill and employment sleeves, because both buy no when the economy slows. It is 0.00: the bill rule acts on a month's move and the payroll rule on a year's level, so they seldom bet on the same days.

The gain is in risk, not in return. The portfolio earns +4.1% a year, less than the favourite sleeve's +4.5%, but with less than half its volatility and half its drawdown. Its excess over cash is about +0.4% a year. This is too small, over five years, for the deflated Sharpe ratio to reach its level, so the verdict is `rejected`. The claim held, but the evidence is not enough for a candidate.

The members were chosen by a rule that doesn't look at results, but after I saw them. So the result carries some hindsight. The portfolio spec has no `source`, so the harness has no `after the source` check.

## What it had to do without

- **Kalshi's order book.** The members fill only at the last traded price, and the favourite sleeve finds no taker trade on most days. Its recorded write-up gives this as its largest limit. With the order book, each sleeve could fill more often, and the portfolio's exposure of 2.25% could rise.
- **A longer sample.** Kalshi's Fed markets start in 2021, so the run has about five years and few rate cycles. The employment rule's signal, payroll growth below 1.35%, was on for only part of that time.
- **Interest on open positions.** The replay charges the lock-up of money in full, so each sleeve's excess over cash is lower than it would be with the interest that Kalshi paid.

The members' own specs already list the Kalshi order book and the interest on open positions under `wanted`, so this spec adds no `wanted` entry.

## Literature issues

None opened. Page and Clemen (2013), Bürgi, Deng and Whelan (2025) and DeMiguel, Garlappi and Uppal (2009) have reviews in `docs/literature/`. Diercks, Katz and Wright (2026) and Piazzesi and Swanson (2008) have open issues, #1321 and #2316.

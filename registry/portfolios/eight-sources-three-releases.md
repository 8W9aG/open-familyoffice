# Eight sources of return, with prediction-market bets on three kinds of release

Draw `draw-1229234619`: a revise draw for an hourly portfolio in prediction markets, on `eight-sources-equal-risk`. The sections before *The result* were written and committed before the portfolio's first test.

## What this revises

`eight-sources-equal-risk` holds one prediction-market strategy, `kalshi-gdp-stock-quarter`. Its bets are on the quarterly GDP release only, and it had bets on 19 quarters. Three of those quarters gave 86% of its profit. So one of the pool's eight sources rests on very few separate events. With all eight sources, from July 2021, the pool's Sharpe ratio of 1.19 is also well below its 1.79 from 2000 to 2015.

This portfolio starts from `eight-sources-past-risk`, the revision whose sizes don't know the future. The earlier revisions of this pool changed the bond member, the futures member and the measure of risk. None changed the prediction-market source.

Here, three strategies share that source's one part of the risk. Each bets on another kind of release: GDP, the Fed's decision, and consumer prices.

## The claim

With its prediction-market risk spread over three kinds of release, the pool has a higher Sharpe ratio over the bills, on monthly returns, than `eight-sources-past-risk` over the same months.

## The mechanism

- **One idea, three events.** Kalshi's markets are thin, and can be slow to take in what a deeper market already shows. Each member reads one price from outside Kalshi: stocks for GDP, Treasury bill yields for the Fed, and retail gasoline for consumer prices. The loser is the trader who leaves an old price in the market, or who bets without reading the outside price.
- **The errors should be separate.** A GDP print, a Fed decision and a price index settle on different days and on different facts. So a wrong bet on one says little about the next, and three small bets lose less together than one large bet.
- **The total risk target doesn't rise.** Each of the three has a target of 2% divided by the square root of three. If they are uncorrelated, they have together the 2% of the one member that they replace.

**The case against.**

- **The two new members were rejected on their own.** Neither passes the deflated Sharpe ratio, and the Fed rule fails the check on its excess too. It returned 4.1% a year against 3.7% for bills. A weak member takes risk from a better one.
- **The GDP member is the one that passed.** This pool gives it 58% of its old target.
- **The source is a small part of the pool.** It has about a seventh of the risk, and only since 2022, so even a good change moves the pool little.
- **Each needs capital.** Low volatility gives a large size, and three such members can ask for more of the shared budget.

## The sources

- Wolfers and Zitzewitz (2004), `docs/literature/prediction-markets-survey.md`: a prediction market lagged deeper financial markets in taking in news. It was published in 2004.
- [Eight Sources of Return, Sized From the Past](../../papers/eight-sources-past-risk/README.md), this project's paper on the portfolio that this one changes. Its data ends on 2026-12-19.

No source tests this pool, so there is no split at a source's date.

## What the dependency graph says

`docs/tickers/KALSHI-FED.md` says that the graph has no edge to or from the Fed markets, because the series has no price. `KALSHI-GDP` and `KALSHI-CPI` have no report. The change uses no edge, and the other seven members are as they were.

## The exact rule

- **Members:** the seven other members of `eight-sources-past-risk`, `kalshi-gdp-stock-quarter`, `kalshi-fed-bill-lead` and `kalshi-cpi-gasoline-momentum`, each by its own spec.
- **Sizes:** as in `eight-sources-past-risk`. A member's size is its target volatility over the volatility of its daily returns so far. The targets are 1.1547% a year for each of the three Kalshi members, 1.3333% for company quality, futures and gold, and 2% for the rest.
- **Warm-up:** 365 days after a member's first position.
- **The pool:** a budget of 100% of the capital, and no regime gates.
- **The search:** 348 trials. The largest count in this family is the 251 of `eight-sources-futures-trend`. I also read the records of all 96 Kalshi strategies in the registry before I chose, and this pool is one more.
- **No other member, target or warm-up is tried.**

## Hindsight

- **I chose the new members with their records in view.** The rule of choice was one strategy for each kind of release that reads a price from outside Kalshi. For the Fed, it is the first rule on bill yields, and not a later revision with a better record. For consumer prices, it is the first rule on gasoline, and not its revision on the month's adjusted price. The gasoline rule still has one of the better records of the 96. So the spec sets `chosen_by_results: 2026-12-30`, and the verdict can't be above candidate.
- **The other eight were chosen with their records known too.**
- **I had seen no return of this pool**, and no correlation between the three Kalshi members.

## The result expected, and what refutes it

The comparison reads `eight-sources-past-risk` on the same data, at the same time and with the same code. It uses monthly returns over the bills, net of costs, from the first full month in which all three Kalshi members have a size.

Expected: a change in the monthly Sharpe ratio between -0.05 and +0.10, correlations near zero between the three, and a verdict of candidate, which is the cap. A gain this small can't be told from zero on about 50 months.

- **The claim is refuted** if the pool's monthly Sharpe ratio over those months is not above that of `eight-sources-past-risk`.
- **The mechanism is refuted** if the mean of the three correlations between the Kalshi members' monthly returns is above 0.2, or if the three together have a monthly Sharpe ratio in the pool that is not above the GDP member's alone.

The rules don't change after the test, whatever the result.

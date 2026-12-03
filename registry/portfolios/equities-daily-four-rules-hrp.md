# Four daily equity rules, under hierarchical risk parity

Draw `draw-1203113958`: an explore draw for a daily portfolio in the equities market. This thesis was written before any test.

The draw suggested `football-away-favourites`, `football-cod-overreaction-deciles` and `spy-intraday-momentum-confirm-timed`, with `hrp` weighting. None of the three trades equities at the daily horizon: the two football rules bet on football matches, and the SPY rule is hourly. So this portfolio keeps the suggested weighting and holds the registry's daily equities rules. There are four families of them, and the portfolio holds one member of each:

- `equity-turn-of-month` (SPY), which is alone in its family.
- `fomc-cycle-even-weeks` (SPY), the latest member added to the `pre-fomc-drift` family.
- `pead-sp100-sue` (the S&P 100), which is alone in its family.
- `vnq-real-yield` (VNQ), which is alone in its family.

As in `equities-hourly-clock-hrp`, the `pre-fomc-drift` member is the family's latest revision, not the one with the best result. Choosing a member by its result would be a selection that the trial count doesn't see.

## The claim

Four daily equity rules give one book whose Sharpe ratio over cash is higher than the best member's alone in the same run.

## The mechanism

Each rule holds equities for only part of the time, and holds bills for the rest:

- `equity-turn-of-month` holds SPY on the last trading day of each month and the first three of the next (about 18% of days).
- `fomc-cycle-even-weeks` holds SPY in weeks 0, 2, 4 and 6 of the FOMC cycle, counted from the day before each scheduled meeting (about half of the days).
- `pead-sp100-sue` holds in equal shares the top 10 S&P 100 members by positive standardised unexpected earnings, when there are any (about 22% mean gross exposure).
- `vnq-real-yield` holds VNQ while the 10-year TIPS yield is below its level 20 days before (about half of the days).

So the four rules are often in the market on different days, and they hold different things on the days that they overlap: SPY, single stocks after their earnings, and REITs.

The portfolio harness reads each sleeve's spread from its holdings now, applied to the trailing window of closes (`portfolios.weights`). A sleeve that holds only bills now has spread 0, so it gets weight 0. `commodities-hourly-minvar`, `futures-hourly-clock-hrp` and `equities-hourly-clock-hrp` found that this makes a windowed weighting act as a clock. Here, on a day when only one rule holds equities, the whole book goes to it. On a day when two or more hold, HRP splits the book between them by the inverse of each cluster's variance over the last 63 daily bars (a quarter). The two SPY rules hold the same asset, so their correlation is near 1 on the days that both hold. HRP puts them in one cluster, and the cluster shares the book with PEAD and VNQ.

Who loses: the counterparties of each member's edge, if it has one. The turn-of-month effect comes from investors whose cash arrives at the month's end (Lakonishok and Smidt 1988; McConnell and Xu 2008). The FOMC-cycle premium comes from investors who bear the risk of news from the Fed in the even weeks (Cieslak, Morse and Vissing-Jorgensen 2019). The earnings drift comes from investors who react too little to an earnings surprise (Bernard and Thomas 1989). The real-yield rule takes from REIT holders who don't sell when real yields rise (Banati, van Hofwegen, Wander and Tremblay 2015). This portfolio adds no edge. It holds each edge for more of the book's capital, and on the days that rules overlap, it spreads the risk.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: "Building Diversified Portfolios that Outperform Out-of-Sample", *The Journal of Portfolio Management* 42(4). Its tests are on simulated returns, so it states no sample end. It was published in 2016, before most of the data. The spec has no `source`, so the backtest has no split at a source's date.
- The members' sources, as their write-ups give them.

**A selection to declare.** These are the only four families in the registry that trade equities at the daily horizon, so I did not choose them from a larger set. But I know their results: `fomc-cycle-even-weeks` and `pead-sp100-sue` are `candidate`, with Sharpe ratios of +0.53; `equity-turn-of-month` and `vnq-real-yield` are `rejected`, with +0.28 and −0.14. So this test is not out of sample.

## The exact rule

- Holdings: `equity-turn-of-month`, `fomc-cycle-even-weeks`, `pead-sp100-sue` and `vnq-real-yield`, each with the parameters of its registered spec.
- Weighting: `hrp` over each sleeve's last 63 daily bars (`window: 63`). A sleeve in bills gets weight 0. When no sleeve has a positive spread, the weights fall back to equal.
- Horizon: `daily`, the horizon of the four holdings.
- Venue, tax and benchmarks: as the harness sets them for a portfolio: Interactive Brokers US stocks, the UK tax regime, `DTB3` for cash, buy-and-hold of the tickers, and each strategy alone.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash a little above the best member's, near +0.6, with a maximum drawdown smaller than SPY's. The book is in equities on more days than any one member is, so its volatility should be between that of the members and that of SPY.

The risk is the clock. On a day when only `vnq-real-yield` holds, the whole book is in VNQ, and that rule lost money over cash. On a day when only `pead-sp100-sue` holds, the whole book holds ten stocks, and that rule's costs took 73% of its gross Sharpe ratio. With the whole book in it, the costs can be larger, not smaller.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run.

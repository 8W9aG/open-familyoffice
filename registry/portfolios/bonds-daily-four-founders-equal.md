# Four daily bond rules, one of each family, equal weights

Draw `draw-1210133341`: an explore draw for a daily portfolio in the bonds market. This thesis was written before any test.

The draw suggested `commodity-futures-same-season-broad`, `crypto-mayer-multiple`, `emotion-anger-jump-21d`, `precious-metals-overnight-gld` and `treasury-curve-carry`, with `hrp` weighting. None of the five is a daily bond rule: `treasury-curve-carry` trades bonds, but it is monthly, and the other four trade commodities, crypto or equities. So this portfolio holds the registry's daily bond rules instead.

There are five families of daily bond rules. The portfolio holds the first unit of each family, the unit that the others revise, and not the member with the best result. Choosing a member by its result would be a selection that the trial count doesn't see. It leaves out one of the five:

- `tlt-post-auction` (TLT), the first unit of its family. `tlt-auction-cycle` revises it.
- `treasury-month-end` (IEF), the first unit of its family. `treasury-month-end-tlt` revises it.
- `ief-announcement-day` (IEF), the first unit of its family. `tlt-announcement-day` and `tlt-payroll-week-trend` revise it.
- `hyg-total-return-trend` (HYG), which is alone in its family.
- Left out: `vwehx-stale-nav-equity-lead` (VWEHX). Its own write-up says that it can't be traded as tested: Vanguard's frequent-trading policy bars a purchase into a fund within 30 days of a redemption from it. A portfolio that can go live must hold only rules that can trade.

**The weighting is `equal`, not the suggested `hrp`.** Four earlier portfolios (`commodities-hourly-minvar`, `futures-hourly-clock-hrp`, `equities-hourly-clock-hrp` and `equities-daily-four-rules-hrp`) found that a windowed weighting gives a sleeve in bills weight 0. So on a day when only one sleeve holds, the whole book holds that sleeve. Three of these four rules are in the market on 10% to 30% of days, so under `hrp` the book would mostly be one calendar rule at the size of the whole book. Equal weights read no variance, so each sleeve keeps a quarter of the book, in bills or not, as in `commodities-daily-trend-vix-equal`.

## The claim

Four daily bond rules, each with a quarter of the capital at all times, give one book whose Sharpe ratio over cash is higher than the best member's alone in the same run.

## The mechanism

Each rule holds bonds for part of the time, and bills for the rest:

- `tlt-post-auction` holds TLT for 5 calendar days after each 10-year, 20-year and 30-year Treasury auction (about 30% of days). Dealers who take the new supply sell it on to end investors in the days after, and the price recovers (Lou, Yan and Zhang 2013).
- `treasury-month-end` holds IEF over the last 3 weekdays of each month (about 14% of days). Bond index funds buy duration before each month's index rebalance (Hartley and Schwarz 2019).
- `ief-announcement-day` holds IEF over each payroll and PPI release day (about 10% of days). Bonds earn their premium over bills on the days of scheduled macro news (Jones, Lamont and Lumsdaine 1998).
- `hyg-total-return-trend` holds HYG while its total-return level is above its 20-day mean (about 64% of days). High-yield bonds trade rarely, so their marks follow news slowly (Choi, Kronlund and Oh 2022).

The three Treasury rules are calendar rules on different days of the month, so they overlap little. The fourth holds credit, not duration, and its risk is equity-like. So the four sleeves' returns should have low correlations. With fixed weights, the book's excess return is the mean of the four sleeves' excess returns, and its volatility is lower than the mean of their volatilities when the correlations are low. If each sleeve has a positive excess return over cash, the book's Sharpe ratio over cash can then be above each one's.

Who loses: the counterparties of each member's edge, if it has one: dealers who must sell auction supply, index funds that must buy duration at month end, investors who hold bonds only away from news days, and holders of high-yield funds whose prices lag. This portfolio adds no edge of its own. It spreads the risk across the four.

## The sources

- Maillard, Roncalli and Teïletche (2010), cited by `fx-daily-cross-asset-invvol` for the gain from combining sleeves with low correlation. This portfolio rests on that argument only, with fixed weights. The spec has no `source`, so the backtest has no split at a source's date.
- The members' sources, as their write-ups give them.

**A selection to declare.** These are the first units of four of the five daily bond families, so I did not choose them by result from a larger set. But I know the members' results: each is `rejected`. In their records, the daily Sharpe ratio is +0.026 for `tlt-post-auction`, +0.006 for `treasury-month-end`, −0.047 for `ief-announcement-day` and +0.021 for `hyg-total-return-trend`. So this test is not out of sample.

## The dependency graph

None of the four rules rests on an edge from the dependency graph, and this portfolio adds none. Each member's rule reads only a calendar or its own ticker's prices.

## The exact rule

- Holdings: `tlt-post-auction`, `treasury-month-end`, `ief-announcement-day` and `hyg-total-return-trend`, each with the parameters of its registered spec.
- Weighting: `equal`, so each sleeve has a quarter of the book on each day, in bills or not.
- Horizon: `daily`, the horizon of the four holdings.
- Venue, tax and benchmarks: as the harness sets them for a portfolio: Interactive Brokers US stocks, the UK tax regime, `DTB3` for cash, buy-and-hold of the tickers, and each strategy alone. Orders on IEF from the two IEF sleeves net out before costs.

## The result expected, and what refutes it

Expected: a Sharpe ratio over cash a little above the best member's alone, with a volatility and a maximum drawdown much smaller than those of buy-and-hold of TLT, IEF and HYG. The book's mean exposure to bonds should be about a third, the mean of the four sleeves' times in the market.

The risk: two of the four members have a negative or near-zero Sharpe ratio. A mean that holds them can be below the best member, even with low correlations. A sleeve whose excess over cash is negative pulls the book down by its full quarter.

Refuted if the portfolio's Sharpe ratio over cash is not higher than that of each member alone in the same run.

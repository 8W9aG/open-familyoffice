# High-yield bonds while the stock market is up on the year

Draw `draw-1223183629`: an explore draw for a monthly strategy in the bonds market. This thesis is committed before any test.

## The claim

At the start of each month, hold `VWEHX` (Vanguard High-Yield Corporate Fund) while `SPY`'s price is above its price 252 trading days earlier, and three-month Treasury bills otherwise. From 1994, this earns a higher Sharpe ratio than `VWEHX` bought and held, with a much smaller maximum drawdown.

## The mechanism

A high-yield bond is a claim on the same firms as their shares, and it behaves partly like a share. Both prices fall when the firms' assets lose value. The stock market is more liquid and has more analysts, so its price takes in news about earnings first. Defaults and downgrades come later, over the next quarters, and the bonds' holders reprice them slowly:

- Many holders keep bonds to earn the coupon, and trade seldom.
- Funds that must sell after downgrades and redemptions do so over months, not at once.

So a year in which stocks fell should be followed by weak returns on high yield. The holders who keep the bonds until the downgrades arrive lose to the rule.

This differs from the stale-price units. `vwehx-stale-nav-equity-lead` and `hyg-equity-lead` read `SPY` over 5 days and act daily or weekly, on a lag in the price of the fund itself. This rule reads a year and acts monthly, on slow news about credit. It should also trade far less, and costs were a main fault there.

## The sources

- Gebhardt, W. R., Hvidkjaer, S. and Swaminathan, B. (2005). Stock and bond market interaction: Does momentum spill over? *Journal of Financial Economics* 75(3). It reports that firms with high stock returns over the last year earn high bond returns in the next year. I cite it from memory, because this unattended run reads no web page. The spec's `source` gives its year, 2005. Its sample end was not read, so it isn't stated.

The source ranks single firms against each other, and its bonds are investment grade. This rule applies the idea to the whole market through time, and to high yield. That is my extension, and the source doesn't test it.

**Hindsight.** I chose this rule after I read the summaries of the registry's `VWEHX` and `HYG` units. Their results run to December 2026, and none of them reads a one-year stock return. I also know that the stock market fell for a year in 2001, 2002, 2008 and 2022, so I know roughly when the rule leaves. So no span is fully out of sample.

## What the dependency graph says

`VWEHX` has no report in `docs/tickers/`. In the build as of 2020-01-01, `SPY` predicts `VWEHX` at a lag of 2 days with a positive sign. The thesis agrees with that sign, but its horizon is a year, not two days. So the rule doesn't rest on the edge, and its spec sets no `edges`.

## The exact rule

- Ticker: `VWEHX`, from Yahoo Finance. Benchmark: `VWEHX` bought and held (the default).
- Read without trading: `SPY`, under `reads`.
- Rebalance: monthly, on daily bars.
- Parameter: `year: 252` bars, the source's one-year window. It isn't tuned, and no other window will be tried in this draw.
- Condition (`when`): `return(ticker(SPY), year) > $zero`.
- Sizing: `weights: equal`, `side: long`: all in `VWEHX` when the condition holds, all in bills otherwise.

## The result expected, and what refutes it

Expected: the rule holds `VWEHX` for 75% to 85% of the time. It is in bills for most of 2001 to early 2003, 2008 to autumn 2009 and 2022 to early 2023. Its main cost is a late return: it misses the first months of the rebound of 2009.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `VWEHX`'s.
- The maximum drawdown is more than two thirds of `VWEHX`'s.
- The mean excess return over `VWEHX` after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's 0.95 level.

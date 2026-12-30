# Sell fewer S&P 500 puts while the carry pair is turbulent

Draw `draw-1230230426`: an explore draw for a weekly strategy in the options market. This thesis is committed before any test.

## The claim

The Australian dollar in yen is the best-known carry pair: a high-rate currency held against a low-rate one. When its volatility is above its own normal level, investors who hold carry are cutting risk. The next weeks are then a bad time to be short puts on the S&P 500. So hold `CBOE-PUT` in full while the pair is calm, and at a smaller share as its volatility goes above normal. This earns a higher net Sharpe ratio than `CBOE-PUT` held.

## The mechanism

- **A sold put and a carry trade share one risk.** Both earn a small, steady premium, and both lose in the same crises. Funds that hold both may cut both when either one loses.
- **Currencies trade all day.** The pair moves in the Asian and European sessions, before New York opens. A shock that starts abroad can show there first.
- **It is a second reading of risk.** The volatility of the S&P 500 and the VIX already set the price of the put. The seller is paid more when they are high. The volatility of a currency pair is not a direct input to that price, so it may hold news that the premium doesn't pay for.
- **Who loses.** The seller who keeps a full position, and takes a premium set by stock volatility alone.

Against it:

- **It may be the same news.** Stock and currency volatility rise together in a crisis. Then this rule is a slow copy of `put-write-variance-managed`, which reads the index's own variance.
- **The premium is often best after a shock.** That unit's write-up found that `CBOE-PUT` earned most in moderate turbulence. A rule that cuts then gives up pay.
- **Currency volatility can be about currencies.** The Bank of Japan moved the yen in 2013, 2016, 2022 and 2024.
- **21 days look back.** The first fall of a crisis comes before the cut.

## The sources

- **Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012).** Carry Trades and Global Foreign Exchange Volatility. *Journal of Finance* 67(2). Reviewed in `docs/literature/carry-fx-volatility.md`. High-rate currencies lose when global currency volatility rises unexpectedly. Its data ends in August 2009, and the registry gives its publication as 2012-04-01. It relates the two in the same month. It does not test options on stocks, or a forecast.
- **Moreira, A. and Muir, T. (2017).** Volatility-Managed Portfolios. Reviewed in `docs/literature/volatility-managed-portfolios.md`. A position scaled down when its own variance is high earns more for each unit of risk. This rule borrows the scaling, and takes the volatility from another market.

The step from currency volatility to the sold put is this draw's own hypothesis. No source here states it.

**Hindsight.** I know that stocks fell in 2008, 2011, 2018, early 2020 and 2022, and that this pair fell hard in 2008 and in August 2024. I have read the summaries of all units on Cboe indices, and the result of `put-write-variance-managed`. I have computed no value of this signal, and no return on this rule.

## What the dependency graph says

`CBOE-PUT` and `USDJPY` have no report in `docs/tickers/`. `AUDUSD` has one, and this rule takes nothing from it. The draw suggests no edge. The thesis uses none.

## The exact rule

- Ticker: `CBOE-PUT`. Read without trading: `AUDUSD` and `USDJPY`. Benchmark: `CBOE-PUT` bought and held.
- Rebalance: weekly, on daily bars.
- The pair: `AUDUSD` times `USDJPY`.
- Signal: σ, the standard deviation of the pair's last 21 daily returns, and m, the median of σ over the last 252 days.
- Share: min(1, m / σ) in `CBOE-PUT`, and three-month Treasury bills for the rest. The book never levers up.
- Parameters: `month: 21`, the life of one put, and `year: 252`, so that a slow change in the pair's normal level drops out. `one: 1` only builds the product in the grammar. This draw will try no other value.
- Costs: the registry's roll cost and spread of the index.
- Family: its own. It revises no unit. `put-write-variance-managed` is the nearest neighbour, and it is a comparison below.

## The result expected, and what refutes it

Expected: a mean share of 85% to 92%, and below 50% only in 2008 and 2020. I expect a smaller drawdown than `CBOE-PUT`, and a Sharpe ratio within 0.08 of its. I expect the check on the excess over the benchmark to fail, because the book is never above 100%. The label may still be `candidate`, because `CBOE-PUT` itself beat bills.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of `CBOE-PUT` held.
- The maximum drawdown is no smaller than that of a constant share of `CBOE-PUT` with the rule's volatility.
- The rule is at or below the median of random timing with the same exposure.
- The net Sharpe ratio is at or below that of `put-write-variance-managed` over the days that both cover. Then the currency pair adds nothing to the index's own variance.

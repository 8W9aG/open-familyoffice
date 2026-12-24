# The option trend switch with a Treasury hedge, inverse-volatility weights

Draw `draw-1224081103`: an explore draw for a quarterly portfolio in the options market. This thesis was written before any test.

The draw suggested `sell-calls-uptrend-buy-puts-downtrend` and `football-cod-overreaction-favourites`, with `inverse_volatility` weighting. The weighting and the first member are the draw's own. The second suggestion is a monthly bet on football matches, so it would make the portfolio neither quarterly nor a hedge of stocks. I replaced it with a quarterly rule that is meant to hedge stocks. No portfolio in the registry holds an option rule yet.

## The members

- `sell-calls-uptrend-buy-puts-downtrend`: holds `CBOE-BXMD` (the S&P 500 with a 30-delta call sold each month) when `SPY` rose over 252 days, and `CBOE-PPUT` (the S&P 500 with a 95% put bought each month) otherwise. It is always in the market.
- `ief-stock-bond-hedge`: holds `IEF`, the 7–10 year Treasury fund, while its daily returns over the last 252 bars moved against `SPY`'s, and bills otherwise.

I chose the second member by what its rule does, and not by its result: it is the only quarterly strategy that holds Treasuries exactly while they offset stocks.

**Hindsight.** Each member's own result was known when this thesis was written. The option rule is a candidate, with a Sharpe ratio of +0.57 from 1994. The Treasury rule is rejected, with +0.22 from 2002, and it stayed in `IEF` through most of the fall of 2022. It is also well known that stocks and Treasuries moved in opposite directions for most of 2000 to 2021. I have not computed any return of the mix.

## The claim

From the first day that the Treasury rule holds `IEF`, the portfolio has a higher net Sharpe ratio over bills than the option rule alone, and a smaller maximum drawdown.

## The mechanism

- **The option rule limits its loss only in part.** It is always long stocks. A sold call pays a small premium against a fall, and a 95% put leaves the first 5% of each month's fall with the holder. Its own record shows a drawdown of 38%.
- **Treasuries can cover the rest, and they pay to wait.** When growth news moves both markets, a fall in stocks comes with a fall in yields, and `IEF` gains. A put costs its premium each month. A Treasury pays the term premium on average.
- **The gate looks for that state.** The hedge is held only while the last year's correlation is negative. When inflation news moves both markets, stocks and bonds fall together, and the gate should take the bonds out.
- **Inverse volatility gives the bond enough weight to matter.** `IEF` has less than half of the volatility of the option rule. With equal capital, stocks would make nearly all of the risk. With two assets, inverse volatility gives each the same share of the risk, whatever their correlation.

Who is on the other side: investors who can't use leverage hold more stocks than bonds, which leaves the safer asset with a higher return for its risk. Investors who want protection at any price buy index options.

**The weak point.** A member in bills has weight 0, so its capital moves to the other member. When the gate takes the bonds out, the portfolio is 100% in the option rule. So it holds the most stocks just when no hedge works. The gate is also about a year late, as 2022 showed.

## The sources

- Asness, Frazzini and Pedersen (2012), reviewed in `docs/literature/leverage-aversion-risk-parity.md`: weights in inverse proportion to volatility gave stocks and Treasuries a higher Sharpe ratio than the market or 60/40. Their sample ends in June 2010.
- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: with two assets, equal risk contributions are inverse volatility, whatever the correlation.
- Campbell, Sunderam and Viceira (2017), reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`: the covariance of stocks and Treasuries changes sign over time. Against the thesis, their model gives a lower term premium while bonds are a hedge.
- Israelov and Nielsen (2015), reviewed in `docs/literature/covered-calls-uncovered.md`: a covered call's downside beta is above its beta.

No source tests this combination, so there is no `after the source` split.

## What the dependency graph says

`CBOE-BXMD`, `CBOE-PPUT`, `IEF` and `SPY` have no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 hold none onto them. The portfolio uses no graph edge.

## The exact rule

- **Members:** the two strategies above, each with the parameters of its registered spec.
- **Weighting:** `inverse_volatility`, with `window: 252`. At each decision, a member's volatility is that of the positions it holds now, over the last 252 daily bars. The window is the one that both members already use. No other window is run.
- **Horizon:** quarterly, as for both members.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`), with the registry's roll cost of each Cboe index. Orders are netted across members before costs.

## The result expected, and what refutes it

The option rule can trade from 1994 and the Treasury rule from late 2003. Before that the portfolio is the option rule alone. So the claim is judged from the first day that the Treasury rule holds `IEF`, on the members' returns in the same run.

I expect these five things:

1. While both members are held, the mean weight of the Treasury rule is between 0.6 and 0.75.
2. The Sharpe ratio over bills on the claim's span is 0.05 to 0.25 above the option rule's.
3. The maximum drawdown on that span is below 30%.
4. The return a year is below that of the option rule, because there is no leverage.
5. From 2022 the portfolio's Sharpe ratio is below the option rule's.

The claim is refuted if, on its span, the Sharpe ratio over bills is not above the option rule's, or the maximum drawdown is not smaller. The rule will not change after the test, whatever the result.

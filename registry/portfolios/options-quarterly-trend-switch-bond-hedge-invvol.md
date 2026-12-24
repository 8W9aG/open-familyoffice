# The option trend switch with a Treasury hedge, inverse-volatility weights

Draw `draw-1224081103`: an explore draw for a quarterly portfolio in the options market. This thesis was written before any test.

The draw suggested `sell-calls-uptrend-buy-puts-downtrend` and `football-cod-overreaction-favourites`, with `inverse_volatility` weighting. The weighting and the first member are the draw's own. The second suggestion is a monthly bet on football matches, so it would make the portfolio neither quarterly nor a hedge of stocks. I replaced it with a quarterly rule that is meant to hedge stocks. No portfolio in the registry holds an option rule yet.

## In brief

- **Claim:** A Treasury hedge, held only while bonds move against stocks, gives the option trend switch a higher Sharpe ratio and a smaller drawdown.
- **Rule:** Each quarter, hold `sell-calls-uptrend-buy-puts-downtrend` and `ief-stock-bond-hedge` in inverse proportion to volatility over 252 days, with no capital for a rule in bills.
- **Result:** Sharpe +0.47 against buy-and-hold's +0.51 from 1986 to 2026, with a drawdown of 35% against 40%; candidate.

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

## The result

The test: `scripts/backtest_portfolios.py --only options-quarterly-trend-switch-bond-hedge-invvol`, once, so the ledger counts 1 trial. The data is as known at the time, from 1986-06-23 to 2026-12-23 (10,204 daily periods). The benchmark is the four tickers bought and held, `SPY` among them. The record is `backtests/portfolios/options-quarterly-trend-switch-bond-hedge-invvol.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.999 against the level 0.95, over 1 trial. That tests the return against bills, and a book that holds stocks for decades has a good chance to pass it. Two checks against a benchmark fail. StepM does not reject zero alpha. The monthly Sharpe ratio over bills, after costs and tax, is 0.040 below the benchmark's (one-sided p 0.82).

**The full record tests the thesis poorly.** The portfolio is in bills to April 1994, because `SPY` starts in 1993. It is the option rule alone to October 2003, because `IEF` starts in 2002. So its largest drawdown, 34.9% to March 2003, is the option rule's own. The thesis fixed the span to judge: from 2003-10-02, the first day that the Treasury rule holds `IEF` (5,844 periods).

The Sharpe ratios below are the mean daily return over bills, divided by its standard deviation and annualised. All rows are net of costs and come from the same record.

| From 2003-10-02 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+278.1%** | **+5.9%** | **7.6%** | **+0.56** | **−17.4%** |
| The option rule alone | +584.2% | +8.7% | 15.0% | +0.51 | −37.6% |
| The Treasury rule alone | +97.6% | +3.0% | 6.0% | +0.22 | −21.7% |
| The members at half each | +303.1% | +6.2% | 7.1% | +0.63 | −16.2% |
| The benchmark, with `SPY` | +527.5% | +8.2% | 12.1% | +0.57 | −35.6% |
| Bills (`DTB3`) | +51.9% | +1.8% | | | 0.0% |

The row of half each resets each day and pays no extra cost for that. It explains the result, and no choice was made from it.

**Did the thesis hold? Yes by its own test, but the gain in the Sharpe ratio is not separated from zero.**

- **The drawdown is less than half,** 17.4% against 37.6%. From 2007-10-09 to 2009-03-09 the portfolio lost 1.9% and the option rule 37.5%. From 2020-02-20 to 2020-03-23 it lost 7.0% against 32.3%.
- **The Sharpe ratio is higher by 0.05,** +0.556 against +0.509. The 95% interval of the gap is −0.28 to +0.37, from a circular block bootstrap with blocks of 21 days. So 23 years can't tell the two apart.

The five expectations:

| Expected | Result |
| --- | --- |
| Mean weight of the Treasury rule between 0.6 and 0.75, while both are held | Yes, 0.67 |
| Sharpe ratio 0.05 to 0.25 above the option rule's | **No**, just under the range, at 0.047 |
| Drawdown below 30% | Yes, 17.4% |
| Return a year below the option rule's | Yes, +5.9% against +8.7% |
| From 2022, a Sharpe ratio below the option rule's | Yes, +0.22 against +0.35 |

**The gain came before 2020.**

| Sharpe over bills | 2003 to 2009 | 2010 to 2019 | From 2020 |
| --- | ---: | ---: | ---: |
| **The portfolio** | **+0.50** | **+1.19** | **+0.31** |
| The option rule alone | +0.24 | +0.75 | +0.48 |
| The benchmark, with `SPY` | +0.16 | +0.96 | +0.56 |

In 2022 stocks and bonds fell together. The gate still read a negative correlation for the first three quarters, so the portfolio held about two thirds in `IEF`. Over the year it lost 14.9% against 15.6% for the option rule, so the hedge gave almost nothing.

**The weak point that the thesis named is real.** The gate was off for 19% of the days. On those days the portfolio is the option rule alone, with a volatility of 13.2% against 5.5% when both are held. The largest drawdown on the claim's span is one of those spells: 17.4% from February to April 2025, the same as the option rule's. The option rule had a Sharpe ratio of +0.71 on the days with the gate off, so the extra stocks paid in this sample. That is luck of the sample, and not something that the gate forecasts.

**The weighting did not help.** The same two members at half each had a higher Sharpe ratio (+0.63) and a smaller drawdown (16.2%). The gap to the portfolio is 0.07, with a 95% interval of −0.15 to +0.29. With half each, a member in bills keeps its capital in bills, so the risk does not jump when the gate closes. On the full record, the harness's own 1/N run agrees: +0.54 against +0.46 over bills, and a drawdown of 16.3% against 34.9%.

**Against holding the funds.** On the claim's span, the benchmark's Sharpe ratio is +0.57, the same as the portfolio's. So the two rules and the weighting add nothing that the four tickers held all the time do not give, except a smaller drawdown with less exposure to stocks.

**Costs.** Costs sum to 29% of capital over the 40 years, and take 1% of the Sharpe ratio before costs. The registry's roll costs come from quotes since 2008, so they are too low for the years before.

## What it had to do without

- **Treasury returns before 2002.** The stock–bond correlation was positive for most of the 1970s to the 1990s, and the hedge is tested only in the years that suit it. `ief-stock-bond-hedge` lists the total return history under `wanted`.
- **Option quotes before 2008.** `sell-calls-uptrend-buy-puts-downtrend` lists them under `wanted`.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover all four sources that the thesis cites. So I opened no literature issue. This was an unattended run, and no new source was read.

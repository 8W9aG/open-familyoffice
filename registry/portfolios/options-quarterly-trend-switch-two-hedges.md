# The option trend switch with a Treasury hedge and an inflation hedge, fixed weights

Draw `draw-1224110154`: a revise draw for a quarterly portfolio in the options market. It revises `options-quarterly-trend-switch-bond-hedge-invvol`, so it is the second trial of that line. This thesis was written before any test.

## In brief

- **Claim:** Fixed weights and a second hedge, for inflation news, raise the option portfolio's Sharpe ratio and cut its drawdown.
- **Rule:** Each quarter, hold half in the option trend switch, a quarter in a Treasury hedge and a quarter in commodities while inflation is high.
- **Result:** Sharpe +0.52 against the benchmark's +0.45 from 1986 to 2026, with a drawdown of 24% against 40%; candidate.

## What failed, and what this revision changes

`options-quarterly-trend-switch-bond-hedge-invvol` holds an option rule on the S&P 500 and a Treasury rule, in inverse proportion to volatility. It is a candidate. But its Sharpe ratio is only 0.05 above the option rule's, and the two funds and two indices held all the time do as well. Its write-up names two faults:

- **The capital of an idle hedge moves into stocks.** When the Treasury rule went to bills, the option rule got all of the capital. So the portfolio held the most stocks just when it had no hedge. Its largest drawdown on the claim's span, 17.4% from February to April 2025, is one of those spells.
- **There is no hedge for inflation news.** In 2022 stocks and bonds fell together. The portfolio lost 14.9%, about as much as the option rule.

This revision makes one change for each fault:

1. **The weights are fixed.** The option rule always has half of the capital. The hedges have the other half, and an idle hedge keeps its share in bills.
2. **The hedges' half is split between two rules.** `ief-stock-bond-hedge` keeps a quarter. `commodities-in-inflation` gets the other quarter.

## The members

- `sell-calls-uptrend-buy-puts-downtrend`, weight 0.50: `CBOE-BXMD` (the S&P 500 with a 30-delta call sold each month) after a year's rise in `SPY`, and `CBOE-PPUT` (the S&P 500 with a 95% put bought each month) after a fall.
- `ief-stock-bond-hedge`, weight 0.25: `IEF` while its daily returns over the last 252 bars moved against `SPY`'s, and bills otherwise.
- `commodities-in-inflation`, weight 0.25: `DBA`, `DBB`, `DBE`, `GLD` and `SLV` in equal shares while US CPI rose more than 3% over its last 12 monthly values, and bills otherwise.

I chose the third member by what its rule does: it is the first quarterly rule in the registry that holds real assets exactly while inflation is high. Its family has two later revisions, and I use the founder.

**Hindsight.** I read these results before I wrote this thesis:

- The parent's write-up shows the option rule and the Treasury rule at half each. On the claim's span, that mix had a Sharpe ratio over bills of +0.63 and a drawdown of 16.2%, both better than the parent's +0.56 and 17.4%. So the first change is already known to help on this sample, and it is no evidence here.
- `commodities-in-inflation` is rejected, with a Sharpe ratio of +0.14 and a drawdown of 47%, all of it from July to December 2008. So I know that the new hedge lost money at the same time as stocks in 2008.
- Commodities rose in 2021 and 2022, when stocks and bonds fell.

I have not computed any return of the three together. Only the second change is a real test, so the thesis sets it its own bar.

## The claim

1. **Against the parent:** on the parent's own span, from 2003-10-02, the portfolio has a higher net Sharpe ratio over bills and a smaller maximum drawdown.
2. **The new hedge:** on the same span, the portfolio's Sharpe ratio over bills is above that of the option rule and the Treasury rule at half each. Both mixes hold half in the option rule, so the gap comes only from the quarter that moves from Treasuries to commodities.

## The mechanism

- **Two kinds of news need two hedges.** When growth news moves the markets, a fall in stocks comes with a fall in yields, and Treasuries gain. When inflation news moves them, stocks and bonds fall together. Commodity prices are part of what inflation measures, so commodities can gain then.
- **The two gates look for the two states.** The Treasury rule holds bonds while they move against stocks. The commodity rule holds commodities while inflation is above 3%.
- **Fixed weights keep the risk from jumping.** An idle hedge earns bills, and the share of the option rule stays the same. The weights read no returns, so they fit nothing.

Who is on the other side: producers sell commodity futures to be rid of their price risk, and pay for it. Investors who hold nominal bonds for their income carry the inflation risk.

**The weak point.** Inflation lags the cycle. CPI was still above 3% in the second half of 2008, when commodities fell with stocks. In a deflationary crash that follows an inflation peak, the new hedge adds to the loss.

## The sources

- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: their commodity index had a correlation with inflation of 0.01 over a month and 0.45 over five years. Its monthly correlation with stocks was 0.05 up to 2004. Against the thesis, the authors' follow-up finds 0.52 with stocks from 2005 to 2014.
- Campbell, Sunderam and Viceira (2017), reviewed in `docs/literature/campbell-sunderam-viceira-bonds.md`: the covariance of stocks and Treasuries changes sign over time, and it is positive when inflation news is in charge.
- Israelov and Nielsen (2015), reviewed in `docs/literature/covered-calls-uncovered.md`: a covered call's downside beta is above its beta, so the option rule needs a hedge.

No source tests this combination, and a portfolio's spec has no `source` field, so there is no `after the source` split.

## What the dependency graph says

The reports `docs/tickers/CPIAUCSL.md` and `docs/tickers/GLD.md` say that the latest build has no usable edge from CPI or into `GLD`. `CBOE-BXMD`, `CBOE-PPUT`, `IEF`, `SPY`, `DBA`, `DBB`, `DBE` and `SLV` have no report. The portfolio uses no graph edge.

## The exact rule

- **Members and weights:** the three strategies above at 0.50, 0.25 and 0.25, each with the parameters of its registered spec. No other set of weights is run.
- **Horizon:** quarterly, as for each member.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`), with the registry's roll cost of each Cboe index. Orders are netted across members before costs.

## The result expected, and what refutes it

All figures are on the span from 2003-10-02, and the Sharpe ratios are over bills. I expect these five things:

1. The Sharpe ratio is above the parent's +0.56, by 0.02 to 0.10.
2. The Sharpe ratio is within 0.05 of the half-each mix's, on either side. My best guess is just below it, because the commodity rule earned little.
3. The maximum drawdown is larger than the parent's 17.4%, because of 2008. So I expect the first claim to fail on this point.
4. In 2022 the portfolio loses less than the parent's 14.9%, by at least 5 points.
5. The portfolio loses more than the parent from 2007-10-09 to 2009-03-09.

The first claim is refuted if the Sharpe ratio is not above the parent's, or the maximum drawdown is not smaller. The second is refuted if the Sharpe ratio is not above the half-each mix's. The parent is run again on the same store when its data differ. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only options-quarterly-trend-switch-two-hedges`, once, so the ledger counts 1 trial. The data is as known at the time, from 1986-06-23 to 2026-12-23 (10,204 daily periods). The benchmark is the members' tickers held from the start and reset each quarter. The record is `backtests/portfolios/options-quarterly-trend-switch-two-hedges.json`. The parent was run again on the same store, and its record did not change.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. StepM rejects a zero alpha, which it did not do for the parent. One check stops a better label: the monthly Sharpe ratio over bills, after costs and tax, is only 0.006 above the benchmark's (one-sided p 0.43). A portfolio's spec can't name its family (#1554), so the deflated Sharpe ratio counts 1 trial and not this line's 2.

**Did the thesis hold? No. Both claims are refuted.** The label tests the return against bills and the benchmark. The thesis tests it against the parent.

The table is on the claim's span, from 2003-10-02 (5,844 periods). The Sharpe ratios are the mean daily return over bills, divided by its standard deviation and annualised. The first two rows and the members are net of costs and before UK tax, from the two records. The two mixes reset each day and pay no extra cost for that.

| From 2003-10-02 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+293.5%** | **+6.1%** | **8.0%** | **+0.55** | **−24.0%** |
| The parent | +278.1% | +5.9% | 7.6% | +0.56 | −17.4% |
| Option rule and Treasury rule at half each | +303.1% | +6.2% | 7.1% | +0.63 | −16.2% |
| The same, with a quarter in bills in place of commodities | +273.5% | +5.8% | 7.1% | +0.58 | −16.6% |
| The option rule alone | +584.2% | +8.6% | 15.0% | +0.51 | −37.6% |
| The Treasury rule alone | +97.6% | +3.0% | 6.0% | +0.22 | −21.7% |
| The commodity rule alone | +78.9% | +2.5% | 12.1% | +0.12 | −47.4% |
| The benchmark | +380.8% | +7.0% | 11.8% | +0.48 | −35.9% |

- **Against the parent:** the Sharpe ratio is 0.005 lower, with a 95% interval of −0.30 to +0.30. The drawdown is larger. So the claim fails on both points.
- **The new hedge:** the Sharpe ratio is 0.075 below the half-each mix's, with an interval of −0.26 to +0.12. It is also 0.03 below the mix that keeps the quarter in bills (−0.21 to +0.14). So the commodity rule did worse here than bills did.

The intervals come from a circular block bootstrap with blocks of 21 days and 1,500 draws. All of them hold zero, so 23 years can't show that the new hedge hurts. They only fail to show that it helps.

The five expectations:

| Expected | Result |
| --- | --- |
| Sharpe ratio 0.02 to 0.10 above the parent's | **No**, 0.005 below |
| Sharpe ratio within 0.05 of the half-each mix's | **No**, 0.075 below |
| Drawdown larger than 17.4%, because of 2008 | Yes, 24.0%, from May 2008 to March 2009 |
| A loss in 2022 at least 5 points smaller than the parent's | Yes, −9.8% against −14.9% |
| A larger loss than the parent from 2007-10-09 to 2009-03-09 | Yes, −21.1% against −1.9% |

**The hedge worked in the state that it was built for, and failed in the other.**

| | Portfolio | Parent | Half each | Commodity rule |
| --- | ---: | ---: | ---: | ---: |
| 2008-07-02 to 2008-12-05 | −15.7% | +3.2% | +0.1% | −46.7% |
| 2020-02-20 to 2020-03-23 | −14.7% | −6.9% | −14.3% | +0.1% |
| 2022 | −9.8% | −14.9% | −14.4% | +5.9% |
| 2025-02-19 to 2025-04-08 | −8.7% | −17.3% | −8.7% | +0.6% |

- **2022 is the case for it.** The commodity rule gained 5.9% while the option rule lost 15.6% and the Treasury rule 14.1%.
- **2008 is the case against it.** The weak point that the thesis named is what happened. CPI was still above 3% when commodities fell with stocks, so the hedge lost 46.7% in five months.
- **The gain came late.** From 2020 the portfolio's Sharpe ratio is +0.50 against the parent's +0.31. From 2010 to 2019 it is +0.90 against +1.19, and up to 2009 it is +0.24 against +0.50.

**The first change does what it should.** In early 2025 the Treasury rule was in bills. The parent then held only the option rule and lost 17.3%. This portfolio kept half in bills and lost 8.7%. Fixed weights have a cost too: with both hedges held, the parent has about a third in the option rule, and this portfolio always has half. That explains its larger losses in 2008 and 2020, beside the commodity rule.

**When the hedges were held.** On the claim's span, the Treasury rule was in the market on 81% of the days and the commodity rule on 31%. Both were in bills on 6% of the days. While the commodity rule was in the market, its daily return had a correlation of +0.26 with the option rule and −0.06 with the Treasury rule. So it moved a little with stocks, which agrees with the follow-up to Gorton and Rouwenhorst and not with their first sample.

**The full record flatters the portfolio.** Its Sharpe ratio there is +0.52 against the parent's +0.47, and its drawdown 24.0% against 34.9%. Up to October 2003 the parent is the option rule alone, and this portfolio has half of it and bills. So the fall of 2000 to 2003 counts half as much here. That is less stock, and not a better hedge.

**Costs.** Costs sum to 25% of capital over the 40 years, and take 2% of the Sharpe ratio before costs. The registry's roll costs come from quotes since 2008, so they are too low for the years before.

**A note on the graph.** The suggested edges of the build as of 2020-01-01 hold edges onto `DBB` and `DBE`, from other series than CPI. The thesis did not say so. The portfolio uses none of them.

## What it had to do without

- **An inflation signal that turns faster than CPI.** The one loss that decides the result comes from a signal that lags. `ief-stock-bond-hedge` lists a survey of inflation forecasts under `wanted`.
- **A 12-month window without a gap.** CPI for October 2025 is missing, so some of the 12-value windows from then on span 13 months (`docs/tickers/CPIAUCSL.md`).
- **More than two inflation shocks.** The commodity funds start from 2004 to 2007. The span has one case for the hedge and one against it.
- **Option quotes before 2008.** `sell-calls-uptrend-buy-puts-downtrend` lists them under `wanted`.

The portfolio adds no `wanted` entry of its own.

## Literature

Reviews in `docs/literature/` cover all three sources that the thesis cites. So I opened no literature issue. This was an unattended run, and no new source was read.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.55% | +6.55% |
| Sharpe ratio, net | +0.519 | +0.520 |
| Maximum drawdown | -24.0% | -24.0% |
| Costs, of capital | 24.5% | 22.4% |
| Deflated Sharpe ratio | 1.000 | 1.000 |

The verdict does not change.

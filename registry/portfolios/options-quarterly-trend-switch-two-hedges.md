# The option trend switch with a Treasury hedge and an inflation hedge, fixed weights

Draw `draw-1224110154`: a revise draw for a quarterly portfolio in the options market. It revises `options-quarterly-trend-switch-bond-hedge-invvol`, so it is the second trial of that line. This thesis was written before any test.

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

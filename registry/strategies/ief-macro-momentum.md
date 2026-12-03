# Ten-year Treasuries when US macro momentum favours bonds

Draw `draw-1203021607`: an explore draw for a monthly strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** One-year trends in the US economy predict the next month's return of 10-year Treasuries.
- **Rule:** Each month, hold IEF when most of four macro themes point in favour of bonds, else bills.
- **Result:** Sharpe +0.19 against IEF's +0.18 from 2007 to 2026, with a drawdown of 11% against 25%, under decision rule version 6 (#1562); rejected.

## The claim

The one-year trends of the US economy predict the next month's return of 10-year Treasuries. At the start of each month, hold IEF (the 7-10 year Treasury ETF) when most of Brooks's four macro themes point in favour of bonds, and three-month bills otherwise. The book earns more over bills, for each unit of risk, than IEF bought and held.

## The mechanism

Brooks (2017) calls it macro momentum: markets underreact to slow trends in the economy, so prices keep moving the way the trend points. For government bonds every theme has the same sign. Rising growth and rising inflation push yields up, through inflation risk and higher real rates. A falling currency makes the country's debt less attractive to foreign holders. Policy tightening, seen as a rising 2-year yield, pushes the curve up. A rising stock market draws money away from safe assets. So each of these, when it runs the other way, is a signal to hold bonds. The ones who lose are the holders who wait for the central bank or the bond market to confirm a trend that the data already show.

## The sources

- Brooks, J. (2017). *A Half Century of Macro Momentum*. AQR Capital Management white paper, later in *The Journal of Portfolio Management*. Its Exhibit 1 gives the signs for government bonds: a 1-year change in the GDP growth forecast (−), in the CPI inflation forecast (−), a 1-year depreciation of the currency against an export-weighted basket (−), a 1-year change in the 2-year yield (−) and the 1-year equity market return (−). The business cycle theme is the average of its growth and inflation portfolios, and the themes have equal weights. Its sample runs from January 1970 to **December 2016** (its sample end), and the paper is dated **August 2017**; AQR's page gives 10 August 2017 as its publication day. The paper reports that macro momentum in government bonds earned only 0.9% a year over cash from 2010 to 2016, against 5.6% over the full sample.
- Moskowitz, Ooi and Pedersen (2012), `docs/literature/time-series-momentum.md`, for the price trend that Brooks sets beside macro momentum.

## The exact rule

- Ticker: IEF, the nearest listed fund to the paper's 10-year bonds. SPY is listed only so that the rule can read its return, and a when-clause false on SPY keeps it out of the book (#1411).
- Horizon: monthly.
- Datasets, each read as known at the time from FRED's vintages:
  - Growth, `g`: unemployment above its value 12 monthly releases before, `series(fred.UNRATE) > lag(series(fred.UNRATE), months)`. A rise in unemployment stands in for a fall in the growth forecast: there is no free consensus forecast.
  - Inflation, `i`: CPI's 12-month change below the same change a year before, `return(series(fred.CPIAUCSL), months) < lag(return(series(fred.CPIAUCSL), months), months)`. This is the paper's own definition before 1990: the change in realised inflation.
  - Trade, `t`: the nominal broad dollar index above its value 252 daily observations before, `series(fred.DTWEXBGS) > lag(series(fred.DTWEXBGS), days)`. Its vintages start in 2006, so the test starts in 2007.
  - Monetary policy, `m`: the 2-year yield below its value 252 daily observations before, `series(fred.DGS2) < lag(series(fred.DGS2), days)`.
  - Risk sentiment, `r`: SPY's return over 252 daily bars below 0, `return(ticker(SPY), days) < $zero`.
- Vote: business cycle counts half for each of `g` and `i`; the other three count one each. Hold IEF when the vote is above 2 of 4. That is: `t`, `m` and `r` all true, or two of them true with `g` or `i` true. A tie holds bills.
- Parameters: `months: 12`, `days: 252`, `zero: 0`, `one: 1`. All come from the paper's 1-year lookback, none fitted.
- Sizing: equal weights, long only, so the whole book is in IEF or in bills.
- Benchmark: IEF bought and held.
- Source: Brooks (2017), sample end 2016-12-31, published 2017-08-10. The backtest splits there.

The paper trades long and short, across ten countries, with each theme scaled to 10% volatility. This rule is one country, long or bills, and has no scaling.

## The result expected, and what refutes it

Expected: the rule is in bills through 2022, when the 2-year yield, inflation and the dollar all rose, and in IEF through 2008 and 2020. A net Sharpe ratio over bills above IEF's, and a smaller drawdown. The paper's own weak 2010-2016 bond result says the edge may be small.

Refuted if the mean excess over IEF, net of costs and tax, is at or below 0, or the deflated Sharpe ratio is below the harness's level of 0.95. The `after the source` check tests 2017 on, out of the paper's sample.

## The result

The test: `scripts/backtest.py ief-macro-momentum`, on Yahoo's daily prices from 2007-01-04 to 2026-12-02 (5,010 periods). The test starts in 2007 because the dollar index's vintages start in 2006 and the rule needs a year of them. The FRED series are read as known then, idle cash earns the three-month bill rate, and the run uses UK tax. The Sharpe ratios are a year's and over bills, as the harness shows them.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/ief-macro-momentum.json`) has a DSR of 0.803, against 0.996 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.996 against the level 0.95, over 1 trial, and StepM rejects a zero alpha at a family-wise error of 10%. It is not a paper trade: its mean excess over IEF, after costs and tax, is −0.000007 a period, which is about zero but not above it.

| Metric | This rule, net | IEF bought and held |
| --- | --- | --- |
| A year | +2.3% | +2.7% |
| Volatility | 4.0% | 6.9% |
| Sharpe ratio, over bills | +0.19 | +0.18 |
| Max drawdown | −10.6% | −24.5% |
| Time in IEF | 27.2% | 100% |

**Did the thesis hold?** Only in part. The Sharpe ratio is above IEF's by 0.01, and the drawdown is less than half of IEF's, as the thesis expected. But the refutation test was a mean excess over IEF at or below 0, and the mean excess is −0.000007 a period. So the rule earned IEF's return with less risk, not more return.

- **2022 went as expected.** The rule held bills nearly all year and made +2.0%, against IEF's −15.4%. In 2024 and 2026 it also beat IEF: +3.9% against −1.2%, and +3.6% against −3.2%.
- **It missed the rallies of falling yields.** In 2011 it made −1.1% against IEF's +15.2%. In 2014 it made 0.0% against +8.7%, and in 2020 it made −0.7% against +9.8%. In those years stocks were rising, so the risk theme voted against bonds, and too few other themes voted for them.
- **After the source.** After the paper's sample end, 2016-12-31, there are 2,493 periods. There, the rule's Sharpe ratio, as the `out of sample` section computes it, is +0.82 against IEF's +0.11. The mean excess is +0.007% a period. Before that date, it was −0.011% a period. So the edge was out of the paper's sample, and it came mostly from 2022 to 2026.

## What it had to do without

- **Forecasts.** The paper uses Consensus Economics forecasts of GDP growth and CPI inflation from 1990. This rule uses realised CPI inflation, which is the paper's own definition before 1990. It uses the change in unemployment in place of growth, because no free series gives a consensus growth forecast as it was known at the time.
- **The dollar's history.** The broad dollar index's vintages start in 2006, so the test misses 2002 to 2006 of IEF.
- **Breadth and scaling.** The paper trades 10 countries long and short and scales each theme to 10% volatility. This rule is one country, long or bills. A single 10-year bond market, with 20 years of data, makes the test weak.

## Wanted

- `philadelphia-fed-spf`: the Survey of Professional Forecasters' real GDP and CPI forecasts as each was published, to replace the realised proxies with the paper's forecast changes.
- `fed-gsw-treasury-curve`: zero-coupon yields from 1961, to make a 10-year bond return from before IEF and to test the rule over the paper's own decades.

## Literature issues

- #1541: Brooks (2017), *A Half Century of Macro Momentum*.

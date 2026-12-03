# Ten-year Treasuries when US macro momentum favours bonds

Draw `draw-1203021607`: an explore draw for a monthly strategy in the bonds market. This thesis was written before any test.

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

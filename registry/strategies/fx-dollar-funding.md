# Dollar funding: hold the dollar while financial commercial paper is above its trend

Draw `draw-1208190541`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

The amount of short-term dollar funding forecasts the dollar. When US financial commercial paper outstanding is above its trend, the dollar rises against foreign currencies over the next quarter. When it is below its trend, foreign currencies earn more than the dollar. At the start of each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all short when financial commercial paper is above its three-year mean, and all long when it is below. The net Sharpe ratio is above 0 and above that of the four pairs bought and held.

This is a time-series bet on the dollar against all four currencies at once, as `fx-dollar-carry` is. Its signal is a quantity of funding, not a rate gap. No strategy in the registry reads commercial paper.

## The mechanism

Banks and dealers fund themselves with short-term dollar debt. When this funding is easy, they borrow more and take more risk. Foreign currencies are risky assets for an investor who borrows dollars, so the premium on them is then small, and the dollar rises afterwards. When funding dries up, banks must cut risk. The premium on foreign currencies is then large, and the investor who still holds them is paid for it. Those who lose are the banks that sell foreign currencies when their funding shrinks, and the investors who buy them at a small premium when funding is easy.

## The sources

- Adrian, Etula and Shin (2015), "Risk Appetite and Exchange Rates", Federal Reserve Bank of New York Staff Report 361, January 2009, revised December 2015. The abstract, the data section and the forecasting sections were read in the revised version. It says that "the sign of the forecasting relationship for commercial paper is the same for all countries: higher funding liquidity forecasts a dollar appreciation". It finds "no evidence of a structural break for commercial paper" after 2007, but finds one for dealers' repos. That is why this rule reads commercial paper alone. The explanatory power of its two funding variables together rises from 4.4% at a month to 9.1% at a quarter. **Sample: January 1993 to December 2014, so the sample end is 2014-12-31. Published: December 2015**, the date of the revision that was read. The paper's own forecasts aren't evidence here.
- `fx-dollar-carry`: the same four pairs, all long or all short on the average rate gap; rejected.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD and NZDUSD, each with its quoted spread, its two short rates as carry (#1081) and IBKR's FX commission (#1189). Each one quotes the foreign currency in dollars, so a long position is long the foreign currency.
- Horizon: quarterly, on daily bars.
- Signal: FRED's `FINCP`, financial commercial paper outstanding, weekly and seasonally adjusted, read as known at the bar. The score is its mean over the last `trend` = 156 weekly values less its last value. So the score is below 0 when funding is above its trend.
- Sizing: `side: sign`, equal weights. All four pairs have the same score, so all four are short when funding is above its trend, and all four long when it is below.
- Benchmark: the default, the four pairs bought and held in equal shares.
- Source split at 2014-12-31.

The paper removes a linear time trend from the log of the series, estimated only on the data before each date. The grammar has no linear trend, so the rule uses a trailing mean. `FINCP` starts in January 2001 and the pairs' history starts in December 2003. A mean of three years is the longest whole number of years that loses almost none of the pairs' history. The window was set for that reason, before any test, and no other window will be tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0.1 to 0.3, above 0 and above the benchmark's. The rule should be short the foreign currencies while commercial paper grew before 2007, and long after its collapse in 2008. A trailing mean follows a fall slowly, so it may hold the foreign currencies for years after 2008. The signal has few independent changes of sign, so the test has little power.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, if the deflated Sharpe ratio is below the harness's level, or if the mean excess over the benchmark after 2014-12-31 is not above 0.

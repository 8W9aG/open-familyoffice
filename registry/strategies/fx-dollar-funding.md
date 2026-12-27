# Dollar funding: hold the dollar while financial commercial paper is above its trend

Draw `draw-1208190541`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The dollar rises after short-term dollar funding is easy, and falls after it dries up.
- **Rule:** Each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all short when US financial commercial paper is above its three-year mean, else all long.
- **Result:** Sharpe +0.20 against the four pairs' buy and hold's +0.03 from 2004 to 2026, with a drawdown of 24% against 29%; rejected.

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

## The result

The harness says **rejected**. It ran on 2004-01-02 to 2026-12-07, 5,967 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. It held a position all the time, with a mean gross exposure of 97%. This was the only run of the rule: no other window or series was tried.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +93.7% | +36.6% |
| Return a year | +2.9% | +1.4% |
| Volatility | 9.1% | 9.1% |
| Sharpe ratio | +0.16 | -0.00 |
| Max drawdown | -20.8% | -30.7% |

- Deflated Sharpe ratio 0.784 over 1 trial, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Tax: the rule holds shorts, which the tax rules here don't cover, so the result is before tax: failed.
- Mean excess over the benchmark after costs: +0.000059 a period: passed.
- The look-ahead oracle was caught. Costs take 14% of the Sharpe ratio before costs. The beta to the benchmark is -0.04.

**After the source (split at 2014-12-31, the sample end).** Before the split, 2,860 periods: Sharpe ratio +0.47 against the benchmark's +0.34, mean excess +0.000050 a period. After the split, 3,107 periods: Sharpe ratio +0.24 against the benchmark's +0.03, mean excess +0.000067 a period. So the mean excess over the benchmark stayed above 0 after the source's date.

**The thesis did not hold by its own test.** It said that a deflated Sharpe ratio below the harness's level refutes it, and 0.784 is below 0.95. The other conditions held: the net Sharpe ratio is above 0, above the benchmark's and in the expected range, and the excess after the source is above 0. So the result has the paper's sign, but it is too small to tell from luck.

**The signal's history.** A separate calculation of the signal on the first day of each quarter, after the test, gives 92 quarters. The rule is long the dollar in 56 of them and long the foreign currencies in 36, with 22 changes of side. It is long the dollar from July 2004 to September 2008, and mostly long the foreign currencies from April 2009 to December 2012. In many quarters after 2012, the commercial paper is within 3% of its mean, so a small move sets the side of the whole book. A band around the mean would be a new trial in this family, with the hindsight of this table.

## What it had to do without

- **The values before 2010 are revised values.** ALFRED's first vintage of `FINCP` is of 15 January 2010. Before it, the harness gives each value an estimated release, two days after its date, but the value itself is the one in that first vintage. The seasonal factors in it used later data. So the signal before 2010 isn't exactly what a trader saw.
- **A trailing mean, not the paper's trend.** The paper removes a linear trend, estimated from 1993, from the log of the series.
- **Commercial paper alone.** The paper also reads dealers' overnight repos, whose sign changed after 2007.
- **Four pairs, not the paper's 23 currencies.** The grammar gives every ticker the same score, and can't flip it for USDJPY, USDCAD and USDCHF. AUDUSD starts later than the other three, so buy and hold has only those three.
- **Bad prices in EURUSD.** The harness warns of suspect bars in Yahoo's EURUSD in 2008, such as a move of +17.3% on 8 December 2008 and -13.4% the next day. They raise the volatility of the strategy and of its benchmark.

## Literature

- Issue #2245: Adrian, Etula and Shin (2015).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.24% | +3.22% |
| Sharpe ratio, net | +0.201 | +0.199 |
| Maximum drawdown | -24.2% | -24.2% |
| Costs, of capital | 2.6% | 3.1% |
| Deflated Sharpe ratio | 0.824 | 0.822 |

The verdict does not change.

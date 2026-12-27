# Dollar yield slope: hold the dollar while the US yield curve is flat

Draw `draw-1208200223`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The dollar earns more than foreign currencies after the US yield curve is flat, and less after it is steep.
- **Rule:** Each month, hold USDCAD, USDCHF and USDJPY all long when the ten-year less three-month Treasury spread is below its five-year mean, else all short.
- **Result:** Sharpe +0.21 against buy and hold's +0.17 from 1996 to 2026, with a drawdown of 25% against 28%; rejected.

## The claim

The slope of the US yield curve forecasts the dollar. After the curve is flat against its own recent past, the dollar earns more than foreign currencies. After it is steep, the dollar earns less. At the start of each month, hold USDCAD, USDCHF and USDJPY all long when the ten-year less three-month Treasury spread is below its five-year mean, and all short when it is above. The net Sharpe ratio is above 0 and above that of the three pairs bought and held.

This is a time-series bet on the dollar, as `fx-dollar-carry` and `fx-dollar-funding` are. Its signal is the shape of the curve, not a gap of short rates or a quantity of funding. No currency strategy in the registry reads a long yield.

## The mechanism

A flat curve says that the market expects weak US growth. The dollar is then a poor hedge, since it loses value in the states where output is low. So an investor wants a premium to hold it, and the dollar earns that premium afterwards. A steep curve says the opposite, and the premium is small. Those who lose are the investors who sell the dollar when growth looks weak, and who buy it back when growth looks strong.

Part of the return can be carry. The curve is often flat when the US short rate is high, and a long dollar position then earns the rate gap over the yen and the franc.

## The sources

- Chen and Tsang (2013), "What Does the Yield Curve Tell Us About Exchange Rate Predictability?", Review of Economics and Statistics 95(1), 185-205. Parts of the authors' version of June 2011 were read: the abstract, the introduction, the data section, and the parts of the results on Japan and on the interpretation. It says: "When the domestic yield curve shifts down or becomes steeper by one percentage point relative to the foreign one, home currency can depreciate by 3-4 percent over subsequent months." The effect is strong for the yen and weakest for the Canadian dollar. A footnote says that in rolling out-of-sample forecasts its model "does not consistently outperform" the random walk. **Sample: the main one is August 1985 to July 2005, and a second one is January 1991 to May 2011. So the sample end is 2011-05-31. Published: 2013.**
- `bond-futures-term-spread`: the same spread against the same five-year mean, on Treasury bond futures. The window comes from there.

## The exact rule

- Tickers: USDCAD, USDCHF and USDJPY, each with its quoted spread, its two short rates as carry (#1081) and IBKR's FX commission (#1189). Each one quotes the dollar in the foreign currency, so a long position is long the dollar.
- Horizon: monthly, on daily bars.
- Signal: FRED's `T10Y3M`, the ten-year less the three-month Treasury yield, daily, read as known at the bar. The score is its mean over the last `window` = 1,260 daily values, about five years, less its last value. So the score is above 0 when the curve is flat.
- Sizing: `side: sign`, equal weights. All three pairs have the same score, so all three are long or all three are short.
- Benchmark: the default, the three pairs bought and held in equal shares.
- Source split at 2011-05-31.

The paper reads the US curve relative to each foreign curve. This rule reads the US curve alone, because the registry has no foreign long yields. The paper's pound is left out: GBPUSD quotes the dollar the other way round, and the grammar gives every ticker the same score. USDCHF isn't in the paper. It is here as a third pair quoted with the dollar first. The window was set before any test, and no other window will be tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0.0 to 0.3. The signal changes side only a few times in a rate cycle, so the test has little power.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, if the deflated Sharpe ratio is below the harness's level, or if the mean excess over the benchmark after 2011-05-31 is not above 0.

## The result

The harness says **rejected**. It ran on 1996-11-01 to 2026-12-07, 7,825 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. It held a position all the time, with a mean gross exposure of 85%. This was the only run of the rule: no other window or series was tried.

| | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Total return | +188.0% | +328.7% | not recorded |
| Return a year | +3.6% | +5.0% | +2.3% |
| Volatility | 6.6% | 11.6% | not recorded |
| Sharpe ratio | +0.22 | +0.28 | +0.04 |
| Max drawdown | -21.4% | -33.3% | -33.2% |

Yahoo's USDCAD and USDCHF start in September 2003. So buy and hold is USDJPY alone, from 1996, and 1/N holds each pair from its listing. The verdict reads buy and hold.

- Deflated Sharpe ratio 0.884 over 1 trial, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Mean excess over the benchmark after costs: -0.000068 a period: failed.
- Tax: the rule holds shorts, which the tax rules here don't cover, so the result is before tax: failed.
- The look-ahead oracle was caught. Costs take 6% of the Sharpe ratio before costs. The beta to the benchmark is +0.04.

**After the source (split at 2011-05-31, the sample end).** The Sharpe ratios of the split don't subtract the bill rate, so they are higher than those in the table.

| | To 2011-05-31 | After it |
| --- | --- | --- |
| Periods | 3,782 | 4,043 |
| Sharpe ratio, net | +0.75 | +0.38 |
| The benchmark's Sharpe ratio | +0.21 | +0.87 |
| Mean excess over the benchmark, a period | +0.009% | -0.021% |

So the edge over the benchmark did not hold after the source's date.

**The thesis did not hold.** Three of its four refutation tests refute it: the Sharpe ratio is below the benchmark's, the deflated Sharpe ratio is below the level, and the mean excess after the source is below 0. The fourth did not: the net Sharpe ratio is above 0, and in the expected range. The rule did beat 1/N, but the thesis named the pairs bought and held, and 1/N isn't a reason to change the test now.

**The signal's history.** A separate calculation of the signal on the first day of each month, after the test, gives 362 months. The rule is long the dollar in 224 of them and short in 138, with 21 changes of side. Many of these changes are short reversals near the mean, in 1999 and 2000, 2011, 2013 and 2025. The long spells are few: short from May 2001 to December 2004 and from February 2008 to September 2011, long from June 2014 to January 2021, short from February 2021 to July 2022, and long from August 2022 to December 2024. So the test rests on about two rate cycles in each half. The calculation uses the newest values of the series and a lag of two days, so a month near the mean can differ from the harness's.

## What it had to do without

- **The foreign yield curves.** The paper's signal is the slope of one curve relative to the other. The registry has the foreign three-month rates but no foreign ten-year yields, so this rule can't see a foreign curve that steepens with the US one. The `wanted` list names the series.
- **The pound.** It is one of the paper's three currencies. The grammar gives every ticker the same score, and can't flip it for GBPUSD.
- **Two of the three pairs before September 2003.** Until then the book is USDJPY alone.
- **Part of the carry.** The rates of USDJPY weren't known yet in 1,451 of its 7,825 held periods, so it has no carry there. This affects the strategy and its benchmark.
- **Recorded release dates before 2014.** ALFRED's first vintage of `T10Y3M` is of January 2014. Before it, the harness gives each value an estimated release. Market yields are seldom revised, so the effect should be small.
- **Clean prices in USDJPY.** The harness warns of suspect bars in 2008, such as a move of +17.7% on 8 December 2008 and -15.5% the next day. They raise the volatility of the strategy and of its benchmark.

## Literature

- Issue #2270: Chen and Tsang (2013).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.78% | +3.78% |
| Sharpe ratio, net | +0.212 | +0.212 |
| Maximum drawdown | -25.5% | -25.5% |
| Costs, of capital | 7.0% | 7.3% |
| Deflated Sharpe ratio | 0.878 | 0.877 |

The verdict does not change.

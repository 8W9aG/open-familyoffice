# Dollar yield slope: hold the dollar while the US yield curve is flat

Draw `draw-1208200223`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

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

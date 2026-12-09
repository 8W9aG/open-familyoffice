# The dollar and US industrial production: hold foreign currencies while US output growth is low

Draw `draw-1209023246`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## The claim

The premium for holding foreign currencies against the dollar is high when the US economy is weak. When the 12-month growth of US industrial production is below its own ten-year mean, foreign currencies earn more than the dollar over the next quarter. When it is above, the dollar earns more. At the start of each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all long when growth is below its mean, and all short when it is above. The net Sharpe ratio is above 0 and above that of the four pairs bought and held.

This is a time-series bet on the dollar against all four currencies at once, as `fx-dollar-carry` and `fx-dollar-funding` are. Its signal is the US business cycle, not a rate gap or a quantity of funding. No currency strategy in the registry reads industrial production.

## The mechanism

In a US downturn, US investors want more pay for each unit of risk. A foreign currency bought with dollars is a risky asset for them, because the dollar tends to rise when things get worse. So its expected return must be high in a downturn and low in a boom. The investor who buys foreign currencies while US output is weak bears the risk that the downturn gets worse, and is paid for it. Those who lose are the investors who go back to the dollar in a downturn whatever its price, and those who buy foreign currencies in a boom, when the premium is small.

## The sources

- Lustig, Roussanov and Verdelhan (2014), "Countercyclical currency risk premia", *Journal of Financial Economics* 111(3), 527–553. The introduction and section 6 were read in the published version. Its regression forecasts the excess return of a basket of foreign currencies from the 12-month change of US industrial production and the average forward discount. It says: "All the estimated slope coefficients on industrial production are negative and, for horizons of three months and above, strongly statistically significant." In its Table 10, the t-statistics for the developed basket at three months are only 1.66 and 1.28 in size, by its two methods, and at 12 months 3.39 and 2.15. So the evidence at this rule's horizon is weaker than that sentence. It says that vintage data give very similar results. **Sample: November 1983 to June 2010, so the sample end is 2010-06-30. Published: 2014** (volume 111; online on 19 December 2013). The paper's own forecasts aren't evidence here.
- `fx-dollar-carry`: the same paper's main rule, the average rate gap, on the same four pairs; rejected. Its result was known when this thesis was written.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD and NZDUSD, each with its quoted spread, its two short rates as carry (#1081) and IBKR's FX commission (#1189). Each one quotes the foreign currency in dollars, so a long position is long the foreign currency.
- Horizon: quarterly, on daily bars.
- Signal: FRED's `INDPRO`, monthly and seasonally adjusted, read as known at the bar. Growth is its change over `year` = 12 monthly values. The score is the mean of growth over the last `cycle` = 120 monthly values less the last growth. So the score is above 0 when growth is below its mean.
- Sizing: `side: sign`, equal weights. All four pairs have the same score, so all four are long or all four are short.
- Benchmark: the default, the four pairs bought and held in equal shares.
- Source split at 2010-06-30.

The paper's regression has an intercept, so it compares growth with its mean over the sample. The trailing mean takes the intercept's place with no later data. Ten years is about one full business cycle, so the mean holds both a boom and a downturn. The window was set for that reason, before any test, and no other window will be tried. The rule leaves out the forward discount, the paper's other predictor, because `fx-dollar-carry` tests it.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0.1 to 0.3, above 0 and above the benchmark's. The rule should be long foreign currencies after the falls in output of 2008–2009 and 2020. The danger is the start of a crisis: output falls, the rule buys foreign currencies, and the dollar still rises. There are few US downturns from 2004 on, so the test has little power.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, if the deflated Sharpe ratio is below the harness's level, or if the mean excess over the benchmark after 2010-06-30 is not above 0.

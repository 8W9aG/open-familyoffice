# The dollar and US industrial production: hold foreign currencies while US output growth is low

Draw `draw-1209023246`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Foreign currencies earn more than the dollar after US output growth is low, and less after it is high.
- **Rule:** Each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all long when 12-month US industrial production growth is below its ten-year mean, else all short.
- **Result:** Sharpe +0.04 against the four pairs' buy and hold's +0.04 from 2003 to 2026, with a drawdown of 33% against 29%; rejected.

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

## The result

The harness says **rejected**. It ran on 2003-12-02 to 2026-12-08, 5,990 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. It held a position all the time, with a mean gross exposure of 97%. This was the only run of the rule: no other window or series was tried.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +51.3% | +42.4% |
| Return a year | +1.8% | +1.5% |
| Volatility | 8.9% | 8.7% |
| Sharpe ratio | +0.04 | +0.01 |
| Max drawdown | -30.5% | -30.7% |

- Deflated Sharpe ratio 0.584 over 1 trial, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Tax: the rule holds shorts, which the tax rules here don't cover, so the result is before tax: failed.
- Mean excess over the benchmark after costs: +0.000011 a period: passed.
- The look-ahead oracle was caught. Costs take 10% of the Sharpe ratio before costs. The beta to the benchmark is 0.02.

**After the source (split at 2010-06-30, the sample end).** Before the split, 1,710 periods: Sharpe ratio +0.07 against the benchmark's +0.43, mean excess -0.00015 a period. After the split, 4,280 periods: Sharpe ratio +0.34 against the benchmark's +0.11, mean excess +0.000075 a period. So the mean excess over the benchmark was above 0 after the source's date, and below 0 before it. The split's Sharpe ratios don't take off the bill rate, so they are higher than the table's.

**The thesis did not hold.** It said that a deflated Sharpe ratio below the harness's level refutes it, and 0.584 is below 0.95. The net Sharpe ratio is above 0 and above the benchmark's, but both gaps are too small to tell from luck, and +0.04 is below the expected range of 0.1 to 0.3. The span after the source has the paper's sign, which is weak support.

**The side in each quarter.** This was worked out after the test, from the recorded daily returns: the rule is long in a quarter when its returns move with the benchmark's. It is long the foreign currencies in 37 of 93 calendar quarters and short in 56, with 13 changes of side. The first and last quarters are partial. The danger that the thesis named came true. The rule was long from the third quarter of 2007 to the first of 2010, and lost 11.4% and 9.8% in the last two quarters of 2008. It then gained 12.8% in the second quarter of 2009. In 2020 it lost 7.7% in the first quarter and gained in each of the next three. A rule that waits for the dollar to stop rising would be a new trial in this family, with the hindsight of this paragraph.

## What it had to do without

- **The US part of output growth.** The paper finds that the forecast lies mostly in the part of US growth that other countries don't share. The registry has no foreign industrial production, so the rule reads total US growth. The `wanted` entry in the spec asks for it.
- **The paper's regression.** The rule reads only the sign of growth against its trailing mean, not the size, and it leaves out the forward discount.
- **The paper's best horizon.** The forecast is strongest at 12 months, and this rule decides again each quarter.
- **Four pairs, not the paper's developed basket.** The grammar gives every ticker the same score, and can't flip it for USDJPY, USDCAD and USDCHF. AUDUSD starts later than the other three, so buy and hold has only those three.
- **The paper's years before 2003.** The pairs' history starts in December 2003, so the test holds only two large US downturns.

## Literature

- Issue #1506, already open, covers Lustig, Roussanov and Verdelhan (2014). No other source was used.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.76% | +1.75% |
| Sharpe ratio, net | +0.040 | +0.039 |
| Maximum drawdown | -33.4% | -33.4% |
| Costs, of capital | 2.6% | 2.7% |
| Deflated Sharpe ratio | 0.499 | 0.496 |

The verdict does not change.

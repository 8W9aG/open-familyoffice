# The dollar carry trade: short the dollar while foreign rates are above US rates

Draw `draw-1203003540`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The dollar earns a premium that changes with the gap between the average foreign short rate and the US short rate.
- **Rule:** Each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all long when the average foreign 3-month rate is above the US rate, else all short.
- **Result:** Sharpe +0.01 against the four pairs' buy and hold's +0.04 from 2003 to 2026, with a drawdown of 34% against 29%; rejected.

## The claim

The dollar as a whole earns a premium that changes with the gap between the average foreign short rate and the US short rate. When the average short rate of the developed currencies is above the US rate, a basket of foreign currencies bought against the dollar earns more than it costs. When the average is below the US rate, the dollar bought against the basket earns more. This is a time-series bet on the dollar against all currencies at once. It is different from `g10-fx-carry`, which ranks pairs against each other and has no net position in the dollar. At the start of each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all long when the average 3-month rate of seven developed currencies is above the US 3-month rate, and all short otherwise. The net Sharpe ratio is above 0 and above that of the four pairs bought and held.

## The mechanism

Lustig, Roussanov and Verdelhan model the US price of risk as countercyclical. In a US recession, the Federal Reserve cuts rates below the rest of the world's, and the dollar's risk premium is high: a foreign currency bought against the dollar loses in the next US bad times. The investor who holds the foreign basket bears the risk of a dollar rise in bad times, and is paid for it. When US rates are above the world's, the premium turns, and the investor is paid to hold the dollar. Those who lose are holders who don't time the dollar against the rate gap: official reserve managers, importers and exporters who hedge at fixed ratios, and investors who hold the dollar as a safe asset whatever its rate.

## The sources

- Lustig, Roussanov and Verdelhan (2014), "Countercyclical Currency Risk Premia", *Journal of Financial Economics* 111(3), 527–553 (NBER working paper w16427, revised January 2012). The working paper's text was read. Its rule: "Investors go long all foreign currencies when the average foreign interest rate (across all developed countries) is above the U.S. short-term interest rate, and short all foreign currencies otherwise." Its data: "We build end-of-month series from November 1983 to June 2010." **Sample end: 2010-06-30. Published: 2014** (the JFE volume; the issue month was not read). The paper reports a Sharpe ratio above 0.50 for the strategy, and says that a pair-by-pair carry rule, on each currency's own rate gap, gives only about 0.3. That source backtest isn't evidence here.
- `g10-fx-carry` and `fx-carry-change`: carry across the same pairs, ranked against each other.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD and NZDUSD, each with its quoted spread, its two short rates as carry (#1081) and IBKR's FX commission (#1189). These four quote the foreign currency against the dollar, so a long position in each is a long position in the foreign currency.
- Horizon: quarterly, on daily bars.
- Signal: the sum over seven developed currencies of the currency's OECD 3-month interbank rate less the US rate (`IR3TIB01USM156N`), each read from FRED as known at the bar. The seven rates are the euro area's, the UK's, Australia's, New Zealand's, Japan's, Canada's and Switzerland's (`IR3TIB01{EZ,GB,AU,NZ,JP,CA,CH}M156N`), the same rates that the registered pairs earn as carry. The sum is above 0 exactly when the equal-weighted average of the seven is above the US rate. The grammar has no sum, so the score adds each gap with `difference(a, difference(zero, b))`.
- Sizing: `side: sign`, equal weights. All four pairs get the same score, so all four are long when the sum is above 0, and all four short when it is below 0.
- Benchmark: the default, the four pairs bought and held in equal shares.
- Source split at 2010-06-30.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0 and above the benchmark's. The Yahoo FX history starts about 2004, so only about six years are before the source's sample end, and most of the backtest is out of sample. From 2009 to 2015 and again from 2020 to 2021, every developed rate was near 0, so the gap is small and its sign may change from noise. The signal is strongest from 2017 to 2019 and from 2022 on, when US rates were above most others, and the rule holds the dollar.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, if the deflated Sharpe ratio is below the harness's level, or if the mean excess over the benchmark after 2010-06-30 is not above 0.

## The result

The harness says **rejected**. It ran on 2003-12-02 to 2026-12-02, 5,986 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. It held a position all the time, with a mean gross exposure of 97%.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +25.0% | +42.0% |
| Return a year | +1.0% | +1.5% |
| Volatility | 9.1% | 9.0% |
| Sharpe ratio | -0.05 | +0.01 |
| Max drawdown | -32.0% | -30.7% |

- Deflated Sharpe ratio 0.767 over 1 trial, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Mean excess over the benchmark after costs: -0.000021 a period: failed.
- The look-ahead oracle was caught. Costs take 7% of the Sharpe ratio before costs. The beta to the benchmark is 0.26.

**After the source (split at 2010-06-30, the sample end).** Before the split, 1,710 periods: Sharpe ratio -0.00 against the benchmark's +0.41, mean excess -0.00018 a period. After the split, 4,276 periods: Sharpe ratio +0.24 against the benchmark's +0.11, mean excess +0.000042 a period. So the mean excess over the benchmark was above 0 after the source's date, and below 0 before it. The benchmark did much better before the split than after it.

**The thesis did not hold.** Over the whole span, the net Sharpe ratio is below 0 and below the benchmark's. The span after the source agrees with the paper's sign. This is weak support. It is one trial, and its DSR is below the level.

## What it had to do without

- **Four pairs, not the paper's basket.** The paper trades about twenty developed currencies against the dollar. This trial trades only the four pairs that quote a foreign currency against the dollar. The grammar gives every ticker the same score, and can't flip it for USDJPY, USDCAD and USDCHF. So the basket is the euro, sterling and the two antipodean currencies, which are more risk-on than the paper's basket.
- **Seven rates for the signal.** The average uses the seven developed rates that the registry has (EUR, GBP, AUD, NZD, JPY, CAD, CHF), not the Scandinavian ones. These are OECD 3-month interbank rates: monthly averages, published with a lag. The paper uses the forward discount.
- **A short in-sample span.** Yahoo's FX history starts in December 2003, so only about six and a half years are before the source's sample end.
- **No industrial-production gate.** The paper also predicts with US industrial-production growth. This trial did not use it.

## Literature

- Issue #1506: Lustig, Roussanov and Verdelhan (2014).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.00% | +1.00% |
| Sharpe ratio, net | -0.043 | -0.044 |
| Maximum drawdown | -33.6% | -33.6% |
| Costs, of capital | 1.5% | 1.5% |
| Deflated Sharpe ratio | 0.381 | 0.380 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read a stale rate where ALFRED kept no vintage: until 2018 for the euro, for months in 2013 and 2014 for the other currencies, and in 2022 and 2023 for the franc. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.00% | +1.46% |
| Sharpe ratio, net | −0.044 | +0.007 |
| Maximum drawdown | −33.6% | −33.6% |
| Deflated Sharpe ratio | 0.380 | 0.464 |

The verdict does not change.

# Dollar funding with a band: hold the dollar only while financial commercial paper is far from its trend

Draw `draw-1211102345`: a revise draw for a quarterly strategy in the fx market, on `fx-dollar-funding`. This is trial 2 of the family `fx-dollar-funding`. This thesis was written before any test.

## In brief

- **Claim:** The dollar rises after funding is far above its trend and falls after it is far below, and small stretches are noise.
- **Rule:** Each quarter, hold EURUSD, GBPUSD, AUDUSD and NZDUSD all short after financial commercial paper is 5% above its three-year mean, all long after 5% below, until it crosses back.
- **Result:** Sharpe +0.18 against the four pairs' buy and hold's +0.03 from 2004 to 2026, with a drawdown of 18% against 29%; rejected.

## The claim

The funding signal of `fx-dollar-funding` has the paper's sign, but it is too weak to tell from luck when it bets on every small move about the trend. A large stretch of funding from its trend carries the signal, and a small one is noise. So open a position only when US financial commercial paper is at least 5% from its three-year mean, and keep it until the paper crosses back to its mean. Hold the four pairs all short when the side is "funding high", all long when it is "funding low", and cash otherwise. The net Sharpe ratio is above that of `fx-dollar-funding` (+0.16) and above the four pairs bought and held.

## The mechanism

It is the mechanism of `fx-dollar-funding`. Banks and dealers fund themselves with short-term dollar debt. When this funding is easy, they borrow more and take more risk, so the premium on foreign currencies is small and the dollar rises afterwards. When funding dries up, they must cut risk, the premium on foreign currencies is large, and the investor who still holds them is paid for it. Those who lose are the banks that sell foreign currencies when their funding shrinks, and the investors who buy them at a small premium when funding is easy.

The band adds one idea: a bank's balance sheet changes the price of risk only when the change is large. A move of 1% or 2% in commercial paper outstanding is in the range of its normal weekly noise. Such a move sets the side of the whole book in `fx-dollar-funding`, and it pays the spread at each change of side.

## What failed in `fx-dollar-funding`

- The deflated Sharpe ratio was 0.784, below the level 0.95. The net Sharpe ratio was +0.16 against the benchmark's -0.00, with the paper's sign before and after the source's date.
- Its write-up found, after the test, that in many quarters after 2012 the commercial paper was within 3% of its mean, so a small move set the side of the whole book. It named a band around the mean as the next trial in this family, **with the hindsight of that table**. This revision is that trial. The line of 5% was chosen as a round number above the 3% that the write-up saw. That choice used the earlier test, so this trial carries its hindsight, and the family counts both trials.

## The sources

- Adrian, Etula and Shin (2015), "Risk Appetite and Exchange Rates", Federal Reserve Bank of New York Staff Report 361, January 2009, revised December 2015, as `fx-dollar-funding` read it. **Sample end: 2014-12-31. Published: December 2015.** The paper uses the size of the deviation from trend as a continuous forecast, so a large deviation forecasts a large move. It doesn't test a band. The paper's own forecasts aren't evidence here.
- `fx-dollar-funding`: the same signal on every quarter; rejected.

## What the dependency graph says

`FINCP` is not a member of the dependency graph (`registry/graphs/all.json`, built 2026-12-08), and `registry/graphs/suggested-edges.json` has no edge from it. No ticker report exists for EURUSD, GBPUSD, AUDUSD or NZDUSD. So the thesis uses no edge of the graph.

## The exact rule

- Tickers: EURUSD, GBPUSD, AUDUSD and NZDUSD, each with its quoted spread, its two short rates as carry and IBKR's FX commission, as in `fx-dollar-funding`.
- Horizon: quarterly, on daily bars.
- Signal: FRED's `FINCP`, weekly and seasonally adjusted, read as known at the bar. The stretch is (mean of the last `trend` = 156 weekly values − the last value) / that mean. So the stretch is the fraction by which funding is below its trend, and it is below 0 when funding is above its trend.
- Band: `band(stretch, open, close, hold)` with `open` = 0.05, `close` = 0 and `hold` = 156 weekly values. The long side (long the foreign currencies) opens when funding is more than 5% below its trend, and closes when funding is at or above its trend. The short side is the mirror image. A side also closes when its last value past the opening line is more than 156 weekly values back.
- Sizing: `side: sign`, equal weights. All four pairs have the same score, so all four are short, all four long, or all in cash.
- Benchmark: the default, the four pairs bought and held in equal shares.
- Source split at 2014-12-31.

The parameters `trend` = 156 are those of `fx-dollar-funding`. `open` = 0.05, `close` = 0 and `hold` = 156 were set before this test, and no other values will be tried.

## The result expected, and what refutes it

Expected: the book is in cash for a part of the quarters after 2012, it changes side less often, and it pays less spread. A net Sharpe ratio from 0.15 to 0.35, above that of `fx-dollar-funding` and of the benchmark. With two trials in the family, the deflated Sharpe ratio may still be below the level, because the signal has few independent changes of side.

Refuted if the net Sharpe ratio is at or below +0.16 (that of `fx-dollar-funding`) or at or below the benchmark's, if the deflated Sharpe ratio is below the harness's level, or if the mean excess over the benchmark after 2014-12-31 is not above 0.

## The result

The harness says **rejected**. It ran on 2004-01-02 to 2026-12-10, 5,969 daily periods, with each pair's carry, its quoted spread and IBKR's FX commission. This was the only run of the rule: no other line, window or series was tried. The same command reran `fx-dollar-funding` on the same data, so that its record counts the two trials of the family.

| | This rule, net | `fx-dollar-funding`, net, rerun | Buy and hold |
| --- | --- | --- | --- |
| Total return | +95.7% | +111.5% | +45.9% |
| Return a year | +3.0% | +3.3% | +1.7% |
| Volatility | 7.3% | 8.9% | 9.2% |
| Sharpe ratio | +0.19 | +0.21 | +0.03 |
| Max drawdown | -16.6% | -22.4% | -29.0% |

- Deflated Sharpe ratio 0.810 over 2 trials, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Tax: the rule holds shorts, which the tax rules here don't cover, so the result is before tax: failed.
- Mean excess over the benchmark after costs: +0.000043 a period: passed.
- The look-ahead oracle was caught. The book was in the market 77% of the time, with a mean gross exposure of 74%. Costs take 2% of the Sharpe ratio before costs, against 3% for `fx-dollar-funding` on the same data. The beta to the benchmark is -0.02. In the market, the null of random exposure gives a p-value of 0.084, above 0.05.

**After the source (split at 2014-12-31, the sample end).** Before the split, 2,860 periods: Sharpe ratio +0.44 against the benchmark's +0.39, mean excess -0.000022 a period. After the split, 3,109 periods: Sharpe ratio +0.43 against the benchmark's +0.04, mean excess +0.000103 a period. So the mean excess over the benchmark stayed above 0 after the source's date. `fx-dollar-funding` on the same data gives +0.51 before the split and +0.30 after it.

**The thesis did not hold.** It said that a net Sharpe ratio at or below that of `fx-dollar-funding` refutes it. The thesis named +0.16, the number in that unit's write-up, but its record on `main` already gave +0.22, and its rerun here on the same data gives +0.21. This rule's +0.19 is below both. The deflated Sharpe ratio, 0.810, is also below the level. The band did what the thesis said it would do with costs and risk: it cut the costs from 3% to 2% of the Sharpe ratio, the volatility from 8.9% to 7.3% and the drawdown from 22% to 17%. But the cash quarters cost more return than the band saved. Before 2015 the band lost the excess that the old rule earned. After 2014 it earned more than the old rule, so the small stretches after 2014 were the old rule's noise, as the thesis said. Two trials with so few changes of side can't tell that split apart from luck.

## What it had to do without

- **The values before 2010 are revised values,** as in `fx-dollar-funding`: ALFRED's first vintage of `FINCP` is of 15 January 2010.
- **A trailing mean, not the paper's linear trend** of the log of the series, estimated from 1993.
- **The line came from hindsight.** The 5% line was set after `fx-dollar-funding`'s write-up showed how close to its mean the series was after 2012. The family counts both trials, but the deflated Sharpe ratio can't count what the earlier table showed.
- **Four pairs, not the paper's 23 currencies,** for the reason that `fx-dollar-funding` gives.
- **Suspect prices.** The harness warns of suspect bars in Yahoo's pairs, such as GBPUSD's -7.6% on 26 June 2016 and AUDUSD's -5.3% on 6 April 2025.

## Literature

- Issue #2245: Adrian, Etula and Shin (2015), still open. This trial cites no new source.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.92% | +2.91% |
| Sharpe ratio, net | +0.182 | +0.181 |
| Maximum drawdown | -17.5% | -17.5% |
| Costs, of capital | 1.8% | 2.1% |
| Deflated Sharpe ratio | 0.800 | 0.798 |

The verdict does not change.

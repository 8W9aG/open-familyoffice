# The dollar and US money growth: hold foreign currencies while M2 grows fast

Draw `draw-1225102422`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Foreign currencies earn more than the dollar after US money grows faster than usual, and less after it grows more slowly.
- **Rule:** Each quarter, hold seven currencies against the dollar all long when 12-month US M2 growth is above its ten-year mean, else all short.
- **Result:** Sharpe +0.02 against the seven pairs' buy and hold's +0.01 from 1996 to 2026, with a drawdown of 28% against 30%; rejected.

## The claim

The dollar falls for several quarters after US money grows faster than usual, and rises after it grows more slowly. When the 12-month growth of US M2 is above its own ten-year mean, seven foreign currencies earn more than the dollar over the next quarter. When it is below, the dollar earns more. The net Sharpe ratio is above 0 and above that of the seven pairs bought and held.

This is a time-series bet on the dollar against all seven currencies at once, as `fx-dollar-carry-seven`, `fx-dollar-funding` and `fx-dollar-industrial-production` are. Its signal is the quantity of US money. No currency strategy in the registry reads `M2SL`.

## The mechanism

In the monetary model of exchange rates, more dollars for the same output lower the dollar's price. If the price adjusted at once, a rule that waits for the published number would earn nothing. The claim needs a slow adjustment, called delayed overshooting: after an easing of US policy, the dollar goes on falling for many months. One reason would be investors who change their currency holdings slowly. Those who lose are the investors who hold dollars through an expansion because the first fall looked like the whole move.

There are two reasons to doubt it. M2 growth isn't a policy shock: it also rises when investors flee to bank deposits in a crisis, and then the dollar often rises. The monetary model is also known for poor forecasts of exchange rates over horizons of up to a year.

## The sources

This run was unattended, so it read no web page. The three papers below are cited from general knowledge, and none was read for this thesis. `docs/literature/` has no review of them. They give the direction of the bet. None gives this rule.

- Eichenbaum and Evans (1995), "Some empirical evidence on the effects of shocks to monetary policy on exchange rates", *Quarterly Journal of Economics* 110(4). The main source, for the slow fall of the dollar after an easing. **Published: 1995.** Its sample end wasn't checked, so none is given. The whole backtest comes after its publication.
- Dornbusch (1976), "Expectations and exchange rate dynamics", *Journal of Political Economy* 84(6): the overshooting model.
- Meese and Rogoff (1983), "Empirical exchange rate models of the seventies", *Journal of International Economics* 14: the evidence against, that such models didn't beat a random walk out of sample.

**What was known before the test.** `fx-dollar-industrial-production` has the same form with another series, and it was rejected at a Sharpe ratio of +0.04. The research report `docs/tickers/M2SL.md` (`data_through: 2026-10-01`) was read. It shows that 12-month M2 growth peaked at 26.8% in February 2021 and was below zero from December 2022 to February 2024. It also lists the idea of reading M2 growth against its own past, for crypto. The dollar's broad path is common knowledge too: it fell in the second half of 2020 and rose in 2022. So this thesis isn't free of hindsight on those years.

## What the dependency graph says

The latest build has no usable edge from `M2SL`, and none into `EURUSD`, `USDCAD`, `USDCHF` or `CADUSD` (section 4 of each report). The other pairs have no report. The thesis uses no edge, and the graph gives it no support.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD. Each quotes the foreign currency in dollars, so one score gives one side of the dollar. Each pair has its two short rates as carry (#1081), its spread and IBKR's FX commission (#1189).
- Horizon: quarterly, on daily bars.
- Signal: FRED's `M2SL`, monthly and seasonally adjusted, read as known at the bar from ALFRED's vintages. Growth is its change over `year` = 12 monthly values. The score is the last growth less the mean of growth over the last `cycle` = 120 monthly values.
- Sizing: `side: sign`, equal weights. All seven pairs have the same score, so all are long above 0 and all are short below it.
- Benchmark: the default, the seven pairs bought and held in equal shares.

Both windows are those of `fx-dollar-industrial-production`, taken before any test. The ten-year mean removes the slow change in the trend of money growth. No other window will be tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio from 0 to 0.25, above the benchmark's. The rule should gain from late 2020 to 2021 and in 2022. The danger is a crisis such as 2008, when M2 grows fast because investors want safe deposits, and the dollar rises. The side changes seldom, so the test has little power.

Refuted if the net Sharpe ratio is at or below 0 or at or below the benchmark's, or if the deflated Sharpe ratio is below the harness's level.

## The result

The harness says **rejected**. It ran on 1996-11-01 to 2026-12-24, 7,840 daily periods, with each pair's carry, its spread and IBKR's FX commission. The first position was at the start of 1997. The mean gross exposure was 99%. This was the only run of the rule: no other window or series was tried. The returns, Sharpe ratios and drawdowns below are net of costs and before UK tax.

| | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total return | +90.1% | +81.9% |
| Return a year | +2.2% | +2.0% |
| Volatility | 8.7% | 8.7% |
| Sharpe ratio | +0.02 | +0.01 |
| Max drawdown | -27.6% | -29.6% |

- Deflated Sharpe ratio 0.554 over 1 trial, against the level 0.95: failed.
- StepM at a family-wise error of 10% does not reject a zero alpha: failed.
- Excess after costs and tax: the monthly Sharpe ratio over bills is 0.005 above the benchmark's, with a one-sided p of 0.47: failed.
- Tax: the rule holds shorts, which the tax rules here don't cover, so the result is before tax: failed.
- The look-ahead oracle was caught. Costs take 4% of the Sharpe ratio before costs. The beta to the benchmark is 0.27.

**After the source (split at 1995-12-31, the end of the year of publication).** All 7,840 periods come after it, so there is no span before it to compare with. The mean excess over the benchmark is +0.000005 a period, which is not different from 0. The edge can't be said to hold after the source's date.

**The thesis did not hold.** It said that a deflated Sharpe ratio below the harness's level refutes it, and 0.554 is below 0.95. The net Sharpe ratio is above 0 and above the benchmark's, but both gaps are too small to tell from luck.

**The first seven years test almost nothing.** These figures were worked out after the test, from the recorded daily returns. Until late 2003 only JPYUSD has bars, and the rule was long in every quarter up to then. So the strategy and the benchmark were nearly the same thing.

| Span | Periods | Strategy's Sharpe ratio | Buy and hold's |
| --- | ---: | ---: | ---: |
| 1996-11 to 2003-12, the yen alone at first | 1,856 | +0.14 | +0.12 |
| 2004-01 to 2026-12, the seven pairs | 5,984 | -0.03 | -0.05 |

On the span with all the pairs, the rule lost to bills.

**The signal had the wrong sign.** This too was worked out after the test: the rule is long in a quarter when its returns move with the benchmark's. From 2004 it was long in 33 quarters and short in 59, with 15 changes of side. The seven currencies bought and held earned 0.15 percentage points a quarter less than bills in the long quarters, and 0.05 less in the short ones. The thesis needs the long quarters to be better.

**The years that the thesis named.** The rule gained 3.7%, 3.2% and 4.9% in the last three quarters of 2020, as expected. But it stayed long to the middle of 2022 and lost 6.6% in the second quarter, because the 12-month growth known then was still above its ten-year mean. It was short in the second half of 2022, and gained 6.2% and then lost 5.4%. The danger of 2008 did not come true: the rule was short in the last two quarters of 2008 and gained 9.5% and 4.3%.

## What it had to do without

- **Foreign money growth.** The monetary model reads US money against the other country's. The registry has only US M2, so all seven pairs get one signal. The `wanted` entry in the spec asks for the rest.
- **A policy shock.** The claim about a slow fall is about surprises in policy. M2 growth also holds the demand for money, which can move the dollar the other way.
- **Prices before late 2003 for six of the seven pairs.** So the test with the full set covers 23 years and 15 changes of side.
- **Carry in the early years.** The yen's short rate wasn't known yet in 1,410 of its 7,800 held periods, so it earned no carry there. The yen's rate was below the dollar's in most of those years, so the yen's early returns are probably too high, for the strategy and the benchmark alike.
- **The papers themselves.** They weren't read in this run, so the rule is this test's own and not a replication.

## Literature

- Issue #4265: Eichenbaum and Evans (1995).
- Issue #4266: Dornbusch (1976).
- Issue #4264: Meese and Rogoff (1983).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.15% | +2.15% |
| Sharpe ratio, net | +0.025 | +0.024 |
| Maximum drawdown | -27.6% | -27.7% |
| Costs, of capital | 4.7% | 4.9% |
| Deflated Sharpe ratio | 0.554 | 0.552 |

The verdict does not change.

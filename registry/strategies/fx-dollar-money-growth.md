# The dollar and US money growth: hold foreign currencies while M2 grows fast

Draw `draw-1225102422`: an explore draw for a quarterly strategy in the fx market. This thesis was written before any test.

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


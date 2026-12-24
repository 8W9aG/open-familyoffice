# Long Treasuries while unemployment rises or inflation falls

Draw `draw-1213002901`: a revise draw for a quarterly strategy in the bonds market. It revises `tlt-unemployment-trend`, as a new trial in its family. This thesis was committed before any test.

## In brief

- **Claim:** Long-term Treasuries earn more than bills while US unemployment rises or CPI inflation falls.
- **Rule:** Each quarter, hold TLT while unemployment is above its level a year earlier or inflation is below its level a year earlier, else bills.
- **Result:** Sharpe +0.02 against TLT's +0.13 from 2002 to 2026, with a drawdown of 31% against 49%; rejected.

## The claim

Long-term US Treasuries earn more than bills while the business cycle favours bonds, and Brooks (2017) measures the business cycle by growth and inflation together. At the start of each quarter, hold `TLT` with its coupons reinvested while the three-month mean of the US unemployment rate (`fred/UNRATE`, as known then) is above its value twelve months earlier, **or** while the twelve-month rise of the consumer price index (`fred/CPIAUCSL`, as known then) is below its value twelve months earlier. Hold bills in other quarters. This should give a higher Sharpe ratio than `TLT` bought and held, and a smaller maximum drawdown.

## What failed in the unit that it revises

`tlt-unemployment-trend` held `TLT` only while unemployment rose. It was rejected: a Sharpe ratio of +0.03 against `TLT`'s +0.12, and a drawdown of 27% against 49%. Its write-up gives two causes:

- It held bills while unemployment fell slowly from 2011 to 2019, and so missed `TLT`'s gains in 2011, 2014 and 2019. In a long expansion with falling inflation, long yields can fall while unemployment falls.
- It held `TLT` in some quarters when unemployment rose and yields also rose, such as 2009 and 2024.

The revision addresses the first cause. Brooks's business-cycle theme has two halves: the change in forecast growth and the change in forecast inflation. The first unit used only the growth half. Falling inflation favours bonds by itself: it lowers the inflation premium in long yields and lets the Fed cut. So the revision adds the inflation half, and holds `TLT` when either half favours bonds. It keeps bills when both halves favour stocks: unemployment falls and inflation rises, as in 2021 and 2022.

The revision doesn't address the second cause. In 2024 unemployment rose and inflation fell, so it holds `TLT` there too.

## The mechanism

- Rising unemployment is a sign of falling growth. The market then expects lower policy rates, so long yields fall and `TLT` gains.
- Falling inflation lowers the expected path of short rates and the inflation premium in long yields. So long yields can fall in an expansion, as from 2011 to 2019.
- Both trends are slow and public. Brooks (2017) finds that markets underreact to one-year trends in macro data: this is macro momentum.
- When unemployment falls and inflation rises, the Fed raises rates and long bonds lose. The rule holds bills then.
- Who loses: holders who must keep long bonds whatever the cycle, such as index funds and liability-matching investors, and investors who wait for the Fed to confirm a turn that the data already show.

## The sources

- Brooks, J. (2017). *A Half Century of Macro Momentum*. AQR Capital Management white paper. Its business-cycle theme combines the one-year change in forecast GDP growth and in forecast CPI inflation. Its sample ends in **December 2016** (sample end 2016-12-31), and AQR's page gives **10 August 2017** as its publication day, as `ief-macro-momentum` and `tlt-unemployment-trend` record. The backtest splits there. The literature issue is #1541.
- Forecasts of growth and inflation aren't registered. The rule uses the unemployment rate for growth and realised CPI inflation for inflation, as `ief-macro-momentum` does for its business-cycle vote.
- `ief-macro-momentum` uses this same "either half" business-cycle vote as one of four themes, on `IEF`, at a monthly horizon. This unit tests the business-cycle theme alone, on long bonds, at a quarterly horizon.

## What the dependency graph says

`TLT` has no ticker report in `docs/tickers/`. Section 4 of `docs/tickers/CPIAUCSL.md` says that the latest build has no usable edge from CPI. So this thesis uses no edge from the graph.

## The exact rule

- Ticker: `TLT`, from Yahoo Finance, priced with `dividends: reinvested`.
- Datasets: `fred` / `UNRATE` and `fred` / `CPIAUCSL`, each read as known at each bar (ALFRED vintages).
- Horizon: `quarterly`.
- Family: `tlt-unemployment-trend`.
- Parameters: `smooth: 3`, `year: 12` (each in monthly values), `zero: 0`.
- Condition: `difference(mean(series(fred.UNRATE), smooth), lag(mean(series(fred.UNRATE), smooth), year)) > $zero or return(series(fred.CPIAUCSL), year) < lag(return(series(fred.CPIAUCSL), year), year)`.
- Sizing: `weights: equal`, `side: long`. All in `TLT` when the condition holds, else bills.
- Benchmark: the default, `TLT` bought and held.

## The result expected, and what refutes it

Expected: it holds `TLT` more often than the first unit, about half of the quarters, and gets back part of the gains of 2011 to 2019. It still holds bills in 2021 and 2022. So its net Sharpe ratio should be above `TLT`'s, and its drawdown smaller. The sample is short, about 97 quarters, and the family now has two trials, so the deflated Sharpe ratio will likely fail.

Refuted if the net Sharpe ratio is not above `TLT`'s, or if the maximum drawdown is not smaller.

## The result

The harness ran the spec from October 2002 to December 2026 (`backtests/tlt-unemployment-or-disinflation.json`), with `TLT`'s coupons reinvested and costs taken off, before UK tax. The verdict is **rejected**.

| | The rule | `TLT` bought and held | `tlt-unemployment-trend` |
| --- | --- | --- | --- |
| Return a year, net | +1.4% | +2.6% | +1.7% |
| Volatility | 11.3% | 14.2% | 8.4% |
| Sharpe ratio | +0.02 | +0.13 | +0.03 |
| Maximum drawdown | −30.9% | −48.9% | −26.8% |

- It held `TLT` 63% of the time, against 34% for the first unit. Costs took almost nothing from its Sharpe ratio.
- The deflated Sharpe ratio is 0.539, against the level of 0.95, over 2 trials. StepM doesn't reject a zero alpha. Its mean excess over `TLT` after costs and tax is negative.
- In the quarters that it held `TLT`, its return was the same as `TLT`'s. The exposure null puts it at the 24th percentile (p = 0.76). So the signal chose quarters no better than a random choice of the same share of time.

**Did the thesis hold?** No. The drawdown is smaller, as expected, but the Sharpe ratio is lower than `TLT`'s, and lower than the first unit's. The thesis is refuted.

- It held bills in 2022, as expected. It gained 2.0% there, while `TLT` lost 31.5%.
- The inflation half didn't get back the gains of 2011 to 2019. It came in late and left early. In 2011 it held `TLT` only to July, so it gained 2.1% against `TLT`'s 33.2%. In 2014 it came in only in July and gained 11.7% against 26.7%.
- The inflation half added bad quarters. Inflation fell in 2013, and the rule held `TLT` through the taper tantrum: −13.8%. From April 2023 to October 2026 inflation fell from its peak and unemployment rose, so it held `TLT` while long yields stayed high: −4.0% in 2023, −8.6% in 2024 and −7.5% in 2026. Its largest drawdown, 30.9%, ran from August 2020 to October 2023.
- So falling realised inflation isn't a sign that long yields will fall. After a peak of inflation, it falls for a year or more while the Fed holds rates high.

**After the source.** Before the sample end of Brooks (2017), 2016-12-31, the check gives a Sharpe ratio of +0.22 against `TLT`'s +0.47. After it, +0.13 against −0.02, with a mean excess of +0.007% a day. The span after the source is better relative to `TLT`, but mostly because of 2022, as for the first unit.

**The family.** The family now has two trials. The rerun of `tlt-unemployment-trend` counts both, and its verdict is still rejected, with a DSR of 0.557.

## What it did without

- **Proxies for forecasts.** Brooks reads the one-year changes in forecasts of GDP growth and of CPI inflation. The rule reads the unemployment rate and realised CPI inflation. Both lag, and realised inflation lags most at a peak, as in 2023. Forecasts of growth and inflation are recorded under `wanted`.
- **One theme of four.** Brooks also uses the currency, monetary policy and the stock market. `ief-macro-momentum` uses all four, on `IEF`.
- **A short sample.** `TLT` starts in 2002, so the test has about 97 quarters.
- **A gap in the CPI.** October 2025 has no CPI value (`docs/tickers/CPIAUCSL.md`, section 3). The rule counts values, not months, so from then its "twelve months" spans thirteen months.

## Literature issues opened

None. Brooks (2017) is already #1541, and the thesis cites no other source.

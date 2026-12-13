# Long Treasuries while unemployment rises or inflation falls

Draw `draw-1213002901`: a revise draw for a quarterly strategy in the bonds market. It revises `tlt-unemployment-trend`, as a new trial in its family. This thesis was committed before any test.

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

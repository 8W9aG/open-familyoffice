# Long Treasuries while unemployment rises

Draw `draw-1210144438`: an explore draw for a quarterly strategy in the bonds market. This thesis was committed before any test.

## In brief

- **Claim:** Long-term Treasuries earn more than bills while the US unemployment rate rises.
- **Rule:** Each quarter, hold TLT while the three-month mean unemployment rate is above its value a year earlier, else bills.
- **Result:** Sharpe +0.03 against TLT's +0.13 from 2002 to 2026, with a drawdown of 27% against 49%; rejected.

## The claim

Long-term US Treasuries earn more than bills while the labour market gets weaker, and less than bills while it gets stronger. At the start of each quarter, hold `TLT` (iShares 20+ Year Treasury Bond ETF) with its coupons reinvested while the three-month mean of the US unemployment rate (`fred/UNRATE`, as known then) is above its value twelve months earlier. Hold bills in other quarters. This should give a higher Sharpe ratio and a smaller maximum drawdown than `TLT` bought and held.

## The mechanism

- A rising unemployment rate is a sign of falling growth. When growth falls, the market expects lower policy rates and lower inflation. So long yields go down, and the price of `TLT` goes up.
- Unemployment moves slowly and in long runs. A rise over a year usually continues for some quarters, and the Fed acts on it slowly. So the trend is public before the bond market has priced all of it. Brooks (2017) calls this macro momentum: markets underreact to slow trends in the economy.
- While unemployment falls, the economy grows and the Fed may increase its rates. `TLT` then earns its coupon less a price loss. In 2022 unemployment fell, and `TLT` lost about 31%.
- Who loses: holders who must keep long bonds whatever the cycle, such as index funds and liability-matching investors, and investors who wait for the Fed to confirm a turn that the labour data already show.
- The rule uses no forecast. It is late at a turn: it holds bills in the first quarters after unemployment starts to go up.

## The sources

- Brooks, J. (2017). *A Half Century of Macro Momentum*. AQR Capital Management white paper. Its growth theme holds government bonds when the one-year change in the forecast of GDP growth is negative. Its sample ends in **December 2016** (sample end 2016-12-31), and AQR's page gives **10 August 2017** as its publication day, as `ief-macro-momentum` records. The backtest splits there. The literature issue is #1541.
- Brooks uses forecasts of GDP growth, which aren't registered. The unemployment rate is registered, it is monthly, and it is a direct measure of slack. So its one-year change stands in for the growth theme. The rule uses only that one theme, not the paper's four.
- `ief-macro-momentum` uses `UNRATE` as one vote of five, on `IEF` and at a monthly horizon. This unit tests the growth theme alone, on long bonds, at a quarterly horizon.

## What the dependency graph says

`TLT` has no ticker report in `docs/tickers/`, and the committed graph file (`registry/graphs/all.json`, build of 2026-12-08) keeps only the counts of its edges, not the edges. So this thesis uses no edge from the graph.

## The exact rule

- Ticker: `TLT`, from Yahoo Finance, priced with `dividends: reinvested`.
- Dataset: `fred` / `UNRATE`, read as known at each bar (ALFRED vintages).
- Horizon: `quarterly`.
- Parameters: `smooth: 3` (three monthly values), `year: 12` (twelve monthly values), `zero: 0`.
- Condition: `difference(mean(series(fred.UNRATE), smooth), lag(mean(series(fred.UNRATE), smooth), year)) > $zero`.
- Sizing: `weights: equal`, `side: long`. All in `TLT` when the condition holds, else bills.
- Benchmark: the default, `TLT` bought and held.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than `TLT` bought and held, and a much smaller maximum drawdown, because the rule holds bills in 2022. The return a year may be lower than `TLT`'s, because the rule misses the coupon in the long expansions. `TLT` starts in 2002, so the sample has about 95 quarters and only a few cycles of unemployment (2001, 2008, 2020, 2023–2025). The deflated Sharpe ratio may fail only because the sample is short.

Refuted if the net Sharpe ratio is not above `TLT`'s, or if the maximum drawdown is not smaller.

## The result

The harness ran the spec from October 2002 to December 2026 (`backtests/tlt-unemployment-trend.json`), with `TLT`'s coupons reinvested and costs taken off, before UK tax. The verdict is **rejected**.

| | The rule | `TLT` bought and held |
| --- | --- | --- |
| Return a year, net | +1.7% | +2.6% |
| Volatility | 8.4% | 14.2% |
| Sharpe ratio | +0.03 | +0.12 |
| Maximum drawdown | −26.8% | −48.9% |

- It held `TLT` 34% of the time. Costs took almost nothing from its Sharpe ratio.
- The deflated Sharpe ratio is 0.563, against the level of 0.95, over 1 trial. StepM doesn't reject a zero alpha. Its mean excess over `TLT` after costs and tax is negative.
- In the quarters that it held `TLT`, its return was the same as `TLT`'s, and the exposure null puts it at the 38th percentile (p = 0.62). So the signal didn't choose better quarters than a random choice of the same share of time.

**Did the thesis hold?** No. The drawdown is smaller, as expected, but the Sharpe ratio is lower than `TLT`'s, so the thesis is refuted.

- It held bills in every quarter of 2022, as expected, and so missed `TLT`'s loss of 31%.
- But unemployment rose in many quarters when yields also rose. Its drawdown of 26.8%, from December 2008 to June 2009, came after the crisis: unemployment kept rising while long yields went back up. In 2024 it held `TLT` all year, and lost 8.6%.
- It held bills while unemployment fell slowly from 2011 to 2019, so it missed the large gains of `TLT` in 2011 (+33%), 2014 (+27%) and 2019 (+14%). In a long expansion with falling inflation, long yields can fall while unemployment falls.

**After the source.** Before the sample end of Brooks (2017), 2016-12-31, the check gives a Sharpe ratio of +0.37 against `TLT`'s +0.45. After it, +0.04 against −0.02, with a small positive mean excess of +0.003% a day. (The check measures the Sharpe ratio in its own way, so its figures are not the same as those in the table.) The span after the source is better relative to `TLT`, but mostly because of 2022.

## What it did without

- **A proxy for growth.** Brooks reads the one-year change in forecasts of GDP growth. The rule reads the one-year change in the unemployment rate, which lags growth. So it is late at each turn, as in 2009. Forecasts of growth are recorded under `wanted`.
- **One theme of four.** Brooks combines growth, inflation, the currency and the stock market, and trades ten countries long and short. This rule uses one theme in one country, long or bills.
- **A short sample.** `TLT` starts in 2002, so the test has about 97 quarters and only four cycles of unemployment.

## Literature issues opened

None. Brooks (2017) is already #1541.

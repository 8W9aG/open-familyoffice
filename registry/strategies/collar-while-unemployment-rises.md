# Collar the S&P 500 while unemployment rises

Draw `draw-1230084829`: an explore draw for a monthly strategy in the options market. This thesis was committed before any test.

## The claim

Always stay invested in the S&P 500, and put a 95-110 collar on it only while US unemployment is rising over the prior year. At the start of each month, hold `CBOE-CLL` (the Cboe S&P 500 95-110 Collar Index, copied with listed options: long S&P 500, long a quarterly three-month 95% put, short a monthly one-month 110% call) while the three-month simple moving average of the US unemployment rate (`fred/UNRATE`, as known then) is above its value twelve months earlier. Hold unhedged `SPY` otherwise. Over the common sample, this rule should earn a higher net Sharpe ratio and a smaller maximum drawdown than `SPY` bought and held.

## The mechanism

- **Static collars drag in expansions.** Israelov and Klein (2016) show that a passive 95-110 equity index collar lowers equity beta and pays a persistent negative volatility risk premium: equity index skew makes the bought 5% out-of-the-money put more expensive in implied volatility terms than the sold 10% out-of-the-money call. Holding `CBOE-CLL` unconditionally therefore gives up return during multi-year expansions when crash risk is low.
- **Rising unemployment marks macro deterioration.** Brooks (2017) shows that macroeconomic growth trends persist and markets underreact to slow shifts in real activity. The US unemployment rate moves in long cycles. When its three-month average rises above its level twelve months earlier, the labour market is weakening and recession risk is elevated—the regime in which large equity drawdowns cluster.
- **Why a collar instead of cash or naked puts.** Leaving equities for Treasury bills when unemployment rises risks missing sharp policy-driven rebounds and incurs large opportunity costs during mild slowdowns that do not turn into bear markets. Buying a naked one-month 95% put (`CBOE-PPUT`) pays steep front-month crash skew each month. `CBOE-CLL` stays invested in the S&P 500 (capturing rebounds up to +10% a month), holds a quarterly three-month 95% put for downside protection, and sells a monthly 110% call to offset part of the put's cost when implied volatility is elevated.
- **Who loses to it.** Unhedged equity holders who stay exposed through labour-market downturns absorb full bear-market drawdowns; static collar holders who keep the collar on through expansions pay ongoing skew drag when downside risk is low.
- **Limits of the mechanism.**
  - **Publication lag.** `UNRATE` is published monthly with a one-month lag (first Friday of the following month). The collar therefore turns on after a sudden crash has already begun (such as March 2020) and remains on during early recoveries, where the short 110% monthly call can cap V-shaped rebounds.
  - **Mild slowdowns without a bear market.** If unemployment drifts up slowly while equities keep rallying (for example in 2023–2026), the rule sits in `CBOE-CLL` and gives up upside relative to `SPY`.
  - **Short sample without 2008.** `CBOE-CLL` starts on 2009-10-16 (`registry/datasets/cboe-indices.yaml`), so the backtest misses the 2000–2002 and 2008–2009 recessions where rising unemployment coincided with deep equity bear markets.
  - **Fixed quarterly put schedule.** `CBOE-CLL` resets its 95% put on a fixed quarterly third-Friday cycle rather than on the month the unemployment signal triggers, and `registry/datasets/cboe-indices.yaml` notes two unexplained 3%–4% daily moves on 2015-12-21 and 2019-01-11.

## The sources

- **Brooks (2017).** Jordan Brooks, *"A Half Century of Macro Momentum"*, AQR Capital Management white paper. Its growth theme uses the one-year change in macroeconomic growth to position across asset classes. Sample end: **2016-12-31**; published: **2017-08-10** (open literature issue `#1541`). The paper does not test equity option collars; using the one-year change in the three-month mean of `UNRATE` to toggle `CBOE-CLL` against `SPY` is this unit's own step, reusing the unemployment gate of `tlt-unemployment-trend` and `vwehx-unemployment-trend`. The backtest splits at Brooks (2017)'s dates, leaving a post-source window from 2017 through 2026.
- **Israelov and Klein (2016).** Roni Israelov and Matthew Klein, *"Risk and Return of Equity Index Collar Strategies"*, *The Journal of Alternative Investments* 19(1), Summer 2016, pp. 41–54 (`doi:10.3905/jai.2016.19.1.041`). Sample: July 1986 to December 2014 (`sample_end: 2014-12-31`, published Summer 2016). Documents the lower equity beta and persistent negative volatility risk premium of passive 95-110 collars (`CBOE-CLL`), motivating conditional rather than unconditional collar exposure.
- **Cboe S&P 500 95-110 Collar Index Methodology** (`registry/tickers/CBOE-CLL.yaml`). Defines the index rule copied by `CBOE-CLL` with `roll_bps: 1.5` and `spread.bps: 4.0`.

## What the dependency graph says

Neither `CBOE-CLL` nor `SPY` has a ticker report in `docs/tickers/`, and the committed graph summary (`registry/graphs/all.json`, build of 2026-12-15) records aggregate edge counts rather than individual edges. This thesis therefore uses no edge from the dependency graph.

## The exact rule

- **Tickers:** `CBOE-CLL` (Cboe S&P 500 95-110 Collar Index, copied with listed options) and `SPY` (SPDR S&P 500 ETF Trust).
- **Dataset:** `fred` / `UNRATE` (US civilian unemployment rate, monthly, read as known at each bar from ALFRED vintages).
- **Horizon:** `monthly`.
- **Parameters:** `smooth: 3` (three monthly observations), `year: 12` (twelve monthly observations), `zero: 0`, `one: 1`.
- **Condition:** At the start of each month, hold `CBOE-CLL` when `difference(mean(series(fred.UNRATE), smooth), lag(mean(series(fred.UNRATE), smooth), year)) > $zero`, and hold `SPY` when `difference(mean(series(fred.UNRATE), smooth), lag(mean(series(fred.UNRATE), smooth), year)) <= $zero`.
- **Sizing:** `weights: equal`, `side: long` (100% in whichever of the two tickers satisfies the condition).
- **Benchmark:** `SPY` bought and held.

## The result expected, and what refutes it

- **Expected:** A smaller maximum drawdown and lower annualised volatility than `SPY` bought and held, with a net Sharpe ratio at least above `SPY`'s across the 2009–2026 sample and in the post-2016 window after Brooks (2017). Turnover should be low because the smoothed unemployment trend changes sign only a few times over 17 years.
- **What refutes it:** The thesis is refuted if the rule's net Sharpe ratio is at or below `SPY`'s over the full sample, if its maximum drawdown is not smaller than `SPY`'s, or if the excess over `SPY` turns negative after 2016-12-31 because `UNRATE` lags fast shocks (such as March 2020) and triggers in mild slowdowns (such as 2023–2026) while equities rally.

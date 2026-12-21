# Treasury futures on the trend-inflation yield cycle

Draw `draw-1221033828`: an explore draw for a quarterly strategy in the futures market (`ZB` is one of the five suggested tickers). This thesis was written before any test.

## The claim

Decomposing nominal Treasury yields relative to slow-moving trend inflation isolates a cyclical term risk premium that predicts future bond excess returns (Cieslak and Povala, 2015). At the start of each quarter, holding CBOT 10-year (`ZN`) and 30-year (`ZB`) US Treasury futures in fixed 50% slots whenever each contract's own real-time rolling OLS forecast of next-quarter excess return from the 1-year yield (`DGS1`), the 10-year yield (`DGS10`), and 10-year trend CPI inflation (`CPIAUCSL`) is positive—and three-month Treasury bills otherwise—earns a higher net Sharpe ratio and a smaller maximum drawdown than holding `ZN` and `ZB` in equal shares throughout.

## The mechanism

Under the Fisher equation, nominal Treasury yields combine a persistent long-run inflation anchor ($\tau_t$, which accounts for most of the unconditional variance of long-term yields) and a stationary maturity-specific interest-rate cycle ($c_t^{(n)}$) driven by real short-rate expectations and a maturity-dependent term risk premium. Yield-only predictors, such as the term spread (`bond-futures-term-spread`) or forward-rate combinations (`bond-risk-premia`), mix slow shifts in inflation expectations with cyclical risk premia. Controlling for both trend inflation ($\tau_t$) and the short-maturity yield (`DGS1`) alongside the long-maturity yield (`DGS10`) separates the expectations-hypothesis path from the term premium: because $c_t^{(n)} = y_t^{(n)} - b_0^{(n)} - b_\tau^{(n)} \tau_t$, a linear regression of excess bond returns on `[1, DGS1, DGS10, tau]` spans the same linear subspace as Cieslak and Povala's return-forecasting cycle factor $\widehat{cf}_t = \gamma_0 + \gamma_1 c_t^{(1)} + \gamma_2 c_t^{(10)}$.

A Treasury future requires margin rather than full cash outlay, so its back-adjusted price return is already a return over financing (`docs/tickers/ZB.md`). A rolling regression of each contract's quarterly price return on lagged `[DGS1, DGS10, tau]` therefore forecasts conditional excess return over bills directly, without needing a separate coupon-reinvestment adjustment or bill-rate subtraction.

The counterparties who lose to the rule are duration-constrained institutional holders—insurers, pension funds, and benchmarked bond portfolios—who remain fully invested when yields are compressed relative to trend inflation and short rates (negative expected excess return), and who under-allocate to duration during macro stress when cyclical risk premia are elevated.

## The sources

- Cieslak, A. and Povala, P. (2015), "Expected Returns in Treasury Bonds", *The Review of Financial Studies* 28(10), pp. 2859–2901, October 2015 (`doi:10.1093/rfs/hhv032`, Advance Access 29 May 2015). Read through indexed summaries and journal/author metadata for the rule, sample span, and publication dates. The baseline empirical sample runs from November 1971 to December 2011 (156 quarterly observations in Table 1; some working-paper extensions run through 2013). The paper builds trend inflation $\tau_t$ as a discounted moving average of monthly core CPI inflation with decay $\nu = 0.987$ over 120 months and forms a return-forecasting cycle factor $\widehat{cf}_t$ from short- and long-maturity yield cycles orthogonal to $\tau_t$, reporting in-sample $R^2$ up to roughly 0.50 and out-of-sample gains over expectations-hypothesis and Cochrane–Piazzesi benchmarks. The spec sets `sample_end: 2011-12-31` and `published: 2015-10-01`, so the harness splits out of sample after `2011-12-31`.
- Cochrane, J. H. and Piazzesi, M. (2005), reviewed in `docs/literature/bond-risk-premia.md`: the forward-rate tent factor that Cieslak and Povala show their cycle factor subsumes, tested on `TLT` in `bond-risk-premia`.
- Campbell, J. Y. and Shiller, R. J. (1991, open issue `#1332`) and Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013, `docs/literature/value-momentum-everywhere.md`): the term-spread and bond-value baselines already tested on Treasury futures in `bond-futures-term-spread`, `treasury-value-5y`, and `treasury-value-composite`.

## What the dependency graph says

Neither the latest dependency graph build (`registry/graphs/all.json`) nor the as-of-2020-01-01 snapshot (`registry/graphs/suggested-edges.json`) contains any usable edge targeting `yahoo-finance/ZN=F` or `yahoo-finance/ZB=F`, nor any edge from `fred/DGS1`, `fred/DGS10`, or `fred/CPIAUCSL` into any Treasury future or bond ETF. Section 4 of `docs/tickers/ZB.md` confirms that the latest build has no usable edge for `ZB` (no report exists yet for `ZN`), and sections 4 of `docs/tickers/DGS1.md`, `docs/tickers/DGS10.md`, and `docs/tickers/CPIAUCSL.md` report no usable bond-future edges in the latest build. This thesis therefore uses no dependency-graph edge, sets no `edges` field, and neither agrees with nor contradicts any graph edge.

## The exact rule

- **Tickers:** `ZN` (CBOT 10-year US Treasury Note futures, `ZN=F`) and `ZB` (CBOT 30-year US Treasury Bond futures, `ZB=F`), back-adjusted by ratio at each roll by the harness (`#2836`).
- **Signal series (FRED, point-in-time vintages with estimated pre-2005 first releases):**
  - `DGS1`: 1-year constant-maturity Treasury yield (percent, daily).
  - `DGS10`: 10-year constant-maturity Treasury yield (percent, daily).
  - `CPIAUCSL`: headline US Consumer Price Index, all urban consumers (monthly).
- **Trend inflation proxy ($\tau_t$):** `ratio(mean(return(series(fred.CPIAUCSL), year), decade), $hundredth)` — the 120-month (10-year) trailing mean of 12-month headline CPI inflation, in percentage points. This is an untuned equal-weight stand-in for Cieslak and Povala's 120-month discounted moving average ($\nu = 0.987$) of core CPI (`CPILFESL` is not registered).
- **Horizon:** `quarterly`.
- **Condition (`when`, evaluated per contract at each quarterly rebalance):**
  `forecast(return(price, ahead), [series(fred.DGS1), series(fred.DGS10), ratio(mean(return(series(fred.CPIAUCSL), year), decade), $hundredth)], window, ahead, step) > $zero`
  At each decision date, `forecast` fits OLS with an intercept on the trailing `window` monthly-spaced past `(x_{t - k·step - ahead}, y_{t - k·step})` pairs strictly visible at each bar, then evaluates the fitted linear model on current `[DGS1, DGS10, tau]`.
- **Parameters (fixed before any test, with no parameter grid or tuning):**
  - `window: 60` (60 monthly-spaced samples = 5 years of trailing quarterly outcomes, matching `bond-risk-premia`'s 5-year rolling window; warm-up of `59 × 21 + 63 = 1,302` daily bars so trades begin around late 2005, leaving roughly 6 years before `2011-12-31` and 15 years after it)
  - `ahead: 63` (one quarter = 63 trading days, matching the quarterly holding horizon)
  - `step: 21` (monthly sampling spacing = 21 trading days)
  - `year: 12` (12 monthly CPI observations for year-over-year inflation)
  - `decade: 120` (120 monthly YoY inflation readings = 10-year trend window)
  - `hundredth: 0.01` (scales decimal inflation to percentage points)
  - `zero: 0` (positive expected excess return over bills)
  - `slot: 0.5` (fixed 50% cap per contract)
- **Sizing:** `weights: equal`, `side: long`, `cap: slot`. Both contracts held when both forecasts are positive (50% each); one contract held at 50% with 50% in three-month Treasury bills when only one forecast is positive; 100% bills when neither is positive.
- **Benchmark:** default, `1/N` buy-and-hold of `ZN` and `ZB`.

## The result expected, and what refutes it

**Expected:** A modest risk-adjusted improvement over `1/N` buy-and-hold of `ZN` and `ZB`. By stepping into bills when yields are low relative to trend inflation and short rates (such as the post-2020 low-yield, rising-inflation spell) while staying long when cyclical risk premia are positive, the strategy should achieve a higher net Sharpe ratio and a smaller maximum drawdown than `1/N` buy-and-hold, with positive mean excess return after `2011-12-31`. Rolling 5-year OLS with four parameters on overlapping quarterly returns is noisy, however, and prior Treasury timing rules on `ZN`, `ZB`, and `IEF` (`bond-futures-term-spread`, `treasury-value-5y`, `treasury-value-composite`, `ief-real-yield-cpi`) were all rejected, so the prior is skeptical.

**Refuted if:**
1. The net Sharpe ratio is at or below `ZN`/`ZB` `1/N` buy-and-hold over the same span;
2. The deflated Sharpe ratio fails the harness's 0.95 threshold, or StepM fails to reject zero alpha; or
3. The mean excess return over the benchmark after Cieslak and Povala's `2011-12-31` sample end (`after the source`) is at or below zero.

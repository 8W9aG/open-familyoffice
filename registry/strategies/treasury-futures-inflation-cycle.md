# Treasury futures on the trend-inflation yield cycle

Draw `draw-1221033828`: an explore draw for a quarterly strategy in the futures market (`ZB` is one of the five suggested tickers). This thesis was written before any test.

## In brief

- **Claim:** Controlling for 10-year trend inflation alongside short and long yields isolates a cyclical Treasury term premium that beats buy-and-hold futures.
- **Rule:** Each quarter, hold ZN and ZB in 50% slots when a 5-year rolling OLS forecast from DGS1, DGS10 and 10-year CPI inflation is positive, else bills.
- **Result:** Sharpe +0.31 against ZN and ZB buy-and-hold's +0.11 from 2006 to 2026, with a drawdown of 15.5% against 30.4% and DSR 0.925; rejected.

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

## The result

The test: `uv run python scripts/backtest.py treasury-futures-inflation-cycle`, run on 2026-12-21 on Yahoo Finance's `ZN=F` and `ZB=F` daily bars (back-adjusted by ratio at each roll, `#2836`) with point-in-time FRED `DGS1`, `DGS10`, `CPIAUCSL`, and `DTB3` (three-month bill rate on idle cash), IBKR US futures commissions, range-estimated spreads, and UK capital gains tax. After the 1,302-bar warm-up of the five-year rolling OLS regression, the backtest covers `2006-01-04` to `2026-12-17` (5,269 daily periods), as trial 1 of its family.

**Verdict label: rejected.** The strategy passed five of the six gating checks—look-ahead oracle, StepM on alpha (rejects zero at 10% family-wise error; FF5 + momentum alpha `+1.96% ± 1.03%` a year, Carhart alpha `+2.08% ± 1.04%`, `Mkt-RF` beta `−0.05`), excess after costs and tax (Sharpe over bills beats the benchmark's by `+0.008055` a period; mean excess `+0.000012` a period), maximum drawdown (`15.5%` under the `50%` cap), and mean gross exposure (`40.26%`)—but missed the deflated Sharpe ratio gate at **DSR 0.925** against the required **0.95** over 1 trial. It also missed the shared-pool check (`2,312` in-market periods, exposure-matched timing null `p = 0.106` vs `0.05`, in-market PSR `0.925` vs `0.95`).

| Metric | Strategy, net | Buy and hold (`ZN`, `ZB`) | 1/N |
| --- | ---: | ---: | ---: |
| Total | +93.3% | +61.6% | — |
| A year | +3.2% | +2.3% | +2.1% |
| Volatility | 4.7% | 7.9% | — |
| Sharpe ratio, over bills | +0.32 | +0.11 | +0.08 |
| Sortino ratio | +0.45 | +0.15 | — |
| Max drawdown | −15.5% | −30.4% | −31.1% |

Costs came to `12.2%` of capital (`10%` of the pre-cost Sharpe ratio, well within Carver's one-third limit), with turnover of `0.4%` a rebalance. Mean gross exposure was `40.3%` (`43.9%` of periods in the market, beta `0.38` to buy-and-hold and `−0.05` to the equity market).

**After the source (`2011-12-31`).** The split check passed, with positive excess return on both sides of Cieslak and Povala's baseline sample end:

| Window | Periods | Strategy net Sharpe | Benchmark Sharpe | Mean excess, a period |
| --- | ---: | ---: | ---: | ---: |
| To 2011-12-31 | 1,508 | +1.22 | +0.86 | +0.002% |
| After 2011-12-31 | 3,761 | +0.37 | +0.09 | +0.003% |

**How the signal behaved.** The rolling regression held duration through the 2008 rally (`+20.9%` net vs `+20.3%` buy-and-hold at `0.75` mean exposure), stepped back in at full exposure for 2014 (`+10.7%`), then stayed 100% in bills from 2019 through 2021 (missing the 2019–2020 bond gains of `+7.2%` and `+9.2%` while avoiding 2021's `−3.8%`). It took only part of the 2022 bond crash (`−6.0%` vs `−17.4%` at `0.37` mean exposure), stayed in bills through 2023–2025 (`+5.2%`, `+5.2%`, `+4.2%` against buy-and-hold's `+3.0%`, `−3.2%`, `+7.3%`), and re-entered in 2026 (`+5.8%` vs `−1.4%`). Despite that drawdown cut, the exposure-matched timing test placed the rule at the 89.5th percentile (`p = 0.106`), and in-market excess over the benchmark during the 2,312 invested periods was `−0.000%` a period: most of the gain came from sitting in bills during the 2021–2025 rate-hiking bear market rather than from timing within active spells. The lower tail exponent (`2.27 ± 0.14`) is more than two standard errors below 4, so kurtosis-based Sharpe standard errors may understate tail uncertainty.

**The thesis was refuted.** Criteria 1 and 3 did not fire—the net Sharpe ratio (`+0.32` vs `+0.11` and `+0.08`) beat buy-and-hold, drawdown fell in half (`−15.5%` vs `−30.4%`), and the post-2011 out-of-sample split held (`+0.37` vs `+0.09`, mean excess `+0.003%`/period)—but Criterion 2 fired because DSR (`0.925`) fell short of `0.95`. In a 21-year Treasury sample covering roughly two full rate cycles, the signal moved in the paper's direction yet did not clear the multiple-testing hurdle.

## What it did without

- **Core CPI (`CPILFESL`) and discounted decay ($\nu = 0.987$).** The rule used an equal-weight 120-month moving average of headline `CPIAUCSL` rather than Cieslak and Povala's exponentially decayed core CPI, leaving food and energy swings in $\tau_t$. Listed under `wanted` as `fred-core-cpi`.
- **Zero-coupon yields across the curve.** FRED `DGS1` and `DGS10` are indicative constant-maturity par yields, not Gürkaynak–Sack–Wright zero-coupon yields across maturities 1 to 20+ years. Listed under `wanted` as `fed-gsw-yield-curve`.
- **Pre-2000 futures history and active-contract rolls.** Yahoo's `ZN=F` and `ZB=F` begin in September 2000 (leaving trades only from 2006 after the five-year OLS warm-up) and stay on the expiring contract into its thin delivery month (`docs/tickers/ZB.md`). Listed under `wanted` as `norgate-futures`.
- **Two-step expanding estimation.** Fitting four OLS parameters on a rolling five-year window of overlapping quarterly returns adds estimation noise relative to an expanding window over decades of pre-2000 Treasury data.

## Literature issues opened

- Issue `#3771`: Review Cieslak and Povala (2015), *Expected Returns in Treasury Bonds*, *Review of Financial Studies* 28(10), 2859–2901 (`area: literature`, `priority: medium`).
- Cochrane and Piazzesi (2005) and Asness, Moskowitz and Pedersen (2013) are already reviewed in `docs/literature/bond-risk-premia.md` and `docs/literature/value-momentum-everywhere.md`; Campbell and Shiller (1991) is covered by open issue `#1332`.

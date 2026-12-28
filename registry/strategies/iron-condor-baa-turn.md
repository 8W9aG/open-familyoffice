# Sell the S&P 500 iron condor while the Baa credit spread is calm or tightening

Draw `draw-1228203452`: a revise draw for `iron-condor-calm-credit`, a daily strategy in the options market. This thesis is committed before any test. It is the second trial of the `iron-condor-calm-credit` family.

## In brief

- **Claim:** Holding the S&P 500 iron condor whenever Moody's Baa credit spread is calm or tightening beats holding it passively.
- **Rule:** Hold `CBOE-CNDR` when the 21-day mean of `FRED BAA10Y` is at or below its 126-day mean or its value 21 trading days earlier, and three-month Treasury bills otherwise.
- **Result:** Sharpe +0.37 against `CBOE-CNDR`'s +0.24 from 1986 to 2026, with a drawdown of 19.9% against 24.5%; candidate.

## Pre-test thesis

### Claim

Holding the S&P 500 iron condor (`CBOE-CNDR`) when Moody's Baa corporate bond spread (`FRED BAA10Y`) is either calm or tightening raises risk-adjusted return and cuts maximum drawdown over passive `CBOE-CNDR`. On each trading day, the rule holds `CBOE-CNDR` when the 21-trading-day mean of `FRED BAA10Y` is at or below its 126-trading-day mean, or at or below its own value 21 trading days earlier. It holds three-month Treasury bills only when the spread is both above its half-year mean and widening over the past month.

### Mechanism

An iron condor sells a one-month 20-delta put and a one-month 20-delta call on the S&P 500, buys 5-delta wings, and holds three-month Treasury bills as collateral. Sellers earn the index variance risk premium because option buyers pay above realised variance for crash protection (Carr and Wu, 2009).

The parent strategy, `iron-condor-calm-credit`, failed for two reasons. First, FRED's point-in-time vintage history for `BAMLH0A0HYM2` begins in late 2023. After warm-up, the test ran for only 648 trading days (2024 to 2026) and covered none of the three crisis windows (1998, 2008, and 2020) where credit-spread timing is meant to protect capital. Second, its level-only crossover (21-day mean below 126-day mean) stayed in Treasury bills long after a credit shock peaked. In April 2025, it avoided the initial drop but missed the sharp rebound and the rich option decay that followed.

This revision fixes both defects without tuning the parent's windows:

1. **Full credit-cycle history:** Replacing `BAMLH0A0HYM2` with `FRED BAA10Y` (Moody's Seasoned Baa Corporate Bond Yield minus the 10-year Treasury yield) extends the test back to 1986, matching `CBOE-CNDR`'s history and covering 1998, 2008, and 2020. Corporate credit spreads track equity tail risk because corporate debt embeds a short put on firm assets (Merton, 1974), and widening spreads signal weaker intermediary risk-bearing capacity ahead of market stress (Gilchrist and Zakrajšek, 2012).
2. **Faster re-entry when spreads peak:** Adding the tightening clause (`21-day mean <= 21-day mean 21 trading days earlier`) keeps the rule in Treasury bills only while credit stress is both elevated and actively worsening. Once spreads peak and begin tightening, implied volatility remains high while realised stress subsides. Re-entering `CBOE-CNDR` at that turn collects elevated option premiums instead of sitting idle in bills for months.

### Sources

- **Primary timing source:** Simon Gilchrist and Egon Zakrajšek (2012), "Credit Spreads and Business Cycle Fluctuations", *American Economic Review* 102(4), 1692–1720 (`doi:10.1257/aer.102.4.1692`, tracked in open literature issue `#1896`). Their baseline monthly sample runs from January 1973 to September 2010. **Sample end:** `2010-09-30`. **Published:** `2012-06-01`. Their paper tests credit spreads against macroeconomic activity and does not test S&P 500 options.
- **Variance risk premium source:** Peter Carr and Liuren Wu (2009), "Variance Risk Premiums", *Review of Financial Studies* 22(3), 1311–1341 (`doi:10.1093/rfs/hhn038`, reviewed in `docs/literature/variance-risk-premiums.md`).
- **Structural credit-equity link:** Robert C. Merton (1974), "On the Pricing of Corporate Debt: The Risk Structure of Interest Rates", *Journal of Finance* 29(2), 449–470 (tracked in open literature issue `#3898`).

### Dependency graph

`CBOE-CNDR` has no edges in `registry/graphs/all.json` and no ticker report in `docs/tickers/CBOE-CNDR.md`. This thesis does not use any dependency-graph edge.

### Rule and parameters

- **Universe:** `CBOE-CNDR` (the copied rule of the Cboe S&P 500 Iron Condor Index, with harness roll cost `4.9` bps a month and entry spread `9.8` bps).
- **Benchmark:** `CBOE-CNDR` bought and held.
- **Signal:** `FRED BAA10Y` (Moody's Seasoned Baa Corporate Bond Yield minus 10-Year Treasury Constant Maturity yield, daily, read as known at each trading date).
- **Parameters:** `month = 21` trading days and `half = 126` trading days, kept unchanged from `iron-condor-calm-credit`.
- **Daily decision:** On each trading day, compute the 21-trading-day mean and the 126-trading-day mean of `fred.BAA10Y`. Hold 100% `CBOE-CNDR` when the 21-day mean is at or below the 126-day mean, or when the 21-day mean is at or below its own value 21 trading days earlier. Hold three-month Treasury bills otherwise.

### Expected result and refutation

- **Expected:** Across the full 1986 to 2026 sample, stepping into Treasury bills when Baa spreads are both elevated and widening cuts the worst crisis drawdowns (1998, 2008, and 2020) while re-entering earlier after shocks preserves option decay. The rule raises the net Sharpe ratio over passive `CBOE-CNDR` after switch spreads, roll costs, and UK tax, and keeps that advantage after `2010-09-30`.
- **Refutation:** The thesis fails if `BAA10Y` reacts too slowly to sudden equity-option crashes, if false exits during widening spreads create whipsaw and switch-spread drag, or if net Sharpe, excess return after costs and tax, or the post-2010 check fails to beat passive `CBOE-CNDR`.

## Test and result

The harness tested `iron-condor-baa-turn` with `uv run python scripts/backtest.py iron-condor-baa-turn --family` from `1986-07-08` to `2026-12-24` (`10,191` trading days, `486` months) against `CBOE-CNDR` bought and held, after UK tax, monthly roll costs (`4.9` bps), and switch spreads (`9.8` bps). The verdict is **candidate**.

| Metric | `iron-condor-baa-turn` (net) | `CBOE-CNDR` buy and hold |
| --- | --- | --- |
| Total return | +653.3% | +539.9% |
| Return a year | +5.1% | +4.7% |
| Volatility | 6.2% | 8.0% |
| Sharpe ratio (over bills) | +0.37 | +0.24 |
| Sortino ratio | +0.50 | +0.32 |
| Maximum drawdown | -19.9% | -24.5% |

- **Thesis outcome:** Partly held, earning a `candidate` verdict. Switching to `FRED BAA10Y` extended the test across four decades and all three crisis windows (`1998`, `2008`, and `2020`). The rule raised annualised net return from `+4.7%` to `+5.1%`, cut volatility from `8.0%` to `6.2%`, cut maximum drawdown from `24.5%` to `19.9%`, and lifted full-sample Sharpe from `+0.24` to `+0.37`. It spent `67.2%` of days (`6,845` of `10,191`) in `CBOE-CNDR` across `78` round-trip trades. Trading costs took `10%` of pre-cost Sharpe, within Carver's one-third limit. However, the formal monthly excess-Sharpe test did not pass, so the unit did not reach `paper trade`.
- **Checks that passed:**
  - `deflated Sharpe ratio`: DSR `0.968` against `0.95` over `2` trials.
  - `StepM`: rejects zero alpha at a `10%` family-wise error rate.
  - `after the source`: over `4,080` periods after Gilchrist and Zakrajšek (2012)'s sample end (`2010-09-30`), unadjusted Sharpe was `+0.28` against the benchmark's `+0.05`, with mean excess `+0.004%` a period (before `2010-09-30`, over `6,111` periods, Sharpe was `+1.30` against `+1.03` with mean excess `-0.001%`).
  - `crisis windows`, `look-ahead oracle`, `maximum drawdown` (`19.9%` against the `50%` cap), `position` (`67.17%` mean gross exposure), `trading speed`, `risk-free rate`, `tax`, `survivorship`, `regulated venues`, and `benchmark`.
- **Checks that failed:**
  - `excess after costs and tax`: monthly Sharpe over bills trailed `CBOE-CNDR` by `-0.0049` (one-sided `p = 0.5563` over `486` months), with per-period gap `-0.001545` and mean excess `-0.000021`.
  - `pool candidate`: missed narrowly (`6,845` in-market periods, null `p = 0.052` against `0.05`, in-market return `+0.012%`, in-market PSR `0.991` against `0.95`).
  - Non-verdict warnings: `tail exponent` (`1.56 ± 0.07`) and `data quality` on `CBOE-CNDR`.
- **Factor regressions:** Five-factor plus momentum alpha is `+1.02%` a year (`SE 0.92%`, `R² = 0.074` over `10,153` periods). Carhart alpha is `+1.11%` a year (`SE 0.89%`, `R² = 0.073`). Market beta is `0.083` (`0.126` in down markets, `0.036` in up markets).
- **Family rerun:** `iron-condor-calm-credit` stayed `rejected` (`+4.8%` a year, Sharpe `+0.15`, max drawdown `-7.2%`), with its deflated Sharpe ratio updated from `0.598` over `1` trial to `0.555` over `2` trials.

## What the unit had to do without

- **Estimated pre-2014 vintages for `BAA10Y`:** ALFRED's point-in-time vintages for `BAA10Y` begin in January 2014. Earlier dates rely on the store's estimated release lag, though corporate bond yields are market prices and are rarely revised.
- **Investment-grade rather than high-yield spreads:** `BAA10Y` tracks investment-grade Baa debt rather than high-yield bonds, which react faster to credit stress.
- **Fixed option costs:** The harness applies the `2008` to `2026` mean roll cost (`4.9` bps) and entry spread (`9.8` bps) rather than daily historical option bid-ask quotes across crises.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/iron-condor-baa-turn.yaml`:

- `spx-option-quotes-before-2008` (Cboe DataShop, paid, `medium` impact): end-of-day S&P 500 option quotes to replace fixed mean roll and entry spreads with crisis spreads.
- `ice-bofa-high-yield-oas-history` (ICE Data Indices, paid, `medium` impact): full daily high-yield OAS history back to 1996 to compare directly against `BAA10Y` across crises.
- `gilchrist-zakrajsek-excess-bond-premium` (Federal Reserve Board, free, `medium` impact): higher-frequency split between expected default risk and the excess bond premium.

## Literature issues

All cited sources are already covered:

- Open literature issue `#1896` tracks Gilchrist and Zakrajšek (2012).
- `docs/literature/variance-risk-premiums.md` reviews Carr and Wu (2009).
- Open literature issue `#3898` tracks Merton (1974).

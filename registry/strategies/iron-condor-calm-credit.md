# Sell the S&P 500 iron condor only while high-yield credit spreads are calm

## In brief

- **Claim:** Holding the S&P 500 iron condor only when high-yield credit spreads are below their half-year mean beats holding it passively.
- **Rule:** Hold `CBOE-CNDR` on days when the 21-day mean of `FRED BAMLH0A0HYM2` is at or below its 126-day mean, and three-month Treasury bills otherwise.
- **Result:** Sharpe +0.15 against `CBOE-CNDR`'s +0.26 from 2024 to 2026, with a drawdown of 7.2% against 10.3%; rejected.

## Pre-test thesis

### Claim

Holding the S&P 500 iron condor (`CBOE-CNDR`) only during calm high-yield credit spreads raises risk-adjusted return and cuts maximum drawdown over passive `CBOE-CNDR`. The rule holds `CBOE-CNDR` when the 21-trading-day mean of `FRED BAMLH0A0HYM2` is at or below its 126-trading-day mean, and holds three-month Treasury bills otherwise.

### Mechanism

An iron condor sells a one-month 20-delta put and a one-month 20-delta call on the S&P 500. It buys a 5-delta put and a 5-delta call as wings, and holds three-month Treasury bills as collateral. Sellers collect the index variance risk premium because option buyers pay above realised variance for protection against large moves (Carr and Wu, 2009).

That premium turns into sharp losses when equity volatility jumps and the S&P 500 breaks past the short 20-delta strikes. Corporate credit spreads track that risk directly. Merton (1974) models corporate default risk as a short put on firm assets, so widening spreads price higher equity tail risk. Gilchrist and Zakrajšek (2012) show that widening corporate credit spreads reflect weaker risk-bearing capacity among financial intermediaries and precede economic downturns and market stress.

Existing `CBOE-CNDR` rules in this registry rebalance monthly or quarterly on equity implied volatility. A daily check on the smoothed high-yield option-adjusted spread lets the rule step into Treasury bills during credit-stress regimes. Smoothing avoids chasing daily noise and keeps switch turnover low. Option buyers who pay for crash insurance in calm regimes lose the variance risk premium to the condor seller. During widening credit regimes, the rule steps aside and avoids large downside payouts.

### Sources

- **Primary timing source:** Simon Gilchrist and Egon Zakrajšek (2012), "Credit Spreads and Business Cycle Fluctuations", *American Economic Review* 102(4), 1692–1720 (`doi:10.1257/aer.102.4.1692`, tracked in open literature issue `#1896`). Their baseline monthly sample runs from January 1973 to September 2010. **Sample end:** `2010-09-30`. **Published:** `2012-06-01`. Their paper tests credit spreads against macroeconomic activity and does not test S&P 500 options.
- **Variance risk premium source:** Peter Carr and Liuren Wu (2009), "Variance Risk Premiums", *Review of Financial Studies* 22(3), 1311–1341 (`doi:10.1093/rfs/hhn038`, reviewed in `docs/literature/variance-risk-premiums.md`). Their OptionMetrics sample runs from January 1996 to February 2003, with Advance Access publication on 10 April 2008.
- **Structural credit-equity link:** Robert C. Merton (1974), "On the Pricing of Corporate Debt: The Risk Structure of Interest Rates", *Journal of Finance* 29(2), 449–470 (tracked in open literature issue `#3898`).

### Dependency graph

`CBOE-CNDR` has no edges in `registry/graphs/all.json` and no ticker report in `docs/tickers/CBOE-CNDR.md`. This thesis does not use any dependency-graph edge.

### Rule and parameters

- **Universe:** `CBOE-CNDR` (the copied rule of the Cboe S&P 500 Iron Condor Index, with harness roll cost `4.9` bps a month and entry spread `9.8` bps).
- **Benchmark:** `CBOE-CNDR` bought and held.
- **Signal:** `FRED BAMLH0A0HYM2` (ICE BofA US High Yield Index Option-Adjusted Spread, daily, as known at each trading date).
- **Parameters:** `month = 21` trading days (one trading month, matching the monthly option cycle) and `half = 126` trading days (six trading months, the medium-term credit baseline).
- **Daily decision:** On each trading day, compute the 21-trading-day mean and the 126-trading-day mean of `fred.BAMLH0A0HYM2`. Hold 100% `CBOE-CNDR` when the 21-day mean is at or below the 126-day mean. Hold three-month Treasury bills otherwise.

### Expected result and refutation

- **Expected:** Stepping into Treasury bills during widening credit regimes cuts the worst crisis drawdowns, such as 1998, 2008, and 2020. The rule raises the Sharpe ratio and net return over passive `CBOE-CNDR` after switch spreads, roll costs, and tax. That gain holds over the full sample from 1997 and after `2010-09-30`.
- **Refutation:** The thesis fails if the credit-spread filter reacts too slowly to sudden equity crashes or misses post-crash rebounds where option premiums are richest. It also fails if switch spreads erase the gain so that net Sharpe, excess return, or the post-2010 check fails to beat passive `CBOE-CNDR`.

## Test and result

The harness tested `iron-condor-calm-credit` from `2024-05-28` to `2026-12-24` (`648` trading days) against `CBOE-CNDR` bought and held, after UK tax, monthly roll costs (`4.9` bps), and switch spreads (`9.8` bps). The verdict is **rejected**.

| Metric | `iron-condor-calm-credit` (net) | `CBOE-CNDR` buy and hold |
| --- | --- | --- |
| Total return | +12.8% | +15.5% |
| Return a year | +4.8% | +5.8% |
| Volatility | 4.2% | 7.4% |
| Sharpe ratio (over bills) | +0.15 | +0.26 |
| Sortino ratio | +0.20 | +0.36 |
| Maximum drawdown | -7.2% | -10.3% |

- **Thesis outcome:** Refuted. The credit-spread filter cut volatility from `7.4%` to `4.2%` and cut maximum drawdown from `10.3%` to `7.2%`. It exited on 14 March 2025 ahead of the `-3.18%` drop on 4 April 2025. The 21-day and 126-day crossover then stayed in Treasury bills through the sharp rebound (`+5.05%` on 9 April 2025). It also missed rich option decay in spring 2025. Over the full test, the rule spent `61.6%` of days (`399` of `648`) in `CBOE-CNDR` across five round-trip trades. Total costs were `1.43%` of capital (`10%` of pre-cost Sharpe, inside Carver's one-third limit).
- **Checks that failed:**
  - `deflated Sharpe ratio`: DSR `0.598` against `0.95` over `1` trial.
  - `StepM`: does not reject zero alpha at a `10%` family-wise error rate.
  - `excess after costs and tax`: monthly Sharpe over bills trails `CBOE-CNDR` by `-0.0632` (one-sided `p = 0.6494` over `32` months), with mean excess `-0.000055` a period.
  - `pool candidate`: fails (`399` in-market periods, null `p = 0.632` against `0.05`, in-market return `+0.004%`, in-market PSR `0.596` against `0.95`).
- **Checks that passed:** `look-ahead oracle`, `maximum drawdown` (`7.2%` against the `50%` cap), `position` (`61.57%` mean gross exposure), `risk-free rate`, `tax`, `survivorship`, `regulated venues`, `trading speed`, and `benchmark`.
- **After the source:** All `648` periods fall after Gilchrist and Zakrajšek (2012)'s sample end (`2010-09-30`). The check failed as a warning: unadjusted total-return Sharpe was `+1.28` against the benchmark's `+0.93`, and mean excess was `-0.004%` a period.
- **Factor regressions:** Five-factor plus momentum alpha is `-0.19%` a year (`SE 3.01%`, `R² = 0.019` over `610` periods). Market beta is `0.032` (`0.074` in down markets, `-0.008` in up markets).

## What the unit had to do without

- **Short point-in-time credit history:** FRED's point-in-time vintage history for `BAMLH0A0HYM2` begins in late 2023. After the 126-trading-day warm-up, the test runs for only `2.6` years (`648` days) and covers none of the three crisis windows (`1998`, `2008`, and `2020`). The `crisis windows` warning failed for that reason.
- **Fixed option costs:** The harness uses the `2008` to `2026` mean roll cost (`4.9` bps) and entry spread (`9.8` bps). It does not use daily historical bid-ask quotes for each leg of the iron condor.
- **No excess bond premium split:** `BAMLH0A0HYM2` mixes expected default risk with the excess bond premium that Gilchrist and Zakrajšek (2012) isolate.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/iron-condor-calm-credit.yaml`:

- `spx-option-quotes-before-2008` (Cboe DataShop, paid, `medium` impact): daily bid-ask quotes for S&P 500 index options to replace fixed mean roll and switch spreads with measured crisis spreads.
- `gilchrist-zakrajsek-excess-bond-premium` (Federal Reserve Board, free, `medium` impact): higher-frequency decomposition of high-yield credit spreads into expected default risk and the excess bond premium.

## Literature issues

All cited sources are already covered:

- Open literature issue `#1896` tracks Gilchrist and Zakrajšek (2012).
- `docs/literature/variance-risk-premiums.md` reviews Carr and Wu (2009).
- Open literature issue `#3898` tracks Merton (1974).

**Note, 2026-12-28 (`draw-1228203452`): the family now has two trials.** `iron-condor-baa-turn` replaces `FRED BAMLH0A0HYM2` with `FRED BAA10Y` across 1986 to 2026 and re-enters when the 21-day mean is tightening. It earned a `candidate` verdict (Sharpe `+0.37` against `+0.24`, drawdown `19.9%` against `24.5%`). The family rerun updates this unit's deflated Sharpe ratio from `0.598` over `1` trial to `0.555` over `2` trials. Its returns and its `rejected` verdict did not change.

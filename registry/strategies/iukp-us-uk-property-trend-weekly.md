# UK property shares when US and UK property 12-month trends agree, weekly

Draw `draw-1230194443`: a revise draw for a weekly strategy in the real estate market, revising `iukp-us-property-lead-weekly` as trial 2 in `family: iukp-us-property-lead-weekly`. This thesis was committed before any test.

## In brief

- **Claim:** Holding `IUKP.L` only when both US (`VNQ`) and UK (`IUKP.L`) property 12-month trends are positive cuts turnover and beats `IUKP.L` bought and held.
- **Rule:** Each week, hold `IUKP.L` when both `VNQ` and `IUKP.L` rose over the last 252 daily bars, else three-month Treasury bills.
- **Result:** Sharpe -0.36 against `IUKP.L`'s +0.05 from 2014 to 2026, with a drawdown of 50.6% against 52.2%; rejected.

## The claim

Replacing the noisy one-month US property lead with a twelve-month trend agreement between US and UK property shares fixes the two main failures of `iukp-us-property-lead-weekly`: excessive weekly turnover and blindness to UK-specific downturns. At the start of each week, hold `IUKP.L` (iShares UK Property UCITS ETF) when both `VNQ` (US REITs) and `IUKP.L` rose over the last 252 daily bars, and hold three-month Treasury bills otherwise. This rule should earn a higher net Sharpe ratio and a smaller maximum drawdown than `IUKP.L` bought and held.

## What failed in `iukp-us-property-lead-weekly`

`iukp-us-property-lead-weekly` held `IUKP.L` whenever `VNQ`'s 21-day return was positive and was **rejected** (Sharpe `-0.22` against `IUKP.L`'s `+0.12`, drawdown `-53.8%` against `-52.2%`). Two specific failures drove that result:

- **One-month whipsaw and cost drag.** Checking a 21-day return weekly triggered 84 round trips and burned 60% of capital in trading costs (about 36 bp per side on `IUKP.L`'s estimated spread). Moreover, `VNQ` and `IUKP.L` have a 0.68 contemporaneous monthly correlation, so the 21-day US gate acted as a noisy short-term trend filter with a negative predictive slope (`-0.03`, `t = -1.2`).
- **Blindness to UK-specific shocks.** The original rule ignored `IUKP.L`'s own price history, so it stayed exposed during UK-specific downturns such as the June 2016 Brexit referendum and the September 2022 gilt crisis whenever US REITs held up.

## The mechanism

- **Slow global real-rate and property cycles.** Listed property in both the US and the UK depends on long-term real interest rates, commercial credit availability, and refinancing cycles. Those macro regimes persist over quarters rather than single weeks. Requiring `VNQ`'s 252-day return to be positive keeps the cross-market US macro signal of `iukp-us-property-lead-weekly` at a horizon where rate cycles actually persist.
- **Local confirmation against UK shocks.** Requiring `IUKP.L`'s own 252-day return to be positive exits UK property during local shocks (such as Brexit or gilt-market stress) even if US REITs remain positive.
- **Lower turnover.** A 252-day return changes sign far less often than a 21-day return, cutting round trips and preserving capital against `IUKP.L`'s ~36 bp estimated per-side spread.
- **Who loses.** Unhedged holders of UK property shares absorb full multi-year rate-hike and refinancing drawdowns, while short-horizon traders churn against wide ETF spreads.
- **What could break it.** A 252-day lookback reacts late to sudden crashes (such as March 2020) and exits late into V-shaped rebounds. In a range-bound, choppy market (such as UK property after 2016), even a 12-month filter can lag buy-and-hold if whipsaws still happen near zero.

## The sources

- **Rapach, Strauss and Zhou (2013)**, *"International Stock Return Predictability: What Is the Role of the United States?"*, *Journal of Finance* 68(4), 1633–1662 (`sample_end: 2010-12-31`, `published: 2013`, open literature issue `#4964`). The family root source motivating the US-to-UK cross-market signal.
- **Moskowitz, Ooi and Pedersen (2012)**, *"Time Series Momentum"*, *Journal of Financial Economics* 104(2), 228–250 (`sample_end: 2009-12-31`, `published: 2012`, reviewed in [`docs/literature/time-series-momentum.md`](../../docs/literature/time-series-momentum.md)). Documents 12-month time-series momentum across equity indices and macro assets, motivating the move from 21 bars to 252 bars.
- **Combining the two on `IUKP.L` and `VNQ` is this revision's step.** Neither paper tests a dual US/UK listed-property 12-month trend agreement at a weekly horizon.

## What the dependency graph says

The latest dependency graph build records no usable edge for `VNQ` ([`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md), section 4), and `IUKP.L` has no ticker report and no usable edge in the graph. This thesis therefore uses no edge from the dependency graph.

## The exact rule

- **Family:** `iukp-us-property-lead-weekly` (trial 2).
- **Tickers:** `IUKP.L` (iShares UK Property UCITS ETF, priced in pence and converted to USD by the harness).
- **Reads:** `VNQ` (Vanguard Real Estate ETF, read and never held).
- **Horizon:** `weekly`.
- **Parameters:** `year: 252` (252 daily bars, about 12 months), `zero: 0`.
- **Condition:** `return(ticker(VNQ), year) > $zero and return(price, year) > $zero`.
- **Sizing:** `weights: equal`, `side: long`. Hold 100% `IUKP.L` when both 252-day returns are positive, else three-month Treasury bills.
- **Benchmark:** `IUKP.L` bought and held.

## The expected result, and what refutes it

- **Expected:** Far fewer round trips and lower cost drag than `iukp-us-property-lead-weekly`, a maximum drawdown well below the 50% cap and below `IUKP.L`'s `-52.2%`, and a positive net Sharpe ratio above `IUKP.L`'s `+0.12`.
- **Refuted if:** The net Sharpe ratio is at or below `IUKP.L` bought and held, the maximum drawdown stays above 50% or is not materially smaller than `IUKP.L`'s, or the strategy fails the deflated Sharpe ratio over the 2-trial family (`family: iukp-us-property-lead-weekly`).

## The result

The verdict is **rejected**, and the thesis is refuted (`backtests/iukp-us-uk-property-trend-weekly.json`). The backtest covers `2014-01-07` to `2026-12-29` (`3,279` daily bars, `156` months, `37.3%` time in market, `1,224` in-market periods) in US dollars after costs and UK tax:

| Metric | `iukp-us-uk-property-trend-weekly` (net) | `IUKP.L` bought and held |
| --- | ---: | ---: |
| Annualised return | -3.1% | +0.3% |
| Total return | -33.3% | +4.5% |
| Annualised volatility | 12.0% | 23.8% |
| Sharpe ratio | -0.36 | +0.05 |
| Sortino ratio | -0.48 | +0.06 |
| Maximum drawdown | -50.6% | -52.2% |

- **Verdict checks:** The revision passes the look-ahead oracle and position exposure (`37.21%` mean gross exposure). It fails the deflated Sharpe ratio (`0.083` against `0.95` over `2` trials in `family: iukp-us-property-lead-weekly`), `StepM`, `excess after costs and tax` (monthly Sharpe gap `-0.0892`, one-sided `p = 0.8954` over `156` months; mean daily excess `-0.020%`), `maximum drawdown` (`50.6%` over the `50%` cap), `pool candidate` (`null p = 0.946`, in-market return `-0.047%`, in-market PSR `0.093`), and `trading speed` (pre-cost return is not positive).
- **After the source (Rapach, Strauss and Zhou 2013, sample end `2010-12-31`):** Every bar (`3,279` periods) falls after the source sample. Pre-tax Sharpe is `-0.20` against `IUKP.L`'s `+0.13` (mean excess `-0.022%` a period).
- **Factor attribution and asymmetry:** FF5 + momentum alpha is `-6.4% ± 3.7%` a year (`R² = 0.041`, `3,156` periods) and Carhart alpha is `-6.2% ± 3.7%` a year (`R² = 0.038`). Market beta is `0.13`, split asymmetrically into `0.23` in down markets versus `0.02` in up markets.
- **Why it failed:** Moving from 21 bars to 252 bars and requiring `IUKP.L` confirmation cut trades from 84 round trips (`60%` costs) to `27` trades (`17.3%` costs, turnover `0.0162`) and halved volatility (`12.0%` vs `23.8%`). However, the strategy still lost money before costs (`-0.047%` per in-market day, exposure-null `p = 0.946`) and stayed above the `50%` drawdown cap (`-50.6%`). Over 2014–2026, UK listed property was choppy and range-bound in USD terms (`+0.3%/yr`), so a 12-month trend filter entered late near local peaks and absorbed sharp reversals (down-market beta `0.23` vs up-market beta `0.02`).
- **Family rerun:** Rerunning the family (`--family`) updated `backtests/iukp-us-property-lead-weekly.json` to `2` trials; its DSR moved from `0.211` to `0.164` and its verdict remains **rejected**.

## What it did without

- **No pre-2013 UK property history:** `IUKP.L` prices begin in 2013, and the 252-day lookback starts the backtest on `2014-01-07`, leaving out both the 2007–2009 cycle and the entire Rapach, Strauss and Zhou (2013) sample.
- **Range-estimated spread:** Without a quoted London Stock Exchange spread for `IUKP.L`, the harness applies its daily-range estimate (~36 bp per side). Even with zero costs, the rule's pre-cost return is negative.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/iukp-us-uk-property-trend-weekly.yaml`:

- `IUKP.L quoted bid/ask spread` (London Stock Exchange or iShares, free, medium impact): measured quoted spreads in place of daily-range estimates.
- `ftse-epra-nareit-uk-total-return` (FTSE Russell, paid, medium impact): UK listed property total returns prior to 2013, covering the 2007–2009 cycle and the 1980–2010 source sample.

## Literature issues

- Rapach, Strauss and Zhou (2013): covered by existing open literature issue `#4964`.
- Moskowitz, Ooi and Pedersen (2012): already reviewed in [`docs/literature/time-series-momentum.md`](../../docs/literature/time-series-momentum.md).

# UK property shares when US and UK property 12-month trends agree, weekly

Draw `draw-1230194443`: a revise draw for a weekly strategy in the real estate market, revising `iukp-us-property-lead-weekly` as trial 2 in `family: iukp-us-property-lead-weekly`. This thesis was committed before any test.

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

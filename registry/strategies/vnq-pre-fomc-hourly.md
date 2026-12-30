# Real estate investment trusts in the 24 hours before each FOMC statement

## In brief

- **Claim:** US equity REITs rise in the 24 hours before each scheduled FOMC statement, as broad equities do.
- **Rule:** Hold VNQ from 24 hours before each scheduled FOMC statement to 2 hours before it, else bills.
- **Result:** +2.7% a year against bills' +1.9% from 2004 to 2026, Sharpe +0.26, with a drawdown of 13.6%; rejected.

## The claim

US equity real estate investment trusts (`VNQ`) rise in the 24 hours before each scheduled Federal Open Market Committee (FOMC) policy statement, just as broad US equities do. Holding `VNQ` from about 24 hours before each scheduled statement to 2 hours before it, and three-month Treasury bills at all other times, earns a positive excess return over bills after trading costs and stays mostly out of the market during REIT crashes.

## The mechanism

Lucca and Moench (2015) show that the S&P 500 rose by about 49 basis points on average in the 24 hours before each scheduled FOMC announcement from September 1994 to March 2011, while nominal Treasury securities and money-market futures showed no such drift. That contrast points to a fall in the price of equity-market risk ahead of the resolution of monetary-policy uncertainty, rather than a drift in risk-free rates.

US equity REITs carry large short-run equity-market exposure alongside direct sensitivity to Federal Reserve policy. `docs/tickers/VNQ.md` (section 4) reports a daily beta of `1.10 ± 0.05` for `VNQ` against `SPY` (correlation `0.738`), and Banati, van Hofwegen, Wander, and Tremblay (2015) find that Fama–French equity factors explain `57.6%` of monthly equity REIT return variance (with a 4-factor market beta of `0.81`) versus `0.06%` for a standalone Treasury bond factor. Because `VNQ` bears full equity-market beta rather than the small equity beta of corporate credit (`HYG`), a pre-FOMC fall in the equity risk premium should lift `VNQ` by roughly the same order of magnitude as `SPY`—about 45 to 55 basis points per window in the pre-2011 sample, and smaller after 2011 as the published drift weakened.

Who loses: investors who reduce equity and rate-sensitive real estate risk, or hedge it, ahead of scheduled FOMC statements and re-enter after the decision.

The risk is that `VNQ` is far more volatile than `SPY` (`28.13%` annual volatility versus `SPY`, with a `73.07%` Global Financial Crisis drawdown) and carries wider estimated hourly trading spreads. If the post-2011 drift is small, higher volatility and round-trip trading costs can overwhelm the edge even across only eight windows per year.

## The sources

- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371. Reviewed in `docs/literature/pre-fomc-drift.md`. The intraday sample ends in March 2011 (`sample_end: 2011-03-31`), and the paper was published in 2015 (`published: 2015`). The paper tests broad stock indices, Treasuries, and money-market futures, not equity REITs specifically, so a pre-FOMC drift in `VNQ` is an out-of-asset extension of the paper's mechanism.
- Banati, G., van Hofwegen, L., Wander, S., and Tremblay, S. (2015). Interest Rate Risk of Real Estate Investment Trusts. NYU Stern MSRM Capstone Report, May 2015. Reviewed in `docs/literature/reit-interest-rate-risk.md`. Shows that equity market factors dominate monthly equity REIT variance alongside a positive contemporaneous bond beta.
- The 24-hour to 2-hour window copies `pre-fomc-drift-hourly` (which tests Lucca and Moench's window on `SPY` hourly bars) and `hyg-pre-fomc-hourly` (which tests it on `HYG` hourly bars) with zero parameter search.

## What the dependency graph says

`docs/tickers/VNQ.md` (section 4) reports that the latest dependency graph records no usable edge for `VNQ`. This draw (`draw-1228223409`) also suggests no dependency-graph edges. This rule uses no dependency-graph edge; it tests an event-calendar mechanism tied to scheduled FOMC statements.

## The exact rule

- Ticker: `VNQ` (Vanguard Real Estate ETF), the only registered real estate ticker with multi-decade hourly history (`alpha-vantage-intraday`, starting October 2004).
- Horizon: hourly. Benchmark: cash (`DTB3`, three-month Treasury bills).
- Event calendar: `macro-calendar`, symbol `fomc.statement`, scheduled statements only (`field: scheduled`), known from 1 January of each year.
- Parameters: `lead_hours: 24`, `cutoff_hours: 2`.
- Signal: hold `VNQ` when the next scheduled FOMC statement is at most 24 hours away and more than 2 hours away: `before(macro-calendar, fomc.statement, lead_hours, scheduled) and not before(macro-calendar, fomc.statement, cutoff_hours, scheduled)`. For a 14:00 New York statement, that holds `VNQ` from the 15:30 bar on the prior session through the close of the 12:30 bar on statement day, exiting before the announcement.
- Sizing: long only, equal weight (`100%` in `VNQ` when the condition holds, three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: a positive excess return over three-month Treasury bills after costs, with a small maximum drawdown because the portfolio is in `VNQ` for only about 3% of hourly bars (~8 windows per year), and a stronger per-window return before March 2011 than after it.

Refuted if any of these holds:

1. Net return fails to beat three-month Treasury bills or net Sharpe ratio is not above zero.
2. Excess return turns negative after the March 2011 sample end of Lucca and Moench (2015) (`after the source` fails).
3. Trading costs erase the gross excess return or the strategy fails the harness's statistical checks (DSR / StepM / null test).

## The test and the result

Tested as `registry/strategies/vnq-pre-fomc-hourly.yaml` (`backtests/vnq-pre-fomc-hourly.json`) on `VNQ` hourly bars from `2004-10-01` to `2026-12-24` (`39,022` hourly bars, `267` months, `177` round-trip FOMC windows, `937` in-market bars, `2.29%` mean gross exposure).

| Metric | Strategy (net) | Bills (`DTB3`) |
| --- | ---: | ---: |
| Total return | +37.8% | +50.3% |
| Annual return | +1.5% | +1.8% |
| Volatility (annual) | 3.6% | 0.2% |
| Sharpe ratio | -0.10 | — |
| Sortino ratio | -0.16 | — |
| Maximum drawdown | -20.4% | -0.0% |

**Verdict:** `rejected`. The thesis did not hold, and all three refutation criteria triggered:

- **Full-sample excess and statistical checks:** Net return (`+1.5%` a year) trailed three-month Treasury bills (`+1.8%` a year), with a net Sharpe ratio of `-0.10`. The strategy failed `excess after costs and tax` (monthly Sharpe gap `-0.1681`, one-sided `p = 0.9190` over `267` months; mean excess `-0.000005` per bar), `deflated Sharpe ratio` (`0.320` against `0.95` over 1 trial), `StepM` (alpha not rejected against zero at 10% FWER), and `pool candidate` (`937` in-market bars, null `p = 0.745` against `0.05`, in-market return `-0.008%`, in-market PSR `0.319` against `0.95`).
- **After the source (`2011-03-31`):** Before Lucca and Moench's sample end (`11,379` bars from October 2004 to March 2011), `VNQ` showed a strong pre-FOMC drift (Sharpe `+1.12`, mean excess `+0.0016%` per bar). After `2011-03-31` (`27,643` bars), the edge vanished (Sharpe `+0.01`, mean excess `-0.001%` per bar), failing the `after the source` check.
- **Costs and drawdown:** Range-estimated hourly trading costs summed to `50.9%` of capital over `177` round trips, taking `55%` of the pre-cost Sharpe ratio and failing the `trading speed` warning (over Carver's one-third limit). Even with only `2.4%` of hours in the market, `VNQ`'s crisis-session swings inside FOMC windows produced a `-20.4%` maximum drawdown (still under the `50%` cap).

## What the unit had to do without

- **Minute-level execution boundaries:** Alpha Vantage hourly bars start on the half-hour, so the 13:30 bar straddles a 14:00 FOMC announcement. Exiting at the close of the 12:30 bar (13:30 ET) and entering at 15:30 ET the prior day shifts Lucca and Moench's 14:00-to-13:45 window by 30 to 90 minutes.
- **Quoted bid-ask spreads:** Without historical intraday NBBO quotes for `VNQ`, the harness estimates spreads from hourly price ranges, which overstate trading costs during volatile FOMC sessions.
- **Pre-2004 REIT history:** `VNQ` launched in September 2004, leaving out the 1994–2004 decade of Lucca and Moench's original sample and the 1998 LTCM crisis window.

## Datasets wanted

Recorded under `wanted` in `registry/strategies/vnq-pre-fomc-hourly.yaml`:

- `VNQ minute bars, 2004 to now` (Polygon.io or Databento, paid, low impact): tests Lucca and Moench's exact 14:00-to-13:45 window without hourly bar truncation.
- `VNQ quoted bid/ask spreads` (Polygon.io or NYSE TAQ, paid, low impact): replaces range-estimated hourly spreads with actual quoted spreads across the eight annual round trips.

## Literature issues

None opened. Both cited sources already have literature reviews in `docs/literature/`: Lucca and Moench (2015) in `docs/literature/pre-fomc-drift.md` and Banati, van Hofwegen, Wander, and Tremblay (2015) in `docs/literature/reit-interest-rate-risk.md`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.45% | +2.66% |
| Sharpe ratio, net | -0.099 | +0.257 |
| Maximum drawdown | -20.4% | -13.6% |
| Costs, of capital | 50.9% | 19.4% |
| Deflated Sharpe ratio | 0.320 | 0.887 |

The verdict does not change.

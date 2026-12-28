# Real estate investment trusts in the 24 hours before each FOMC statement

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

# Long-term Treasuries held during US daytime hours only

Draw `draw-1207235628`: an explore draw (`strategies`, `bonds`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** Holding TLT only during US daytime hours beats buying and holding TLT around the clock after costs and tax.
- **Rule:** Hold TLT from 10:30 to 16:00 New York time and three-month Treasury bills from 16:00 to 10:30.
- **Result:** Sharpe −0.33 and −1.4% a year, against TLT's +0.15 and +2.9% a year, from 2002 to 2026, with a drawdown of 52% against 50%; rejected.

## The claim

Holding `TLT` (iShares 20+ Year Treasury Bond ETF) during US daytime trading hours (10:30 to 16:00 New York time) and holding three-month Treasury bills (`DTB3`) from 16:00 to 10:30 New York time beats buying and holding `TLT` around the clock on a risk-adjusted basis after costs and tax.

## The mechanism

In equities, returns accrue predominantly overnight while daytime returns are flat or negative (Lou, Polk and Skouras, 2019). Hendershott, Livdan and Rösch (2020) show that the Capital Asset Pricing Model splits into opposite regimes between night and day: the Security Market Line slopes up overnight and down during the trading day, and its implied risk-free intercept is much higher during the day than at night. Consistent with that implied risk-free rate shift, they document that US Treasury futures earn positive and statistically significant returns during US daytime hours and zero or negative returns overnight.

Two economic mechanisms connect this daytime Treasury drift to who pays for it:

- **Day-night risk bearing and margin constraints.** Hendershott, Livdan and Rösch (2020) link the downward-sloping daytime Security Market Line and higher daytime risk-free return to institutional daytime trading and funding constraints. Investors who seek high-beta exposure overnight and de-risk or hedge into safe assets during regular US hours push Treasury prices down overnight and up during the day.
- **Dealer overnight inventory costs.** Adrian, Capponi, Fleming, Vogt and Zhang (2020) model principal trading firms and primary dealers in US Treasuries facing balance-sheet and overnight inventory costs. Market makers price end-of-day inventory risk into late-session quotes and offload duration risk across trading windows, creating systematic session-level return differences between US cash hours and overnight sessions.

Holding `TLT` only during US daytime hours and parking capital in three-month bills overnight directly tests whether a liquid Treasury ETF captures this daytime-versus-overnight return spread net of daily round-trip transaction costs.

## The sources

- Hendershott, T., Livdan, D. and Rösch, D. (2020). Asset pricing: A tale of night and day. *Journal of Financial Economics* 138(3), 635–662. DOI: `10.1016/j.jfineco.2020.06.006`. Core sample: 1992 to 2016 (`sample_end: 2016`, `published: 2020`). This is the primary source and sets the spec's `source` split. A literature issue will be opened for it.
- Adrian, T., Capponi, A., Fleming, M. J., Vogt, E. and Zhang, H. (2020). Intraday market making with overnight inventory costs. *Journal of Financial Markets* 50, 100564 (originally FRBNY Staff Report No. 796, October 2016). A literature issue will be opened for it.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.

## The exact rule

- Ticker: `TLT` (iShares 20+ Year Treasury Bond ETF, 100% US Treasuries, quoted spread 1 bp since 2001-04-09, hourly bars from `alpha-vantage-intraday` starting July 2002).
- Horizon: `hourly`. Benchmark: `TLT` (buy-and-hold `TLT`).
- Parameters: `open_hour: 9.5`, `close_hour: 15.5`.
- Decision bars: Alpha Vantage's regular-session hourly bars start at 09:30, 10:30, 11:30, 12:30, 13:30, 14:30 and 15:30 New York time and close an hour later (15:30 closes at 16:00).
- Entry and exit condition (`when`): `clock(America/New_York) >= $open_hour and clock(America/New_York) < $close_hour`.
  - At the 09:30 decision bar (`clock = 9.5`), the condition is true, so the strategy buys `TLT` at the 10:30 New York close and holds it across the 10:30, 11:30, 12:30, 13:30 and 14:30 bars without rebalancing.
  - At the 15:30 decision bar (`clock = 15.5`), the condition is false, so the strategy sells `TLT` at the 16:00 New York close and holds three-month Treasury bills (`DTB3`) across the overnight session and the 09:30 to 10:30 opening bar.
  - On early-close US holiday sessions (ending at 13:00 New York time, roughly three days a year), no 15:30 bar occurs, so the position remains in `TLT` overnight until the next regular session's 15:30 bar.
- Score: `price`. Sizing: `weights: equal`, `side: long`.

No parameters are tuned; the window directly mirrors the regular-session complement of `equity-etf-overnight` on the Alpha Vantage hourly grid.

## The result expected, and what refutes it

Expected: `TLT`'s gross daytime returns (10:30 to 16:00 New York time) exceed its gross overnight-plus-open returns (16:00 to 10:30 New York time), lowering realised volatility relative to `TLT` buy-and-hold and lifting gross Sharpe. However, trading in and out of `TLT` once per trading day (about 250 round trips a year) incurs half-spread and Interactive Brokers commission costs of roughly 2.5% to 3.0% a year even at a 1 bp quoted spread. Moreover, Alpha Vantage's hourly grid forces entry at 10:30 rather than the 09:30 official open, leaving out the first hour of US equity-market trading. Net returns after costs and tax may therefore fail to beat `TLT` buy-and-hold or clear the harness's cost-drag and multiple-testing bars.

Refuted if any of the following holds:

1. `TLT`'s gross daytime return (10:30 to 16:00) is lower than or statistically indistinguishable from its gross overnight-plus-open return (16:00 to 10:30), or gross Sharpe fails to beat `TLT` buy-and-hold.
2. After costs and UK tax, the strategy fails to beat `TLT` buy-and-hold and exposure-matched `TLT` buy-and-hold, or fails the harness's gating checks (`excess after costs and tax`, `trading speed`, `DSR`, or `StepM`).
3. Any in-sample daytime advantage disappears after 2016 (`after the source` check, 2017 to 2026).

Pre-registered diagnostic: decompose `TLT`'s hourly gross returns into daytime (10:30 to 16:00) versus overnight-plus-open (16:00 to 10:30) over the full sample, pre-2017 (2002 to 2016), and post-2016 (2017 to 2026), and compare gross returns against transaction-cost drag.

## The test and the result

Backtested in `backtests/tlt-daytime-session.json` over `2002-07-30` to `2026-12-04` (42,792 hourly bars, 24.4 years) and verified identically on Modal (`scripts/verify_backtests.py`).

**Verdict: `rejected`.** The thesis is refuted on all three criteria.

| Metric | `tlt-daytime-session` (net) | `TLT` buy and hold |
| --- | --- | --- |
| Total return | −29.9% | +101.3% |
| Return a year | −1.4% (−1.45%) | +2.9% (+2.92%) |
| Volatility | 8.6% | 13.5% |
| Sharpe ratio | −0.33 | +0.15 |
| Sortino ratio | −0.47 | +0.21 |
| Max drawdown | −51.8% (`2003-05-23` to `2022-11-09`) | −50.3% |

- **Gating checks:** Passed `look-ahead oracle` and `position` (mean gross exposure 86.01%, time in market 86.24%). Failed **deflated Sharpe ratio** (`DSR = 0.050` against 0.95 over 1 trial), **StepM** (10% family-wise error rate), and **excess after costs and tax** (`−0.000024` a period over `TLT` buy-and-hold; `−0.000023` over exposure-matched buy-and-hold; `−0.000018` over `AGG`).
- **Transaction costs destroyed the strategy:** Daily round-trip turnover averaged `0.279` per hourly bar (roughly 250 round trips a year). Total trading costs consumed **104.1% of starting capital** (`costs: 1.041`), absorbing **129% of pre-cost Sharpe** and failing the `trading speed` check (limit 33%).
- **After-the-source check (`2016-12-31`, `Hendershott, Livdan and Rösch, 2020`): failed.** Before 2017 (25,346 periods), net strategy return was −20.0% (Sharpe −0.14) against `TLT`'s +133.0% (Sharpe +0.52, mean excess `−0.000045` a period). After 2016 (17,446 periods), net strategy return was −12.4% (Sharpe −0.11) against `TLT`'s −13.6% (Sharpe −0.03, mean excess `−0.000003` a period; bills returned +28.8%).
- **Factor regressions and calendar extremes:** FF5 plus momentum alpha was −1.9% a year (`SE = 1.8%`, `Mkt-RF` loading −0.096, `R^2 = 4.8%`); Carhart alpha was −1.8% (`SE = 1.8%`). Worst net years were `2013` (−19.1% vs `TLT` −13.8%), `2020` (−18.6% vs `TLT` +17.8%, missing the Covid overnight flight to safety), `2012` (−13.4% vs +2.2%) and `2009` (−11.3% vs −22.2%). Best years were `2011` (+27.8% vs +33.2%), `2023` (+12.1% vs +2.3%), `2017` (+11.9% vs +8.8%) and `2002` (+7.8% vs +10.0%).

### Pre-registered diagnostic: daytime versus overnight-plus-open gross returns

Decomposing `TLT`'s raw hourly total returns (including ex-date dividends) across 6,126 trading sessions reveals why the rule failed both before and after costs:

| Span | Daytime `10:30–16:00` | Overnight + open `16:00–10:30` | Day minus night+open |
| --- | --- | --- | --- |
| Full (`2002–2026`, `n = 6,126`) | +0.92 bps/day (`t = +1.31`, +1.96%/yr, vol 8.8%) | +0.82 bps/day (`t = +0.96`, +1.52%/yr, vol 10.6%) | +0.10 bps/day (`t = +0.10`) |
| Pre-2017 (`2002–2016`, `n = 3,631`) | +0.97 bps/day (`t = +1.07`, +2.08%/yr) | +1.97 bps/day (`t = +1.93`, +4.58%/yr) | −1.00 bps/day (`t = −0.78`) |
| Post-2016 (`2017–2026`, `n = 2,495`) | +0.86 bps/day (`t = +0.77`, +1.79%/yr) | −0.85 bps/day (`t = −0.58`, −2.77%/yr) | +1.71 bps/day (`t = +0.92`) |
| Post-2020 (`2021–2026`, `n = 1,488`) | +1.42 bps/day (`t = +1.02`, +3.26%/yr) | −4.15 bps/day (`t = −2.06`, −10.62%/yr) | +5.57 bps/day (`t = +2.31`) |

Two findings stand out:

1. **No full-sample daytime advantage before costs.** Over 2002 to 2026, `TLT`'s daytime (`10:30–16:00`) mean return (+0.92 bps/day) was virtually identical to its overnight-plus-open (`16:00–10:30`) return (+0.82 bps/day; difference +0.10 bps/day, `t = +0.10`). Even before costs, dropping the overnight-plus-open window forfeited +1.52%/yr of gross `TLT` return (mainly during the 2002–2016 bull market, when overnight+open earned +4.58%/yr vs +2.08%/yr daytime), and daily transaction costs (~3%/yr) then pushed net return below zero. The daytime-beats-overnight pattern only appeared after 2020 during the rate-hiking bear market (`+5.57 bps/day`, `t = +2.31`), when inflation surprises and overseas bond selloffs hit `TLT` outside 10:30–16:00.
2. **All daytime return accrued in the closing half-hour.** Breaking raw returns down by hourly bar slot over 2002–2026 shows `10:30–11:30` at +0.19 bps (`t = +0.58`), `11:30–12:30` at −0.12 bps (`t = −0.48`), `12:30–13:30` at −0.16 bps (`t = −0.51`), `13:30–14:30` at +0.32 bps (`t = +1.09`), `14:30–15:30` at −0.17 bps (`t = −0.59`), and **`15:30–16:00` at +0.84 bps (`t = +4.35`, cumulative +65.5%)**. Almost the entire daytime return occurred in the last 30 minutes of the equity session, after CME Treasury futures' 15:00 ET settlement, while midday hours carried near-zero gross drift.

## What it had to do without

- **Official 09:30 opening prices.** Alpha Vantage's first regular-session hourly bar closes at 10:30 ET, so the strategy could not enter at the 09:30 ET open. Any post-open Treasury drift between 09:30 and 10:30 ET (following 08:30 ET US macro releases) fell into the overnight cash window instead of the daytime hold.
- **US Treasury futures.** Hendershott, Livdan and Rösch (2020) tested 5-year, 10-year and 30-year US Treasury futures rather than `TLT`. Futures trade on CME Globex with lower proportional commissions and tighter tick spreads at institutional size, and have no monthly ex-dividend cash-flow step on the opening bar.
- **Early-close handling.** On roughly three early-close sessions a year (ending at 13:00 ET), no 15:30 bar is printed, leaving the strategy invested in `TLT` across those holiday nights.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/tlt-daytime-session.yaml`:

- `polygon-us-etf-intraday` (Polygon.io, paid, high impact): minute and official 09:30 opening-bar prices for `TLT` back to 2002 so the daytime hold starts at the true US open.
- `databento-cme` (Databento, paid, high impact): hourly and minute bars of CME US Treasury futures (`ZF`, `ZN`, `ZB`) back to 2010 to replicate the source's exact instruments and session boundaries.

## Literature issues opened

- `#2186` — Review Hendershott, Livdan & Rösch (2020): *Asset pricing: A tale of night and day* (*Journal of Financial Economics* 138(3), 635–662).
- `#2187` — Review Adrian, Capponi, Fleming, Vogt & Zhang (2020): *Intraday market making with overnight inventory costs* (*Journal of Financial Markets* 50, Article 100564).
- Lou, Polk and Skouras (2019) is already covered in `docs/literature/overnight-intraday-tug-of-war.md`.

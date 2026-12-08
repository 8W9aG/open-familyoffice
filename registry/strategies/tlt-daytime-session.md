# Long-term Treasuries held during US daytime hours only

Draw `draw-1207235628`: an explore draw (`strategies`, `bonds`, `hourly`). This thesis is committed before any test.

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

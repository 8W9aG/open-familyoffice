# Overnight session hold in gold and silver ETFs

Draw `draw-1202020659`: an explore draw for an hourly strategy in the commodities market. This thesis is committed before any test.

## The claim

Hold `GLD` (SPDR Gold Shares) and `SLV` (iShares Silver Trust) in equal shares only across the overnight session — entering at the `15:30 ET` closing bar of the US regular session (`clock("America/New_York") >= 15.5`) and exiting on the `09:30 ET` opening bar the next trading morning — and hold three-month Treasury bills (`DTB3`) during US daytime trading hours (`10:30–16:00 ET`).

This tests the overnight-versus-daytime return split documented in gold and `GLD` by Blose, Gondhalekar and Kort (2018), alongside Lou, Polk and Skouras's (2019) caveat that trading close-to-open every day may cost more in bid-ask spread than the gross overnight edge earns.

## The mechanism

Blose, Gondhalekar and Kort (2018) document across COMEX gold futures, London spot gold, gold miners, and `GLD` that positive returns accrue overwhelmingly overnight (outside US regular trading hours), while US daytime trading hours average zero or negative returns. Two structural channels explain this split:

1. **Global physical demand versus US paper trading.** Major physical bullion demand centers in Asia (Shanghai, Mumbai) and the London Bullion Market morning fix operate while US equity ETF markets are closed, pushing prices upward overnight. During New York regular hours, COMEX hedging flows, US macroeconomic releases (CPI, payrolls, Fed speeches), and institutional rebalancing generate concentrated intraday volatility and downward drift.
2. **Overnight inventory risk premium.** Market makers and leveraged investors dislike warehousing overnight bullion jump risk when US ETFs cannot trade, demanding a discount at the 16:00 ET close that reverses by the next US morning.

However, executing a round trip every single trading day (~252 round trips a year) exposes the strategy to severe bid-ask spread drag — especially under the harness's Abdi–Ranaldo CHL spread estimator — so separating gross overnight vs daytime returns from net trading costs is central to judging the thesis.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. doi:10.1007/s12197-017-9403-0. Only its abstract and summary findings were read here; a literature issue will be opened for a full review.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (reviewed in `docs/literature/overnight-intraday-tug-of-war.md`), which warns that holding only the overnight leg incurs daily turnover that typically exceeds its gross premium after costs.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares) and `SLV` (iShares Silver Trust), from Yahoo Finance.
- Horizon: `hourly`.
- Parameters: `close_hour: 15.5` (the `15:30 ET` final regular-session hourly bar).
- Signal (`score`): `price`.
- Condition (`when`): `ge(clock(zone: "America/New_York"), value(close_hour))`.
  - On NYSE Arca hourly bars (`09:30`–`15:30` ET), `when` is true only on the `15:30 ET` bar, so the strategy buys `GLD` and `SLV` at the `15:30 ET` bar close (16:00 ET), holds through the overnight gap and the `09:30 ET` bar (`09:30–10:30 ET`), and exits at the `09:30 ET` bar close (`10:30 ET`) into three-month Treasury bills for the rest of the US trading day.
- Sizing: `weights: equal`, `side: long` (50% `GLD`, 50% `SLV` overnight; 100% `DTB3` during US daytime hours).
- Benchmark: the default, `1/N` of `GLD` and `SLV` bought and held.

## The result expected, and what refutes it

Expected: before trading costs, the overnight-plus-open bar (`15:30 ET` close to `09:30 ET` close) should earn a materially higher average gross return per bar (and a large share of total bullion gains) than the remaining six US intraday hourly bars, matching Blose, Gondhalekar and Kort (2018). After costs, however, ~252 daily round trips a year are very likely to fail Carver's trading-speed rule (costs exceeding a third of gross Sharpe) and lag `1/N` buy-and-hold, consistent with the warning in `docs/literature/overnight-intraday-tug-of-war.md`.

Refuted (economically) if the gross overnight-plus-open return on `GLD` and `SLV` does not exceed the gross US daytime return per bar, and refuted (as a tradable strategy) if net mean excess return over `1/N` is at or below zero, if trading costs consume more than a third of gross Sharpe, or if the deflated Sharpe ratio fails the harness's 0.95 level.

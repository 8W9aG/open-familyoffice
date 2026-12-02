# Overnight session hold in SPDR Gold Shares (GLD)

Draw `draw-1202110609`: a revise draw for `precious-metals-overnight` (`strategies`, `commodities`, `hourly`), adding trial 2 to `family: precious-metals-overnight`. `precious-metals-overnight` stays published unchanged. This thesis is committed before any test.

## What failed in `precious-metals-overnight`

After the hourly feed and clock fixes (#1229, #1235) and adding quoted spreads to `GLD` (1 bp) and `SLV` (2 bps), `precious-metals-overnight` improved from −19.9% to +31.0% net (+9.7%/yr, Sharpe +0.48, max drawdown −33.9%), but remained **rejected** for three concrete reasons:

1. **Silver (`SLV`) dominated both trading costs and volatility.** Costs totaled 28.6% of starting capital—**43% of gross Sharpe**, failing Carver's one-third trading speed limit. Under IBKR's USD 0.005/share fixed US-stock commission plus quoted spread, `SLV` (~USD 41/share, 2 bps spread) costs roughly **4.8 bps per round trip** (3.4× costlier than `GLD`'s ~1.4 bps per round trip at ~USD 313/share and 1 bp spread). Simultaneously, `SLV` had far higher volatility and a weaker overnight share (+47.5% overnight vs +25.7% US daytime) than `GLD` (+65.3% overnight vs +5.5% US daytime), dragging down portfolio Sharpe and keeping DSR at 0.790 against 0.95.
2. **Scope drift beyond the source paper.** Blose, Gondhalekar and Kort (2018) is specifically a study of *gold and gold-related assets* (`GLD`, COMEX gold futures, London gold, gold miners)—not silver. Adding `SLV` diluted both the economic purity and cost efficiency of the original study.
3. **Full-day 1/N buy-and-hold benchmark conflated 6 daytime hours with a 1-bar overnight rule (#261).** The strategy holds three-month Treasury bills (`DTB3`) for 85.8% of trading hours (6 of 7 bars per day) and realizes UK capital gains tax on every overnight exit, whereas buy-and-hold compounds 100% invested with deferred tax. Evaluating against `cash` (`DTB3`) directly tests whether taking overnight gold risk adds net alpha over T-bills, while the harness's automatic `competitor` check and our results table still compare directly against `GLD` buy-and-hold.

## The claim

Restrict the overnight session hold to `GLD` (SPDR Gold Shares) alone, keeping `precious-metals-overnight`'s exact clock rule unchanged: enter 100% `GLD` on the `15:30 ET` closing bar (`clock(America/New_York) >= 15.5`), fill at the 16:00 ET close, hold across the overnight session and the `09:30 ET` opening bar, and exit at the 10:30 ET close into three-month US Treasury bills (`DTB3`) for US daytime hours (`10:30–16:00 ET`).

The claim is that dropping high-cost, high-volatility `SLV` and focusing exclusively on `GLD` cuts transaction costs below Carver's one-third speed limit, lifts net Sharpe and DSR above 0.95 across the family's 2 trials, and earns positive net excess return over three-month Treasury bills after IBKR costs, 1 bp spread, and UK tax—while cutting volatility and drawdown sharply relative to `GLD` buy-and-hold.

## The mechanism

Blose, Gondhalekar and Kort (2018) document across COMEX gold futures, London spot gold, and `GLD` that gold's positive return accrues overwhelmingly outside US regular trading hours—when Asian physical demand (Shanghai, Mumbai) and the London Bullion Market morning fix operate and overnight inventory risk premia accrue—whereas US regular trading hours average near zero or negative due to COMEX hedging pressure and US macro releases.

Focusing solely on `GLD` removes the two structural frictions that caused trial 1 (`GLD + SLV`) to fail: (1) `GLD`'s ~USD 313 share price and 1 bp quoted spread reduce daily round-trip friction to ~1.4 bps (~3.5%/yr over ~252 trading days), versus ~4.8 bps (~12%/yr) on `SLV`; and (2) `GLD` exhibits lower volatility and a much cleaner overnight-versus-daytime split than `SLV`.

## The sources

- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. <https://doi.org/10.1007/s12197-017-9403-0>. Already queued for full review in literature issue #1165.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213 (`docs/literature/overnight-intraday-tug-of-war.md`, already reviewed), warning that daily close-to-open round trips are sensitive to trading costs.
- `precious-metals-overnight` (this registry): trial 1 of `family: precious-metals-overnight`.
- Structural parameter `close_hour: 15.5` is inherited unchanged from `precious-metals-overnight`.

## The exact rule

- Family: `precious-metals-overnight` (trial 2).
- Ticker: `GLD` (SPDR Gold Shares, NYSE Arca, regulated, quoted spread 1 bp since 2024-01-01).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`); `GLD` buy-and-hold is automatically checked as the market competitor and reported side-by-side.
- Parameters: `close_hour: 15.5`.
- Signal (`score`): `price`.
- Condition (`when`): `clock(America/New_York) >= $close_hour` (fills at 16:00 ET close, holds overnight through the `09:30–10:30 ET` opening bar, exits at 10:30 ET close into `DTB3`).
- Sizing: `weights: equal`, `side: long` (100% `GLD` overnight + opening bar; 100% `DTB3` during US daytime hours).

## The result expected, and what refutes it

Expected: dropping `SLV` should cut cumulative trading costs from 28.6% of capital to roughly 10%–12% over the ~2.9-year Yahoo hourly sample, bringing costs well inside Carver's one-third speed limit, lifting net annualised return cleanly above `DTB3` (+4.4%/yr), cutting volatility from 27.2% to ~15%–17%, and passing `DSR` (≥ 0.95) across the family's 2 trials. Because Yahoo retains only ~2.9 years of hourly bars (721 sessions) inside a gold bull market, StepM statistical power remains limited and long-horizon out-of-sample persistence across gold bear markets cannot be established without multi-year intraday data (`polygon-us-etf-intraday`).

Refuted as a tradable strategy if mean excess return over `cash` (`DTB3`) after costs and UK tax is at or below zero, if `DSR` across the 2 family trials fails 0.95, or if costs still exceed Carver's one-third limit of gross Sharpe. Refuted as an improvement over trial 1 if net Sharpe ratio or trading-cost share fails to beat `precious-metals-overnight` (Sharpe +0.48, costs 43% of gross Sharpe).

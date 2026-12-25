# Overnight session hold in gold and silver ETFs

Draw `draw-1202020659`: an explore draw for an hourly strategy in the commodities market. This thesis is committed before any test.

## In brief

- **Claim:** Gold and silver earn their return overnight, so holding them only overnight beats holding them all day.
- **Rule:** Hold GLD and SLV in equal shares from the 15:30 ET bar to the 09:30 ET bar next morning, else bills.
- **Result:** Sharpe -10.69 against the benchmark's +0.39 from 2004 to 2026, with a drawdown of 100% against 58%; rejected.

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

## The result

The test: `scripts/backtest.py precious-metals-overnight`, on Yahoo Finance hourly `GLD` and `SLV` bars from 2024-01-04 to 2026-12-01 (5,071 periods, 721 overnight sessions). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs (with Abdi–Ranaldo CHL spread estimates). The returns are before UK tax.

**Verdict label: rejected.** Look-ahead oracle, position (mean gross exposure 32.20%), UK tax, and regulated venues passed, but every performance gate failed: **deflated Sharpe ratio** (DSR 0.401 against 0.95, over 1 trial), **StepM** (does not reject zero alpha at a 10% family-wise error rate), and **excess after costs and tax** (−0.000172 a period over `1/N`; −0.000146 over market competitor `GLD`). **Trading speed** also failed decisively: costs totaled **104.8% of capital** over 2.9 years (turnover 22.2% a rebalance), taking **112%** of the Sharpe ratio before costs.

| Metric | Strategy, net | Buy and hold (`1/N` `GLD`/`SLV`) |
| --- | --- | --- |
| Total | −19.9% | +79.8% |
| A year | −7.3% | +22.4% |
| Volatility | 27.0% | 33.7% |
| Sharpe ratio | −0.15 | +0.77 |
| Max drawdown | −55.9% | −56.7% |

**The signal before costs.** Separating the 721 overnight-plus-opening bars (`15:30 ET` close to next-morning `09:30 ET` close) from the 4,350 US daytime hourly bars (`09:30`–`14:30 ET` decision bars) confirms **both** halves of the pre-test thesis simultaneously — Blose, Gondhalekar and Kort's (2018) gross overnight anomaly *and* Lou, Polk and Skouras's (2019) cost warning:

| Ticker & slice | Bars | Mean gross (bps/bar) | t-stat | Hit rate | Compounded price return |
| --- | --- | --- | --- | --- | --- |
| `GLD` overnight + open (`15:30 ET` bar) | 721 | +7.71 | +1.70 | 56.31% | +65.26% |
| `GLD` US daytime (`09:30`–`14:30 ET` bars) | 4,350 | +0.16 | +0.38 | 51.75% | +5.48% |
| `SLV` overnight + open (`15:30 ET` bar) | 721 | +8.32 | +0.93 | 54.09% | +47.48% |
| `SLV` US daytime (`09:30`–`14:30 ET` bars) | 4,350 | +0.72 | +0.78 | 51.10% | +25.72% |

For `GLD`, over 92% of the entire 2024–2026 rally accrued overnight (+65.26% across 721 overnight bars vs +5.48% across 4,350 US daytime bars, with US morning hours `09:30`–`11:30 ET` all negative: −1.09%, −5.26%, and −2.98%). `SLV` showed the same skew (+47.48% overnight vs +25.72% daytime). Yet buying and selling every single trading day (~252 round trips/year) racked up 104.8% of capital in CHL spread and commission costs — 112% of gross Sharpe — turning a strongly positive gross return into −19.9% net.

**Did the thesis hold? Yes on the gross mechanism, refuted as a tradable strategy.** Blose, Gondhalekar and Kort's (2018) overnight-versus-daytime split remained striking out of sample in 2024–2026 (especially in `GLD`), and Lou, Polk and Skouras's (2019) warning proved decisive: standalone daily close-to-open trading destroys the overnight edge in spread costs. Any practical use of this effect would have to be an execution-timing overlay (preferring closing auctions when entering and morning opens when exiting existing low-turnover positions) rather than a daily round-trip strategy.

## What it did without

- **A long sample.** Yahoo Finance retains only ~730 calendar days of hourly bars (721 trading days here), all inside a secular gold and silver bull market.
- **Explicit ETF bid-ask quotes.** Neither `GLD` nor `SLV` has a recorded `spread` override in `registry/tickers/`, so the harness priced fills using Abdi–Ranaldo CHL spreads estimated from high-low ranges (about ~14 bps/round-trip implied by 104.8% cost over 721 round trips). Even at tight real-world 1–3 bp quoted ETF spreads (4–6 bps/round-trip including impact), 252 daily round trips would still consume roughly half to three-quarters of the +8 bps/session gross overnight return and fail Carver's one-third limit.
- **The full paper.** Only the abstract and summary findings of Blose, Gondhalekar and Kort (2018) were read before testing; #1165 asks for a full review.

## Literature issues opened

- #1165: Blose, Gondhalekar and Kort (2018), *Overnight versus day returns in gold and gold related assets* (*Journal of Economics and Finance*). Lou, Polk and Skouras (2019) is already reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

With the gate at 15:30 the rule now fills at the next day's 10:30 close and holds to 11:30. It no longer holds overnight. Before, it filled at 16:00 and held to 10:30. So the old result was close to the overnight claim, and the new one is not a test of it.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio +0.79, net total +67.1%, before costs +93.9% (net total plus costs), DSR 0.91 |
| At the close (now) | `rejected`, net Sharpe ratio -0.34, net total -13.0%, before costs +8.6% (net total plus costs), DSR 0.26 |

Both runs used the same store and the same day's data, 2024-01-04 to 2026-12-01. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate at 15:30 now enters at the 16:00 close, holds over the night and the 09:30 bar, and exits at 10:30, as this write-up says. So it tests the overnight claim again. It is still `rejected`, but its net Sharpe ratio is now positive, and its DSR is 0.79 against the level 0.95.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -0.34, net total -13.0%, before costs +8.6%, DSR 0.26 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio +0.48, net total +31.0%, before costs +59.6%, DSR 0.79 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.

## Rerun over 3 trials (2026-12-03, draw-1203104938)

`precious-metals-overnight-gc` added trial 3 to the family, so this record now counts 3 trials and its DSR is lower. The verdict did not change. See `precious-metals-overnight-gc` for the table of the family.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −10.72 to −10.69, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.

# Crude oil held overnight, through USO

Draw `draw-1209091107`: an explore draw (`strategies`, `commodities`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** Crude oil earns its return outside US trading hours, so USO held from the close to the next open beats bills.
- **Rule:** Hold USO from the 16:00 ET close to the 10:30 ET close of the next day, else bills.
- **Result:** Sharpe -11.46 and -98.7% a year, against bills' +1.7% a year, from 2006 to 2026, with a drawdown of 100%; rejected.

## The claim

Crude oil earns its return outside US trading hours. So a holder of USO from the US close to the next morning beats bills after costs and tax, and USO's US daytime session earns nothing.

## The mechanism

WTI futures trade almost all day on CME Globex, but USO trades only in US hours. So USO's close-to-open return holds the Asian and European sessions of crude: OPEC and Middle East news, and Asian and European demand. Two published results say that returns are not spread evenly over the day:

- Boyarchenko, Larsen and Whelan find that the return of S&P 500 futures accrues in the night, around the European open. They link this to dealers who must hold inventory that customers sold at the US close, and who are paid for that risk overnight.
- Blose, Gondhalekar and Kort find the same split in gold: GLD, COMEX gold and London gold earn their return overnight, and the US day earns about zero.

If crude has the same premium for risk held across the US close, the overnight holder takes it, and the holder in US hours pays for intraday selling by hedgers. The one who loses is the trader who sells at the US close and buys back in the morning.

USO also pays the contango roll of front-month WTI, which was large from 2009 to 2020. That loss falls on the fund's daily NAV, so the overnight holder may pay a part of it that a buy-and-hold holder pays in full.

## The sources

- Boyarchenko, N., Larsen, L. C. and Whelan, P. (2023). The overnight drift. *Review of Financial Studies* 36(9). CEPR discussion paper DP14462. The main source for the mechanism. It studies equity index futures, not crude, so the backtest has no split at its date: this unit sets no `sample_end`.
- Blose, L. E., Gondhalekar, V. and Kort, A. (2018). Overnight versus day returns in gold and gold related assets. *Journal of Economics and Finance* 42(3), 526–549. Literature issue #1165.
- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns (`docs/literature/overnight-intraday-tug-of-war.md`), which warns that a daily close-to-open round trip is sensitive to costs.
- `precious-metals-overnight-gld` in this registry: the same rule on GLD, rejected on a short sample (DSR 0.888).

## The exact rule

- Ticker: `USO`, hourly bars from Alpha Vantage back to 2006 (#1360).
- Each trading day, hold USO from the 15:30 ET bar (`clock(America/New_York) >= 15.5`, so it fills at the 16:00 ET close) through the overnight session and the 09:30 ET opening bar, and exit at the 10:30 ET close.
- Hold bills (`DTB3`) at every other hour.
- Parameter: `close_hour: 15.5`, copied from `precious-metals-overnight-gld`, not fitted.
- Benchmark: cash (`DTB3`). The harness checks USO buy and hold as the competitor.

## The result expected, and what refutes it

Expected: the overnight bar earns more than the US daytime bars, and the rule beats bills after costs and tax, with a drawdown well below USO's (more than 90% since 2008).

Refuted if the return after costs and tax is at or below bills, or if the deflated Sharpe ratio is below 0.95. USO pays a range-estimated spread, as it has no quoted spread, so costs at the open may be large. If the overnight bar's gross mean is not above the daytime bars' mean, the mechanism is refuted too, whatever the costs.

## The result

The test: `scripts/backtest.py crude-overnight-uso`, on Alpha Vantage's hourly USO bars from 2006-04-10 to 2026-12-08 (36,365 bars). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR's US-stock commission and half of USO's range-estimated spread. UK tax applies. The benchmark is cash.

**Verdict label: rejected.** The thesis did not hold, before costs or after them.

| | `crude-overnight-uso` (net) | Bills (`DTB3`) | USO buy and hold |
| --- | --- | --- | --- |
| A year | -98.6% | +1.7% | -6.4% |
| Sharpe ratio | -12.50 | | |
| Max drawdown | -100% | 0% | -98% |

- **Checks failed:** deflated Sharpe ratio (0.000 over 1 trial), StepM, excess after costs and tax (-0.0024 a period), the pool candidate, and the warnings for trading speed, tail exponent, competitor and data quality (25 suspect moves).
- **After the source:** the split is at the source's publication, 2023-12-31. The rule's Sharpe was -12.24 before it and -13.80 after it, so it lost in both spans.
- **Time in market:** 14.3% of the hours, one bar a day.

### The return of each hour, before costs

The mean log return of USO in each New York bar, from the close of the bar before, from 2006 to 2026. The 09:30 bar holds the night: it runs from the 16:00 close to the 10:30 close. The rule holds only that bar.

| Bar start (ET) | Bars | Mean (bps) | `t` | Sum of logs | Mean high-low range (bps) |
| --- | --- | --- | --- | --- | --- |
| 09:30 (held: night and first hour) | 5,198 | -3.64 | -1.46 | -1.894 | 111 |
| 10:30 | 5,199 | -3.79 | -3.31 | -1.968 | 115 |
| 11:30 | 5,199 | +1.68 | +1.83 | +0.872 | 90 |
| 12:30 | 5,199 | +0.52 | +0.62 | +0.273 | 80 |
| 13:30 | 5,192 | +2.38 | +2.27 | +1.237 | 97 |
| 14:30 | 5,189 | -0.04 | -0.06 | -0.021 | 49 |
| 15:30 | 5,190 | +0.24 | +0.70 | +0.124 | 31 |

USO's whole loss over twenty years came in the held bar and the hour after it. The US hours from 11:30 to 16:00 gained. So the mechanism is refuted for USO: crude's night did not earn a premium, as gold's did in `precious-metals-overnight-gld`. The held bar gained in only 9 of the 21 calendar years, and it lost most in 2008 (-0.59 in logs), 2015 (-0.64) and 2020 (-1.01), the years of crude's crashes and of the deepest contango. The night took the news of the supply shocks, and it may take the larger part of USO's roll too.

Costs then took the rest. The range estimate charges half of a spread that scales with the bar's high-low range, which is widest in the open's bars (about 111 bps). So each daily round trip cost about 0.8%, against a gross loss of 0.04% a day.

## What it did without

- **USO's real spread.** USO has no quoted spread here, so it pays the range estimate, which is surely too high for one of the most traded commodity ETFs. A quoted spread would cut the costs a great deal, but not make the gross loss positive. It is recorded under `wanted`.
- **The night apart from the first hour.** Alpha Vantage's grid joins the close-to-open move to the 09:30-10:30 hour, and the 10:30 bar alone lost 3.8 bps a day (`t` -3.31). So the open's first hours may carry the loss, and not the night. CL's hourly Globex bars would split them, and they hold no fund roll. They are recorded under `wanted`.
- **The source's own market.** Boyarchenko, Larsen and Whelan study equity index futures. This unit carries their mechanism to crude, which they may not test.

## Literature issues opened

- Issue #2360: Boyarchenko, Larsen and Whelan (2023), The overnight drift.
- Blose, Gondhalekar and Kort (2018) is already open as #1165, and Lou, Polk and Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -98.76% | -98.67% |
| Sharpe ratio, net | -11.557 | -11.464 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 81.3% | 81.3% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.

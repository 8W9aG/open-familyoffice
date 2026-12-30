# Overnight session hold in SPDR Gold Shares (GLD)

Draw `draw-1202110609`: a revise draw for `precious-metals-overnight` (`strategies`, `commodities`, `hourly`), adding trial 2 to `family: precious-metals-overnight`. `precious-metals-overnight` stays published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Gold earns its return overnight, so holding GLD overnight beats bills.
- **Rule:** Hold GLD overnight, from the close to the next open, else bills.
- **Result:** Sharpe -7.95 and -82.8% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 100%; rejected.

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

## The result

The test: `scripts/backtest.py precious-metals-overnight-gld`, on Yahoo Finance hourly `GLD` bars from 2024-01-04 to 2026-12-01 (5,071 hourly bars, 2.91 years). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), fills pay IBKR US-stock commissions plus half the 1 bp quoted `GLD` spread, and the benchmark is `cash` (`DTB3`). The returns are before UK tax. Sibling trial `precious-metals-overnight` was also refreshed so both members of `family: precious-metals-overnight` count 2 trials.

**Verdict label: rejected.** Dropping `SLV` delivered every operational improvement predicted in the thesis—cutting trading costs from 43% to **22% of gross Sharpe** (`trading speed` pass), lifting net Sharpe by 80% (+0.48 to **+0.87**), passing **excess after costs and tax** (**+0.000056 a period** over `DTB3`), and cutting max drawdown from −33.9% to **−21.0%**—yet the short 2.91-year Yahoo hourly sample left **deflated Sharpe ratio** at **0.888** against the 0.95 threshold over 2 family trials (and StepM did not reject zero alpha at 10% FWER).

| Metric | `precious-metals-overnight-gld` (trial 2, net) | `precious-metals-overnight` (trial 1, net) | Cash benchmark (`DTB3`) | `GLD` buy and hold (gross) |
| --- | --- | --- | --- | --- |
| Total | +53.6% | +31.0% | +13.4% | +74.3% |
| A year | +15.9% | +9.7% | +4.4% | +21.1% |
| Volatility | 19.2% | 27.2% | 0.3% | 22.0% |
| Sharpe ratio | +0.87 | +0.48 | +16.41 | +0.98 |
| Max drawdown | −21.0% | −33.9% | 0.0% | −36.5% |
| Costs (% of capital / % of gross Sharpe) | 13.5% / 22% (pass) | 28.6% / 43% (fail) | — | — |
| DSR (2 family trials) | 0.888 (fail) | 0.710 (fail) | — | — |

- **Checks passed:** look-ahead oracle, **excess after costs and tax** (+0.000056/period vs `DTB3`), position (14.22% mean gross exposure / time in market), risk-free rate (`DTB3`), **UK tax**, regulated venues (`NYSE Arca`), and **trading speed** (costs 22% of gross Sharpe, inside Carver's one-third limit).
- **Checks failed:** deflated Sharpe ratio (0.888 vs 0.95 over 2 family trials), StepM, competitor (`GLD`, −0.000043/period), tail exponent (0.66 ± 0.04), survivorship (#231), data quality (92 bad ticks >4σ). Capital efficiency jumped from +61.0%/yr to **+86.4%/yr**.

### Yearly regime consistency and hourly return profile

The overnight-versus-daytime split persisted in all three calendar years—including the 2026 gold pullback, where avoiding US daytime sessions saved 12.2 percentage points relative to `GLD` buy-and-hold:

| Year | Strategy net | Cash (`DTB3`) | `GLD` buy and hold | Gross overnight+open (`n`, bps/bar) | Gross US daytime (`n`) |
| --- | --- | --- | --- | --- | --- |
| 2024 | +18.16% | +5.13% | +27.64% | +21.32% (246, +8.16) | +5.21% (1,491) |
| 2025 | +35.97% | +4.22% | +63.69% | +39.36% (247, +14.06) | +17.45% (1,491) |
| 2026 | −4.37% | +3.54% | −16.57% | −2.26% (228, +0.36) | −14.64% (1,368) |

Across all 5,071 hourly bars by New York bar-start hour, the single held overnight-plus-open bar (`09:30 ET` bar, reflecting 16:00 ET close to 10:30 ET close) accounted for virtually the entire 2024–2026 gold return:

| New York bar start | Role | Bars | Mean gross (bps/bar) | `t`-stat | Hit rate | Compounded |
| --- | --- | --- | --- | --- | --- | --- |
| `09:30 ET` | Held (overnight + open) | 728 | +7.96 | +1.77 | 56.5% | +69.16% |
| `10:30 ET` | US daytime (bills) | 728 | +1.07 | +0.82 | 54.8% | +7.58% |
| `11:30 ET` | US daytime (bills) | 728 | −0.71 | −0.70 | 51.5% | −5.26% |
| `12:30 ET` | US daytime (bills) | 721 | −0.72 | −0.92 | 50.6% | −5.22% |
| `13:30 ET` | US daytime (bills) | 722 | +0.42 | +0.31 | 53.2% | +2.57% |
| `14:30 ET` | US daytime (bills) | 722 | −0.03 | −0.03 | 50.8% | −0.46% |
| `15:30 ET` | US daytime (bills) | 722 | +0.62 | +1.08 | 49.3% | +4.47% |

### What it did without, and what follows

- **Multi-year hourly `GLD` history (`wanted: polygon-us-etf-intraday`):** This revision is purely power-constrained: net Sharpe +0.87 over 2.91 years yields DSR 0.888 over 2 trials, whereas the same Sharpe over a 6+ year sample would clear DSR 0.95 and test gold bear regimes (2011–2015, 2021–2022). Recorded `polygon-us-etf-intraday` under `wanted` in `registry/strategies/precious-metals-overnight-gld.yaml` (#1039), joining `commodity-etf-intraday-momentum-rod`.
- **Execution caveat:** The strategy still executes ~252 daily round trips/year (13.5% of capital over 2.91 years) and realizes UK CGT daily; as noted in trial 1, if a multi-year intraday dataset confirms the edge across bear markets, using the overnight bias as a trade-timing filter on lower-turnover gold allocations (or executing via market-on-close auctions with zero exit spread) would further cut friction.
- **Literature issues opened:** None needed; Blose, Gondhalekar & Kort (2018) is already queued in #1165, and Lou, Polk & Skouras (2019) is reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.

## Rerun over 3 trials (2026-12-03, draw-1203104938)

`precious-metals-overnight-gc` added trial 3 to the family, so this record now counts 3 trials and its DSR is lower. The verdict did not change. See `precious-metals-overnight-gc` for the table of the family.

## Note, 2026-12-30: an exit sells only the units that the costs left

After each cost, a position stands for fewer units. An exit in this record still paid its fee on the units from before the costs (#4000). The rerun at the record's time corrects that (#4883). By mid-2020 the run has only about 260 US dollars left. So the smallest fee, 1 US dollar, makes the change visible in those months. The Sharpe ratio goes from −7.968 to −7.951, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.

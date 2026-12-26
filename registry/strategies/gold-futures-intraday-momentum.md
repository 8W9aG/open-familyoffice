# Intraday momentum in COMEX micro gold futures into the settlement

Draw `draw-1215085723`: an explore draw for an hourly strategy in the futures market. Its suggestions put `MGC` first, and `MGC` is the only future in the registry with a quoted spread (`1 bp`). This thesis was written before any test.

## In brief

- **Claim:** Micro gold futures' return from the prior settlement to 12:00 ET continues through the 13:30 ET COMEX settlement.
- **Rule:** Hold MGC long or short by that 21-bar return from 13:00 to 14:00 ET each day, else three-month bills.
- **Result:** Return -0.3% a year against bills' +4.2% from 2024 to 2026, Sharpe -1.15, with a drawdown of 6.7%; rejected.

## The claim

The return of COMEX micro gold futures (`MGC`) from just after the previous day's 13:30 New York settlement (14:00 ET close) to 12:00 ET predicts the sign of `MGC`'s return in the hour from 13:00 to 14:00 ET, which holds the 13:30 ET COMEX settlement. Holding `MGC` long after a rise and short after a fall in that settlement hour only, and three-month Treasury bills (`DTB3`) otherwise, earns more than bills after realistic spread and futures commission costs.

## The mechanism

Intraday momentum into the daily settlement comes from predictable late-session order flow in the direction of the day's move (Gao, Han, Li and Zhou, 2018; Baltussen, Da, Lammers and Martens, 2021). Option dealers who are short gamma on COMEX gold options, volatility-targeting funds, leveraged gold products, and trend-following accounts rebalance in the direction of the session's cumulative return as the daily settlement nears, when marks and variation margin are fixed. On COMEX, gold futures settle at 13:30 New York time, so settlement-driven flow concentrates in the 13:00 to 14:00 ET hourly bar. The losers are traders who must transact at the settlement price regardless of recent direction, and liquidity providers who absorb the late-session imbalance.

Every earlier hourly futures intraday momentum test in the registry (`treasury-futures-intraday-momentum`, `energy-futures-intraday-momentum`, `softs-hogs-intraday-momentum`) traded futures without a quoted spread, so the harness charged range-estimated spreads of roughly 4 to 13 bp per round trip (#1175). `MGC` is registered with a quoted spread of 1 bp from 2024-01-01 (`registry/tickers/MGC.yaml`) and pays IBKR's USD 0.85 per contract commission, allowing a clean net-of-cost test of the mechanism on a futures contract.

## The sources

- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Reviewed in `docs/literature/market-intraday-momentum.md`. Sample end: `2013-12-31`; published: `2018`. Finds that an asset's earlier return from the previous close predicts its return in the final interval before the close across SPY and ten liquid ETFs.
- Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. Extends rest-of-day intraday momentum into the settlement hour across more than 60 global futures markets. Published in `2021`; its full text has not been reviewed here yet (open literature issue #1070), so the spec sets `source` to Gao, Han, Li and Zhou (2018), whose dates are verified in `docs/literature/market-intraday-momentum.md`.

## What the dependency graph says

`MGC` does not yet have a ticker research report in `docs/tickers/`. In the pre-2020 dependency graph (`all-2020-01-01`, `registry/graphs/suggested-edges.json`), `MGC=F` has two incoming daily Granger edges: `fred/DGS5 -> yahoo-finance/MGC=F` (lag 3, sign −1, q = 5.0e-04) and `fred/DGS3 -> yahoo-finance/MGC=F` (lag 3, sign −1, q = 5.4e-04). Those are multi-day daily-frequency Treasury yield lags (`gold-after-five-year-yield-falls` already tests `DGS5` at daily horizon). This hourly strategy uses none of the dependency-graph edges: its signal is `MGC`'s own intraday return across the preceding 21 hourly bars.

## Related units

- `treasury-futures-intraday-momentum` (`ZN`, `ZB`) and `energy-futures-intraday-momentum` (`CL`, `HO`, `NG`) tested the same 21-bar rest-of-day rule into each market's settlement hour and were rejected, with range-estimated spreads dominating net returns.
- `softs-hogs-intraday-momentum` (`CT`, `CC`, `HE`) tested intraday momentum into the close on softs and hogs and was rejected, hampered by range-estimated spreads and contract mixing near rolls.
- `commodity-etf-intraday-momentum`, `commodity-etf-intraday-momentum-rod`, and `gold-etf-intraday-momentum-large-move` tested intraday momentum on `GLD` (and `SLV`, `USO`) into the 15:30–16:00 ET equity close on US ETF hours.
- `precious-metals-overnight-mgc` and `precious-metals-overnight-mgc-day-short` hold `MGC` based on the overnight vs US-day session split rather than intraday return continuation.

This unit is an explore experiment on a new instrument and settlement window (`MGC` into the 13:30 ET COMEX settlement), starting its own family.

## The exact rule

- Ticker: `MGC` (COMEX micro gold futures, Yahoo Finance continuous front-month `MGC=F`), hourly bars. Yahoo stamps 23 bars per session day in `America/New_York`: 00:00 to 16:00 and 18:00 to 23:00 (with the 17:00–18:00 ET daily break).
- Horizon: `hourly`.
- Signal: `return(price, rest_of_day)` with `rest_of_day: 21`. When the rule acts at the start of the 12:00 ET bar, the newest closed bar is the 11:00–12:00 ET bar (closing at 12:00 ET). Twenty-one hourly bars earlier is the 13:00–14:00 ET bar of the prior trading day (closing at 14:00 ET, the first hourly close after the 13:30 ET COMEX settlement). On Mondays, 21 bars back reaches Friday's 14:00 ET close. Thus the score is `MGC`'s cumulative return from the prior post-settlement close (14:00 ET) to 12:00 ET.
- Gate (`when`): `clock(America/New_York) >= $entry_start and clock(America/New_York) < $entry_end`, with `entry_start: 12` and `entry_end: 13`. Because the harness acts at the start of the bar (12:00 ET), fills at the close of that bar (13:00 ET), and holds through the next bar (13:00–14:00 ET, closing at 14:00 ET), this gate holds `MGC` strictly during the 13:00–14:00 ET hour containing the 13:30 ET COMEX settlement.
- Sizing: `weights: equal`, `side: sign`. Holds `MGC` long at full weight when the 21-bar return is positive, short at full weight when negative, and idle cash in three-month Treasury bills (`DTB3`) at all other 22 hours of the day.
- Benchmark: `cash` (`DTB3`), because the strategy is long or short for only one hour a day (~4.3% of bars) and holds bills otherwise.
- Parameters: `rest_of_day: 21`, `entry_start: 12`, `entry_end: 13`. Fixed from the COMEX settlement schedule and prior rest-of-day convention; none are tuned.
- Source: `Gao, Han, Li and Zhou (2018)`, `sample_end: 2013-12-31`, `published: 2018`. All Yahoo hourly bars (about 730 days from mid-2024 to late 2026) fall out of sample after the source.

## The result expected, and what refutes it

Expected: a positive mean signed return in the 13:00–14:00 ET settlement hour before costs, with the settlement hour moving in the same direction as the preceding 21-bar return more often than not; trading costs staying modest thanks to `MGC`'s 1 bp quoted spread (~1 bp round trip plus USD 0.85/contract commission); and a positive net excess return over three-month bills (`cash`).

Refuted if the mean excess return over `cash` after costs is at or below zero, if the deflated Sharpe ratio is below the harness's 0.95 threshold, or if StepM fails to reject zero alpha. Even if costs are realistic, Yahoo Finance provides only about 730 days of hourly bars (~600 settlement hours), so statistical power to detect a small intraday edge is low (#1360). If the gross signed settlement-hour return is at or below zero, that refutes the underlying intraday momentum mechanism on gold futures during 2024–2026; if gross return is positive but net return fails or DSR fails from low sample power, the write-up will separate those effects.

## The result

The test: `scripts/backtest.py gold-futures-intraday-momentum`, on Yahoo Finance's hourly `MGC=F` bars from 2024-07-16 to 2026-12-11 (13,853 periods), with idle cash earning FRED's three-month Treasury bill rate (`DTB3`, which is also the `cash` benchmark). Fills pay IBKR's USD 0.85 a contract commission and half of `MGC`'s 1 bp quoted spread. Because the strategy holds short positions, which the harness's tax rules do not cover, the result is before tax.

**Verdict label: rejected.** Look-ahead oracle, position (4.41% mean gross exposure), risk-free rate, survivorship (not applicable for a fixed ticker), and regulated venues passed. These failed: **deflated Sharpe ratio** (DSR 0.037 against 0.95, over 1 trial), **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (mean excess −0.000008 a period; Sharpe ratio over bills −0.014720 a period below the benchmark), and **pool candidate** (616 in-market periods, null p = 0.965 vs 0.05, in-market return −0.011%, in-market PSR 0.099 vs 0.95).

| Metric | Strategy, net | Bills (`DTB3`) |
| --- | ---: | ---: |
| Total | −0.7% | +10.4% |
| A year | −0.3% | +4.2% |
| Volatility | 3.9% | 0.2% |
| Sharpe ratio | −1.15 | — |
| Sortino ratio | −1.49 | — |
| Max drawdown | −6.7% | 0.0% |

The book held a position in 616 of 13,853 hours (4.45% time in market, 606 trades; 599 of the 616 held bars started at 13:00 ET, with a small number of holiday/irregular-session bars). Total costs came to **7.26% of capital** across 606 round trips—about 1.2 bp a round trip, confirming that `MGC`'s 1 bp quoted spread kept costs realistic compared with the 4 to 13 bp range estimates charged to earlier hourly futures units. The trading-speed check still warned because costs took 108% of the strategy's small pre-cost Sharpe ratio (which came mainly from bills earned during the 22 idle hours). Additional non-gating warnings: default 0.20%/yr borrow fee on shorts, no crisis window in 2024–2026, heavy lower tail (exponent 0.77 ± 0.03), and data-quality flags (9 suspect moves, 125 bad-tick warnings across 13,876 bars).

**The thesis did not hold, including before costs.** An independent check on the same stored Yahoo `MGC=F` hourly bars (608 settlement hours from 2024-07-16 to 2026-12-11, signing the 13:00–14:00 ET return by the prior 21-bar return to 12:00 ET) shows that the intraday momentum signal failed before costs as well as after them:

| Slice (13:00–14:00 ET bar, gross) | n | Mean (bp) | SD (bp) | t | Sum | Hit rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All signed settlement hours | 608 | −0.62 | 24.21 | −0.63 | −3.75% | 49.8% |
| Long (after positive 21-bar move) | 342 | +0.15 | 21.87 | +0.13 | +0.52% | 49.4% |
| Short (after negative 21-bar move) | 266 | −1.61 | 26.92 | −0.97 | −4.27% | 50.4% |
| Unconditional long (`MGC` always long) | 608 | +0.79 | 24.20 | +0.80 | +4.80% | 49.0% |

Both the net held-bar mean (−1.04 bp, t = −1.06, hit rate 48.5%) and the gross signed settlement-hour mean (−0.62 bp, t = −0.63, hit rate 49.8%) were negative. In particular, shorting `MGC` after negative 21-bar moves lost −1.61 bp per hour on average during gold's 2024–2026 bull run, while holding long after positive moves earned +0.15 bp—less than the unconditional +0.79 bp return of simply holding `MGC` long during the 13:00–14:00 ET bar. Unlike `energy-futures-intraday-momentum` and `treasury-futures-intraday-momentum`, range-estimated spread distortion cannot explain this failure: `MGC` paid a realistic ~1.2 bp round trip, yet the pre-cost continuation signal itself was negative.

**After the source.** The `after the source` check splits at Gao, Han, Li and Zhou (2018)'s sample end (`2013-12-31`). All 13,853 hourly periods fall after that date, so the entire test is out of sample, and the edge did not hold (mean excess −0.001% a period against bills, Sharpe −0.06 vs benchmark +23.69 in the check's un-excessed reporting).

## What it had to do without

- **Long hourly history.** Yahoo Finance keeps only about 730 days of hourly futures bars (~608 settlement hours, all in a single 2024–2026 gold bull market with no crisis window), so statistical power to distinguish a small intraday effect from zero is low (#1360).
- **Single-contract rolls and top-of-book quotes.** Yahoo's continuous front-month `MGC=F` series back-adjusts at an inferred month-end roll day (#2836) and `MGC`'s 1 bp spread is a tick-based bound rather than measured top-of-book quotes. Multi-year individual-contract hourly bars and quotes from Databento (`databento-cme`, paid, high impact) are recorded under `wanted` in `registry/strategies/gold-futures-intraday-momentum.yaml`.

## Literature issues

None opened. Gao, Han, Li and Zhou (2018) is already reviewed in `docs/literature/market-intraday-momentum.md`, and Baltussen, Da, Lammers and Martens (2021) is already tracked in open literature issue #1070.


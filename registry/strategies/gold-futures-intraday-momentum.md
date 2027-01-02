# Intraday momentum in COMEX micro gold futures into the settlement

Draw `draw-1215085723`: an explore draw for an hourly strategy in the futures market. Its suggestions put `MGC` first, and `MGC` is the only future in the registry with a quoted spread (`1 bp`). This thesis was written before any test.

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

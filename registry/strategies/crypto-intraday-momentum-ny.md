# Intraday momentum in bitcoin and ether on the New York session

Draw `draw-1202061943`: a revise draw for `crypto-intraday-momentum` (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## The claim

For each of `BTC-USD` and `ETH-USD`, trade the final hour of the New York institutional trading session (`15:00` to `16:00` America/New_York) in the direction of that coin's opening New York hour return (`09:00` to `10:00` America/New_York) — long if positive, short if negative — and hold three-month Treasury bills during all other hours.

This revision directly addresses the first limitation diagnosed in `crypto-intraday-momentum` (`rejected`, −70.6% net, −45.9%/yr, negative gross return before costs): `crypto-intraday-momentum` arbitrarily aligned the trading day to the midnight UTC calendar day (`00:00–01:00` predicting `23:00–24:00` UTC), whereas Shen, Urquhart and Wang (2022) define Bitcoin's trading day by peak volume and find intraday momentum is strongest during high-volume, high-volatility sessions. Following the 2024 launch of US spot Bitcoin and Ether ETFs alongside CME crypto futures, peak institutional crypto volume concentrates in the New York equity session (`09:00` to `16:00` ET). Switching the clock from midnight UTC to the New York session — and evaluating the 4%-exposure long/short timing rule against `benchmark: cash` — tests whether intraday crypto momentum emerges when aligned to real institutional trading hours.

## The mechanism

Shen, Urquhart and Wang (2022) document that Bitcoin's first active session return predicts its closing session return, attributing the effect to intraday liquidity provision and end-of-day inventory/hedging unwinds during active trading hours. Gao, Han, Li and Zhou (2018) document the analogous effect in US equities (`09:30–10:00` predicting `15:30–16:00` New York time).

In `2024–2026`, institutional crypto flows (US spot ETF creations/redemptions, authorised-participant hedging, and CME futures settlement) anchor around the New York open (`09:00–10:00` ET) and New York close (`15:00–16:00` ET), whereas `00:00` UTC falls in the quiet evening gap between New York close and Tokyo open. Aligning the first-hour signal and last-hour holding window to the New York session tests the volume-based session hypothesis directly on the same two coins (`BTC-USD` and `ETH-USD`).

Two caveats are noted up front: (1) hourly Yahoo Finance crypto bars still carry the range-estimated spread and stock-venue fee model noted in #1175 and #1189 (which charged 77.2% costs in `crypto-intraday-momentum`), and (2) `fetchers.BACKFILL["yahoo-finance"]` applies a 1-day backfill delay to hourly Yahoo bars, so the write-up will report both the harness backtest and the true same-day (`t`, zero backfill lag) gross New York session signal directly from the stored hourly bars.

## The sources

- Shen, D., Urquhart, A., & Wang, P. (2022). Bitcoin intraday time series momentum. *The Financial Review*, 57(2), 319–344 (<https://centaur.reading.ac.uk/100181>). Tracked for full review in #1210.
- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics*, 129(2), 394–414. Reviewed in full in `docs/literature/market-intraday-momentum.md`.
- `crypto-intraday-momentum` (this registry, draw `draw-1202043408`): the prior UTC-day trial whose `What it did without` section identified aligning to the active volume trading day as the primary unaddressed gap.
- Parameters (`first: 5`, `one: 1`, `entry_start: 14`, `entry_end: 15`) are fixed structurally from the New York trading session (`09:00–10:00` ET to `15:00–16:00` ET), with no tuning.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, Yahoo Finance hourly bars (unchanged from `crypto-intraday-momentum`).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `first: 5`, `one: 1`, `entry_start: 14`, `entry_end: 15`.
- Signal (`score`): `return(lag(price, first), one)` (each coin's return over the `09:00–10:00` New York hour, read 5 hourly bars back from the `14:00` New York bar).
- Condition (`when`): `clock(America/New_York) >= $entry_start and clock(America/New_York) < $entry_end` (acts on the `14:00` New York bar so the position is held over `15:00–16:00` New York time).
- Sizing: `weights: equal`, `side: sign` (equal-weight long/short across `BTC-USD` and `ETH-USD` during `15:00–16:00` New York time; 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: a positive mean gross directional return during the `15:00–16:00` New York hour (beating the negative gross return of the UTC-day original `crypto-intraday-momentum`), and — if the edge clears hourly execution costs — positive mean excess return over `cash` and a passing `DSR` (0.95).

Refuted if the gross directional return in `15:00–16:00` New York time (both under the harness feed and on true same-day bars) is zero or negative, or if mean excess return over `cash` after costs is at or below zero and `DSR` fails 0.95 (showing that hourly crypto intraday momentum does not survive in `2024–2026` even when aligned to New York institutional hours).

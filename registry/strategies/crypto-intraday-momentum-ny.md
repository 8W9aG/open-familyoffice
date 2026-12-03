# Intraday momentum in bitcoin and ether on the New York session

Draw `draw-1202061943`: a revise draw for `crypto-intraday-momentum` (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** Bitcoin's and ether's intraday momentum shows when the day is aligned to the New York session.
- **Rule:** In the New York hour from 15:00 to 16:00, hold BTC-USD and ETH-USD long or short in the direction of the 09:00 to 10:00 hour's return, else bills.
- **Result:** Sharpe -26.67 and -99.9% a year, against bills' +4.1% a year, from 2024 to 2026, with a drawdown of 100%; rejected.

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

## The result

The test: `scripts/backtest.py crypto-intraday-momentum-ny`, on Yahoo Finance hourly bars for `BTC-USD` and `ETH-USD` from 2024-12-03 to 2026-12-02 (17,469 hourly periods, 729 days). Idle cash earns FRED's three-month bill rate (`DTB3`), short positions pay a 0.20%/yr default borrow fee (and are reported before UK tax), fills pay the harness's range-estimated spreads (#1175) and stock-venue costs (#1189), and the benchmark is `cash` (`DTB3`).

**Verdict label: rejected.** Look-ahead oracle and position (4.17% mean gross exposure / time in market) passed. **Deflated Sharpe ratio** (**DSR 0.000** against 0.95, over 1 trial), **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (−0.000066 a period vs `cash`), **competitor** (`BTC-USD`, −0.000045 a period), **tax** (short positions), and **trading speed** (the harness reported return before costs was not positive, so costs took all of its Sharpe ratio) all failed.

| Metric | Strategy, net (before tax) | Cash benchmark (`DTB3`) | `crypto-intraday-momentum` (UTC) |
| --- | --- | --- | --- |
| Total | −65.9% | +8.3% | −70.6% |
| A year | −41.7% | +4.1% | −45.9% |
| Volatility | 10.0% | 0.0% | 8.5% |
| Sharpe ratio | −5.33 | +526.17 | −7.17 |
| Max drawdown | −67.5% | 0.0% | −71.5% |

Mean gross exposure was 4.2% (one hour a day), turnover was 8.3% a rebalance, capital efficiency was −1,377.6%, and costs summed to **79.6%** of capital (nearly identical to `crypto-intraday-momentum`'s 77.2%).

**The signal before costs (true same-day New York session vs. UTC session, 729 days).** Measuring the true same-day (`t`, zero 24-hour `BACKFILL` lag) directional return from each coin's `09:00–10:00` New York hour to its `15:00–16:00` New York hour directly on the stored hourly bars confirms that aligning to New York institutional hours did not rescue crypto intraday momentum:

| True same-day session (before costs, 2024–2026) | Days | Mean (bps/day) | Cumulative sum | Win rate | `t`-stat |
| --- | --- | --- | --- | --- | --- |
| 50/50 `BTC+ETH` NY (`09–10` → `15–16` ET), all days | 729 | −1.15 | −8.40% | 51.0% | −0.61 |
| 50/50 `BTC+ETH` NY (`09–10` → `15–16` ET), US weekdays | 521 | −1.75 | −9.12% | 51.4% | −0.72 |
| `BTC-USD` NY (`09–10` → `15–16` ET), all days | 729 | −0.38 | −2.75% | 52.1% | −0.23 |
| `ETH-USD` NY (`09–10` → `15–16` ET), all days | 729 | −1.93 | −14.05% | 49.8% | −0.76 |
| `BTC-USD` UTC (`00–01` → `23–24` UTC), all days | 728 | +0.46 | +3.36% | 49.7% | +0.32 |
| `ETH-USD` UTC (`00–01` → `23–24` UTC), all days | 728 | +0.48 | +3.52% | 50.7% | +0.23 |

- Both coins were negative before costs on the true same-day New York session, on both the long and short legs (`BTC-USD`: long −0.48 bps, short −0.28 bps; `ETH-USD`: long −3.00 bps, short −1.01 bps) and worse on US equity weekdays (−1.75 bps/day) than across all calendar days (−1.15 bps/day).
- As in `crypto-intraday-momentum`, range-estimated hourly spreads (#1175) and stock-venue fees (#1189) overstated execution costs (79.6% of capital), and `BACKFILL["yahoo-finance"] = 1 day` shifted the harness's hourly signal back by 24 hours; however, the negative true same-day gross signal (−1.15 bps/day, `t = −0.61`) and the harness's own before-costs check independently refute the thesis.

**The thesis did not hold.** Every refutation condition triggered: the true same-day New York session gross return was negative for both `BTC-USD` and `ETH-USD` (and worse on US weekdays), the harness backtest lost −65.9% (−41.7%/yr, DSR 0.000), and combined with `crypto-intraday-momentum` (UTC), two trials across both UTC and New York session clocks show no usable hourly intraday momentum edge in `BTC-USD` or `ETH-USD` over `2024–2026`.

## What it did without

- **Volume-defined half-hour bars and a crypto venue cost model.** Shen, Urquhart and Wang (2022) use half-hour bars anchored to empirical volume peaks on pre-2022 Bitcoin data; Yahoo supplies whole-hour bars for only two years, with range-estimated spreads (#1175), stock-venue fees (#1189), and a 1-day backfill delay applied to hourly bars.
- **High-volatility / extreme-move conditioning.** Shen, Urquhart and Wang (2022) report stronger effects on high-volatility sessions, though given the negative unconditional same-day signal (−1.75 bps/day on weekdays) and severe hourly trading costs, further intraday slicing on two years of Yahoo hourly bars has little power.
- **Full review of Shen, Urquhart and Wang (2022).** Already tracked in #1210.

## Literature issues opened

- None: Shen, Urquhart & Wang (2022) is already tracked in #1210, and Gao, Han, Li & Zhou (2018) is already reviewed in full in `docs/literature/market-intraday-momentum.md`.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The signal is now the same day's. With the gate at 14:00 New York time the rule fills at 16:00 and holds 16:00 to 17:00, not 15:00 to 16:00. The "before" row is the record committed with this strategy, run on the old feed a little earlier.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio -5.33, net total -65.9%, before costs +13.6% (net total plus costs), DSR 0.00 |
| At the close (now) | `rejected`, net Sharpe ratio -6.90, net total -76.6%, before costs -5.8% (net total plus costs), DSR 0.00 |

Both runs cover 2024-12-03 to 2026-12-02. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate at 14:00 New York time now enters at 15:00 and holds to 16:00, as this write-up says. But the rule reads the bars closed by 14:00, so `lag(price, 5)` reads 08:00 to 09:00, not 09:00 to 10:00. #1260 revises the lag as a new trial.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -6.90, net total -76.6%, before costs -5.8%, DSR 0.00 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio -7.85, net total -77.9%, before costs -10.0%, DSR 0.00 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.

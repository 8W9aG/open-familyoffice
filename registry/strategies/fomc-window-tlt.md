# FOMC three-day window on long-term Treasuries

Draw `draw-1201224431`: an explore draw for an hourly strategy in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** The 48 hours around each FOMC statement carry the gain in long-term Treasuries, so holding `TLT` only then beats holding it all year.
- **Rule:** Hold `TLT` from 24 hours before each FOMC statement to 24 hours after it, else three-month Treasury bills.
- **Result:** Sharpe +0.31 against `TLT`'s +0.15 from 2002 to 2026, with a drawdown of 16% against 50%; rejected.

## The claim

Hold `TLT` (iShares 20+ Year Treasury Bond ETF) during the 48-hour window centered on each scheduled FOMC statement: from 24 hours before the 14:00 ET release to 24 hours after it. Hold three-month Treasury bills on all other hours. This captures Hillenbrand's (2025) three-day FOMC window around long-term Treasury yield declines, earning a higher net Sharpe ratio and a smaller drawdown than buying and holding `TLT`.

## The mechanism

Hillenbrand (2025) shows that a narrow three-day window around FOMC meetings (the day before, the day of, and the day after) accounts for nearly the entire secular decline in long-term US Treasury yields from 1980 to 2021. Yield movements outside those windows are largely transitory and wash out over time.

In Hillenbrand's model, bond markets learn about long-run interest-rate trends through Federal Reserve communications, policy rate paths and Summary of Economic Projections rather than repricing those trends continuously. Investors who hold long-duration Treasuries all year bear full interest-rate and inflation volatility outside meetings without earning the secular drift. Concentrating duration inside the scheduled FOMC window captures the announcement-window repricing and pre-announcement risk premium while earning Treasury bills for roughly 90% of the year and trading only about eight times a year.

## The sources

- Hillenbrand, S. (2025). The Fed and the secular decline in interest rates. *The Review of Financial Studies* 38(4), 981–1013. Only its citation and published summary findings were read here, not the full paper's tables or post-2021 robustness checks. A literature issue will be opened for a full review.
- Lucca, D. O. and Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371 (`docs/literature/pre-fomc-drift.md`, already reviewed in this repo), which documents pre-announcement returns in equities (`pre-fomc-drift` trades `SPY` daily).
- The 24-hour pre-statement and 24-hour post-statement bounds map Hillenbrand's three-day window (day −1 through day +1 around the 14:00 ET statement) onto hourly bars using the interpreter's `before` and `after` operators on `macro-calendar` `fomc.statement` (`scheduled` field, known from 1 January of each year with no look-ahead).

## The exact rule

- Tickers: `TLT` (iShares 20+ Year Treasury Bond ETF, 1 bp quoted spread), from Yahoo Finance.
- Datasets: `macro-calendar` / `fomc.statement` (registered as untradable ticker `FOMC-STATEMENT` in this PR).
- Horizon: `hourly`.
- Parameters: `lead_hours: 24`, `trail_hours: 24`.
- Signal (`score`): `price` (positive constant selection whenever `when` holds).
- Condition (`when`): `before(macro-calendar, fomc.statement, lead_hours, scheduled) or after(macro-calendar, fomc.statement, trail_hours, scheduled)`.
- Sizing: `weights: equal`, `side: long` (100% `TLT` inside the 48-hour scheduled FOMC window, 100% three-month Treasury bills otherwise).
- Benchmark: the default, `TLT` bought and held.

## The result expected, and what refutes it

Expected: positive average gross return across scheduled FOMC windows, minimal transaction costs (about eight round trips a year at TLT's 1 bp spread), a smaller maximum drawdown than `TLT` buy-and-hold, and a higher net Sharpe ratio than `TLT`. Because Yahoo Finance keeps about 730 calendar days of hourly bars (roughly 23 scheduled meetings in 2024–2026), statistical power is low.

Refuted if the average gross return across the 2024–2026 FOMC windows is at or below zero, if the net Sharpe ratio is below `TLT` buy-and-hold, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py fomc-window-tlt`, on Yahoo Finance hourly `TLT` bars and `macro-calendar` `fomc.statement` from 2024-01-04 to 2026-12-01 (5,072 periods, 23 scheduled FOMC meetings). Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs (using TLT's 1 bp quoted spread). The returns are before UK tax.

**Verdict label: paper trade.** Every gating check passed. The deflated Sharpe ratio is 0.993 against the level 0.95, over 1 trial. StepM rejects zero alpha at a 10% family-wise error rate. Mean excess return after costs and tax is +0.000045 a period over `TLT` (and +0.000018 over market competitor `AGG`).

| Metric | Strategy, net | Buy and hold (`TLT`) |
| --- | --- | --- |
| Total | +14.5% | −9.1% |
| A year | +4.8% | −3.2% |
| Volatility | 3.4% | 12.2% |
| Sharpe ratio | +1.41 | −0.21 |
| Max drawdown | −3.1% | −18.1% |

Mean gross exposure was 6.2%, and turnover was 0.9% a rebalance (about eight round trips a year). Costs summed to 0.5% of capital over nearly three years, taking only 4% of the Sharpe ratio before costs (well within Carver's limit of a third).

**The signal before costs.** Separating the 23 scheduled FOMC windows from the rest of the sample exposes an important caveat behind the `paper trade` label:

| Slice | Observations | Mean gross (bps) | t-stat | Hit rate | Compounded price return |
| --- | --- | --- | --- | --- | --- |
| Inside FOMC windows (by meeting) | 23 | +4.56 | +0.16 | 52.17% | +0.84% |
| Inside FOMC windows (hourly bars) | 317 | +0.31 | +0.18 | 47.95% | +0.84% |
| Outside FOMC windows (hourly bars) | 4,755 | −0.39 | −0.93 | 49.97% | −18.72% |

**Did the thesis hold? Only weakly, with a major caveat.** Every headline metric beat `TLT` buy-and-hold (+14.5% vs −9.1%, Sharpe +1.41 vs −0.21, drawdown −3.1% vs −18.1%), and `TLT` prices were slightly positive inside the 23 FOMC windows (+0.84%) while falling −18.72% outside them. However, three-month Treasury bills earned roughly +13.4% (+4.4%/yr) over this span while the strategy sat in bills 93.8% of the time. The harness's Sharpe ratio over the bill rate is 0.00 a period, and the 23-meeting gross price return averages only +4.56 bps (t = +0.16). Almost all of the +1.41 headline Sharpe ratio comes from holding high-yielding cash rather than `TLT`, not from a statistically confirmed FOMC-window bond alpha.

## What it did without

- **A long sample.** Yahoo Finance holds only about 730 calendar days of hourly bars (23 scheduled FOMC meetings here). Testing the same three-day FOMC window on daily `TLT` bars back to 2002 (roughly 190 meetings) would have far higher power, and would be a natural revision.
- **A cash benchmark.** Because the rule is in cash 93.8% of the time, comparing against `TLT` rewards avoiding a −9.1% bond sell-off with 4.4% T-bills. Benchmarking a revision against `cash` would test the FOMC-window edge directly.
- **The full paper.** We read only the citation and published summary of Hillenbrand (2025) before testing. #1084 asks for a full review.

## Literature issues opened

- #1084: Hillenbrand (2025), *The Review of Financial Studies*.

## Its family's trials (2026-12-02, #1256)

Its revisions name this unit as their family (#1217), so its deflated Sharpe ratio now counts every trial of the family: 3, with `fomc-pre-window-tlt` and `fomc-pre-window-tlt-macro`. Its earlier record counted 1. The rule, its data and its Sharpe ratio are unchanged, so the trial count alone moves its DSR, from 0.993 to 0.897, under the level of 0.95. **Its verdict label changes from paper trade to rejected.**

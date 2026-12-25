# SPY intraday momentum with penultimate-hour confirmation

Draw `draw-1202051654`: a revise draw for `spy-intraday-momentum` (`strategies`, `equities`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** SPY's last half-hour follows its first-hour move when the penultimate hour agrees, so trading only on agreement beats cash.
- **Rule:** Hold SPY from 15:30 to 16:00, long when the first-bar and penultimate-hour returns are both positive, short when both are negative, else bills.
- **Result:** Sharpe -1.30 and -3.1% a year, against bills' +2.0% a year, from 2000 to 2026, with a drawdown of 60%; rejected.

## The claim

At 15:30 New York time (the close of the 14:30 hourly bar), hold `SPY` long over the final half-hour (`15:30` to `16:00`) when both the first-bar return (`r_1`, previous day's last close to `10:30`) and the penultimate-hour return (`r_12`, `14:30` to `15:30`) are positive, hold `SPY` short over the final half-hour when both are negative, and hold three-month Treasury bills whenever the two signals disagree or outside the final half-hour.

This revision directly addresses two failures of `spy-intraday-momentum` (`candidate`, +3.22%/yr net vs +17.47%/yr `SPY`, `sharpe, excess = −0.0085`, failed `excess after costs and tax` at −0.000081/period, failed `trading speed` with costs taking 43% of gross Sharpe):

1. Requiring `r_1` and `r_12` to agree in sign (Gao, Han, Li & Zhou 2018's joint confirmation rule, which lifted $R^2$ from 1.6% to 2.6% in their sample) cuts daily round-trip trades roughly in half, bringing trading costs inside Carver's one-third limit and concentrating exposure on higher-conviction intraday momentum days.
2. Setting `benchmark: cash` evaluates a short-duration, long/short timing rule (~5% mean gross exposure) against its actual opportunity cost (three-month Treasury bills), while still requiring positive net alpha above cash — a hurdle `spy-intraday-momentum` failed (+3.22%/yr vs ~4.4% cash).

## The mechanism

Gao, Han, Li and Zhou (2018) attribute market intraday momentum to two channels: infrequent institutional rebalancing and late informed trading near the closing auction. In their primary test on `SPY` (`1993–2013`), predicting the last half-hour (`r_13`) from the first half-hour (`r_1`) alone yielded $R^2 = 1.6\%$, while adding the penultimate half-hour (`r_12`) raised $R^2$ to 2.6%. Their second timing rule trades only when `r_1` and `r_12` have the same sign.

In `spy-intraday-momentum`, trading every single afternoon regardless of afternoon confirmation incurred 252 round trips per year, eating 43% of the gross Sharpe ratio and leaving net return (+3.22%/yr) below the risk-free bill rate (~4.4%/yr). Filtering for days when afternoon order flow (`14:30–15:30`) confirms the morning impulse (`prev close → 10:30`) skips conflicted days where morning news has already reversed, cutting round-trip costs roughly in half and testing whether the remaining high-conviction half-hours generate genuine positive net excess return above three-month Treasury bills out of sample in `2024–2026`.

## The sources

- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics*, 129(2), 394–414. Reviewed in full in `docs/literature/market-intraday-momentum.md` (specifically the joint `r_1` and `r_12` same-sign timing rule and the market-neutral benchmark note).
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. Reviewed in full in `docs/literature/post-publication-decay.md` (predicting post-publication decay on 2024–2026 out-of-sample data).
- `spy-intraday-momentum` (this registry): the prior trial using `r_1` alone against `SPY` buy-and-hold.
- Parameters (`first_bar: 5`, `one: 1`, `entry_start: 14.5`, `entry_end: 15`, `zero: 0`) are un-tuned structural clock/lag constants inherited directly from `spy-intraday-momentum`.

## The exact rule

- Ticker: `SPY`, Yahoo Finance hourly bars (`NYSE Arca`, regulated).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `first_bar: 5`, `one: 1`, `entry_start: 14.5`, `entry_end: 15`, `zero: 0`.
- Signal (`score`): `return(lag(price, first_bar), one)` (the first-bar return from previous day's last close to `10:30`).
- Condition (`when`): `clock(America/New_York) >= $entry_start` and `clock(America/New_York) < $entry_end` (the `14:30` bar, entering at `15:30` for the `15:30–16:00` bar) AND (`score > $zero` and `return(price, one) > $zero`, OR `score < $zero` and `return(price, one) < $zero`).
- Sizing: `weights: equal`, `side: sign` (+100% `SPY` when both returns are positive, −100% `SPY` when both are negative, 100% three-month Treasury bills otherwise).

## The result expected, and what refutes it

Expected: cutting daily round trips roughly in half should bring trading costs inside Carver's one-third limit (`trading speed` pass), raise annualised net return above three-month Treasury bills (`excess after costs and tax > 0` against `cash`), and achieve a higher gross and net Sharpe ratio over cash than `spy-intraday-momentum` (−0.0085 per-period excess Sharpe), while passing `DSR` (0.95).

Refuted if mean excess return over `cash` after costs is at or below zero, if `DSR` fails 0.95, if costs still exceed Carver's one-third limit, or if the gross last-half-hour directional return on confirmed days (`r_1` and `r_12` same sign) is zero or negative in `2024–2026` (confirming that intraday momentum in `SPY` has decayed out of sample even on confirmed days).

## The result

The test: `scripts/backtest.py spy-intraday-momentum-confirm`, on Yahoo Finance hourly bars for `SPY` from 2024-01-04 to 2026-12-01 (5,071 hourly bars, 2.91 years). Idle cash earns FRED's three-month bill rate (`DTB3`), fills pay IBKR costs and a 0.20%/yr default short borrow fee, and the benchmark is `cash` (`DTB3`). Because the strategy holds short positions, the harness reports before UK tax.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 1.000** against 0.95, over 1 trial), **excess after costs and tax** (**+0.000005 a period** vs `cash`), position (5.70% mean gross exposure / time in market), regulated venues, and **trading speed** (costs fell from 43% of gross Sharpe in `spy-intraday-momentum` down to **19%**, cleanly inside Carver's one-third limit) all passed. **StepM** (does not reject zero alpha at a 10% family-wise error rate), **tax** (short positions not covered), and **competitor** (`SPY`, −0.000071 a period) failed.

| Metric | Strategy, net (before tax) | Cash benchmark (`DTB3`) | `spy-intraday-momentum` (unfiltered) |
| --- | --- | --- | --- |
| Total | +16.6% | +13.4% | +9.7% |
| A year | +5.4% | +4.4% | +3.2% |
| Volatility | 2.3% | 0.3% | 3.2% |
| Sharpe ratio | +2.26 | +16.41 | +1.02 |
| Max drawdown | −1.2% | 0.0% | −1.9% |

Turnover dropped in half from 22.1% to 11.4% a rebalance, costs fell from 7.0% to **3.7%** of capital (19% of gross Sharpe), capital efficiency was +16.8%/yr, and annualised excess Sharpe ratio over cash rose to **+0.41** (reversing `spy-intraday-momentum`'s negative excess over cash).

**Critical finding — gross signal decomposition (harness feed vs. true same-day bars).** Decomposing the signal before costs uncovered a major interaction between hourly `yahoo-finance` bars and `fetchers.BACKFILL["yahoo-finance"] = 1 day`:

| Signal definition (final half-hour `15:30–16:00`, before costs) | Trades | Mean (bps/trade) | Cumulative sum | Win rate | `t`-stat |
| --- | --- | --- | --- | --- | --- |
| **Harness feed (24h `BACKFILL` lag — uses `t−1` signals):** | | | | | |
| Unfiltered `r_1` alone (`spy-intraday-momentum`) | 560 | +0.58 | +3.23% | 48.6% | +0.60 |
| Confirmed (`r_1` & `r_12` same sign) | 289 | +2.16 | +6.23% | 49.5% | +1.57 |
| — Long confirmed (`r_1 > 0, r_12 > 0`) | 162 | +0.66 | +1.06% | 48.8% | +0.50 |
| — Short confirmed (`r_1 < 0, r_12 < 0`) | 127 | +4.07 | +5.16% | 50.4% | +1.54 |
| Disagreed (`r_1` & `r_12` opposite sign, dropped) | 271 | −1.11 | −3.00% | 47.6% | −0.83 |
| **True same-day `SPY@hourly` (zero backfill lag — uses day `t` signals):** | | | | | |
| Unfiltered `r_1` alone (all 721 days) | 721 | −0.95 | −6.84% | 48.1% | −1.17 |
| Confirmed (`r_1` & `r_12` same sign) | 375 | −1.86 | −6.99% | 46.9% | −1.81 |
| — Long confirmed (`r_1 > 0, r_12 > 0`) | 212 | −1.34 | −2.84% | 45.8% | −1.11 |
| — Short confirmed (`r_1 < 0, r_12 < 0`) | 163 | −2.55 | −4.15% | 48.5% | −1.44 |
| Disagreed (`r_1` & `r_12` opposite sign) | 346 | +0.04 | +0.15% | 49.4% | +0.03 |

Because `fetchers.BACKFILL["yahoo-finance"]` is `timedelta(days=1)` (written for daily bars), every hourly bar becomes visible 24 hours after its bar start. At Tuesday `14:30` New York time, the last visible bar in `data` is **Monday `14:30` New York time** (which still satisfies `14.5 <= clock < 15`), while on Mondays and post-holiday days the last visible bar is Friday `15:30` (skipped). Consequently, **both `spy-intraday-momentum` and `spy-intraday-momentum-confirm` actually traded today's final half-hour (`15:30–16:00`) on yesterday's (`t−1`) morning and afternoon returns**. Under that unintended 24-hour lag, confirmed days beat disagreed days by +3.26 bps/trade (Welch `t = +1.71`), producing the positive +5.4%/yr net backtest result.

**The same-day thesis did not hold.** When evaluated on the actual same-day `SPY@hourly` bars with zero artificial 24-hour delay, the gross last-half-hour directional return on confirmed days was **−1.86 bps/trade** (−6.99% cumulative, `t = −1.81`; negative on both the long and short legs) and worse than disagreed days (+0.04 bps/trade, Welch `t = −1.16`). Thus, despite the `candidate` verdict and +1.0%/yr net excess over cash in the harness run, the true same-day `SPY` intraday momentum edge of Gao, Han, Li & Zhou (2018) did not hold out of sample in `2024–2026`. This strategy should **not** be promoted to paper trading on the basis of a 24-hour backfill artefact.

## What it did without

- **Hourly-appropriate backfill delay (`BACKFILL`).** `fetchers.BACKFILL["yahoo-finance"]` applies a 1-day delay to hourly Yahoo bars, shifting intraday `clock` and `return` signals back by 24 hours and dropping Mondays and post-holiday days. Fixing hourly visibility in the harness (e.g., keying `BACKFILL` by horizon or setting bar visibility to bar close) is needed before any intraday Yahoo Finance strategy can be trusted.
- **Longer intraday sample and UK tax on shorts.** Yahoo keeps only ~730 days of hourly bars (insufficient power for StepM), and `tax.py` does not cover short positions.
- **Shared-family DSR ledger.** Tracked in #1217 (`DSR` here counted 1 trial in the standalone store rather than 2 trials with `spy-intraday-momentum`).

## Literature issues opened

- None: both Gao, Han, Li & Zhou (2018) (`docs/literature/market-intraday-momentum.md`) and McLean & Pontiff (2016) (`docs/literature/post-publication-decay.md`) are already reviewed in full in `docs/literature/`.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The first-bar and penultimate-hour returns are now the same day's, as this write-up's decomposition asked. But with the gate at 14:30 the rule fills at 16:00 and holds to the next day's 10:30 close, not from 15:30 to 16:00. So it no longer tests the paper's last half-hour. `spy-intraday-momentum` (no write-up of its own) is in the same state: it goes from `candidate` to `rejected`, net Sharpe ratio +1.00 to +0.83, DSR 0.96 to 0.92.

| Feed | Result |
| --- | --- |
| A day late (before) | `candidate`, net Sharpe ratio +2.26, net total +16.6%, before costs +20.3% (net total plus costs), DSR 1.00 |
| At the close (now) | `rejected`, net Sharpe ratio +0.27, net total +5.9%, before costs +10.4% (net total plus costs), DSR 0.68 |

Both runs used the same store and the same day's data, 2024-01-04 to 2026-12-01. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate at 14:30 now enters at 15:30 and holds to 16:00, the last half-hour that this write-up names. But the rule reads the bars closed by 14:30. So `lag(price, 5)` reads the day before's 15:30–16:00 bar, not the first-bar return (previous close to 10:30), and `return(price, 1)` is 13:30–14:30, not 14:30–15:30. The 14:30–15:30 return isn't known when the order is placed. #1260 revises the lag as a new trial. `spy-intraday-momentum` (no write-up of its own) is in the same state: `rejected` both times, net Sharpe ratio +0.83 to +0.36, DSR 0.86 to 0.65.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio +0.27, net total +5.9%, before costs +10.4%, DSR 0.54 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio +0.73, net total +5.5%, before costs +9.9%, DSR 0.84 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.

# Intraday momentum in gold, silver and oil ETFs

Draw `draw-1202030844`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** The return of the first hour predicts the sign of the last half hour in commodity ETFs, as in SPY.
- **Rule:** Each day, trade GLD, SLV and USO in the last half hour in the direction of their return from the previous close to the first hour's close, else bills.
- **Result:** Sharpe -15.27 against the benchmark's +0.31 from 2004 to 2026, with a drawdown of 100% against 59%; rejected.

## The claim

The return from the previous close to the end of the first hour of trading predicts the sign of the last half hour's return, in commodity ETFs as in SPY. So trade each of GLD, SLV and USO in the last bar of each day in the direction of its own early return, with `spy-intraday-momentum`'s rule unchanged. The book earns a positive return after costs.

## The mechanism

Gao, Han, Li and Zhou argue that two groups trade late in the day in the direction of the day's early news. Traders who rebalance leveraged ETFs and hedge options must buy after rises and sell after falls. Informed traders who wait for the close's liquidity finish their orders then. Commodity ETFs carry the same flows: GLD, SLV and USO have leveraged siblings, active options, and news that comes overnight from Asian and European markets. The ones who lose to the rule are the traders who supply liquidity at the close against that flow.

## The sources

- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. Reviewed in `docs/literature/market-intraday-momentum.md`. Its Table 13 tests ten other ETFs, with out-of-sample R² from 0.70% (QQQ) to 6.53% (EEM). The review doesn't say whether commodity ETFs are among them.
- `spy-intraday-momentum`, the same rule on SPY: a candidate, with a net Sharpe ratio of 1.02 from 2024 to 2026.

## The exact rule

- Tickers: GLD, SLV and USO, Yahoo's hourly bars.
- Horizon: hourly.
- Everything else is `spy-intraday-momentum`'s, with the same parameters, chosen there and not tuned here. Each ticker's score is its return over the one bar that ends with the first hourly bar's close (`return(lag(price, first_bar), one)`, `first_bar: 5`). It holds that sign (`side: sign`) only in the bar from `entry_start: 14.5` to `entry_end: 15` New York time, in equal shares, and bills otherwise.
- Benchmark: the default, 1/N of the three held long.

Yahoo keeps about two years of hourly bars, so the test has little power, as for SPY.

## The result expected, and what refutes it

Expected: a positive mean return after costs, with a Sharpe ratio below SPY's 1.02, because commodity ETFs are less liquid and have wider spreads.

Refuted if the mean return after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.

## The result

The test: `scripts/backtest.py commodity-etf-intraday-momentum`, on Yahoo's hourly bars from 2024-01-04 to 2026-12-01 (5,071 periods), with idle cash at the three-month bill rate. Tax isn't applied, because the rules here don't cover shorts.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over 1/N is −0.000301 a period.

| Metric | Strategy, net | 1/N of the three, held long |
| --- | --- | --- |
| Total | −53.5% | +90.6% |
| A year | −23.1% | +24.8% |
| Volatility | 2.9% | 27.7% |
| Sharpe ratio | −9.09 | +0.94 |
| Max drawdown | −53.5% | −39.2% |

Mean gross exposure was 11.0%, one bar a day. Costs came to 71.4% of capital.

**The thesis did not hold, even before costs.** The harness reports that the rule's return before costs isn't positive. So in these two years, the early-day sign of GLD, SLV and USO didn't predict their last half hour, while the same rule on SPY earned a net Sharpe ratio of 1.02.

**The costs are overstated.** About 5 basis points a fill, where GLD's and SLV's published spreads are about 1. These ETFs have no quoted spread in the registry, so the harness estimates one from the bars' ranges (#1175). The sign before costs, not the size of the loss, is what refutes the thesis.

## What it did without

- **A long sample.** Yahoo keeps about two years of hourly bars.
- **A quoted spread.** The ETFs' spreads are estimated (#1175).
- **The paper's own commodity results.** The review doesn't say whether its ten other ETFs include commodity funds.

## Literature issues opened

None. Its source is reviewed already (`docs/literature/market-intraday-momentum.md`). Issue #1175, not literature, now covers ETFs as well as FX pairs.

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The first-bar signal is now the same day's. With the gate at 14:30 the rule fills at 16:00 and holds to the next day's 10:30 close, not the last half-hour.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio -3.58, net total -23.9%, before costs +22.6% (net total plus costs), DSR 0.00 |
| At the close (now) | `rejected`, net Sharpe ratio -1.95, net total -70.2%, before costs -25.4% (net total plus costs), DSR 0.00 |

Both runs used the same store and the same day's data, 2024-01-04 to 2026-12-01. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate at 14:30 now enters at 15:30 and holds to 16:00, the last bar of the day, as this write-up says. But the rule reads the bars closed by 14:30, so `lag(price, 5)` reads the day before's last bar, not the first-bar return. #1260 revises the lag as a new trial.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -1.95, net total -70.2%, before costs -25.4%, DSR 0.00 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio -7.26, net total -41.0%, before costs +12.6%, DSR 0.00 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -97.98% | -97.95% |
| Sharpe ratio, net | -15.270 | -15.272 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 109.1% | 109.1% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.

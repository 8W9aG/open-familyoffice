# Intraday momentum in NYMEX energy futures into the settlement

Draw `draw-1209085347`: an explore draw for an hourly strategy in the futures market. Its suggestions put HO among the first tickers, and no hourly strategy trades HO or NG yet. This thesis was written before any test.

## In brief

- **Claim:** The energy futures' move from the last settlement to 13:00 carries on through the 14:30 settlement.
- **Rule:** Hold CL, HO and NG long or short, by the sign of that move, from 14:00 to 15:00 New York time, else bills.
- **Result:** Sharpe -8.20 against buy and hold's +0.20 from 2024 to 2026, with a drawdown of 80% against 42%; rejected.

## The claim

The return of NYMEX heating oil (HO), WTI crude (CL) and natural gas (NG) futures from the previous afternoon to 13:00 New York time predicts the sign of their return in the hour from 14:00 to 15:00, which holds the 14:30 settlement of all three. Hold each future long after a rise and short after a fall, in that hour only, and bills otherwise. The book earns more than bills after costs.

## The mechanism

Hedging demand (Baltussen et al. 2021). Option dealers who are short gamma, funds that target volatility, and trend followers trade in the direction of the day's move. Many of them trade near the close, when the settlement price fixes their margin and their marks. Energy futures have a large options market (WTI options are among the most traded commodity options) and leveraged ETFs on crude and natural gas, such as UCO and BOIL, that must rebalance in the direction of the day's move into the close. The NYMEX settlement for CL, HO and NG is the volume-weighted price from 14:28 to 14:30 New York time, so that flow lands in the hour that holds 14:30. The losers are traders who must trade at the settlement whatever the price, and liquidity takers on the other side of the move.

## The sources

- Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. <https://doi.org/10.1016/j.jfineco.2021.04.029>. Published in 2021. It reports intraday momentum across more than 60 futures markets. Its full text couldn't be read here (SSRN refuses the fetch, as it did for `treasury-futures-intraday-momentum`), so its sample end isn't given, and whether its commodity futures show the effect isn't stated here. Issue #1070 holds its review.
- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. The first-half-hour form, on SPY (`docs/literature/market-intraday-momentum.md`).

## Related units

- `treasury-futures-intraday-momentum` tested the same rule on ZN and ZB, and was rejected: the edge before costs was too small to tell from zero.
- `commodity-etf-intraday-momentum-rod` tested the rest-of-day signal on GLD and SLV.
- `crude-eia-report-drift-hourly` followed CL's reaction to the weekly EIA report, and was rejected.

No unit tests the rest-of-day signal on energy futures.

## The exact rule

- Tickers: CL, HO and NG, Yahoo's continuous front-month futures, hourly bars. Yahoo stamps 23 bars a day in New York time: 00:00 to 16:00 and 18:00 to 23:00.
- Horizon: hourly.
- Signal: `return(price, 21)`, the change over the last 21 bars. A rule that acts at 13:00 reads the bars closed by 13:00. The 21 bars back from the 12:00 bar's close reach the 14:00 bar's close on the day before, at 15:00, the first close after the 14:30 settlement. So the score is the return from just after the last settlement to 13:00.
- Gate: `clock(America/New_York) >= 13 and < 14`. A gate on 13:00 fills at 14:00 and holds to 15:00 (#1235), the hour that holds the 14:30 settlement.
- Sizing: `side: sign`, equal weights: each future is held long when its score is above 0 and short when below, a third of the book each.
- Benchmark: the default, 1/N of CL, HO and NG bought and held.
- Parameters: `rest_of_day: 21`, `entry_start: 13`, `entry_end: 14`, the same values as the Treasury unit. No other value is tried.

## The result expected, and what refutes it

Expected: a positive mean return in the held hour before costs, with the held hour's return in the same direction as the rest-of-day return more often than not.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule makes a round trip in each future each day, and the futures have no quoted spread in the registry, so the harness charges a range estimate (#1175). A true spread of one tick is about 0.2 bp of CL, 0.4 bp of HO and 0.3 bp of NG, so the range estimate likely overstates the cost. If costs decide it, the sign before costs is the part of the claim that the data can speak to, and the write-up reports it. Yahoo keeps about 730 days of hourly bars, so the test has little power (#1360).

## The result

The test: `scripts/backtest.py energy-futures-intraday-momentum`, on Yahoo's hourly CL, HO and NG futures from 2024-07-15 to 2026-12-09 (13,807 periods), with idle cash at the three-month bill rate.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, and StepM doesn't reject a zero alpha.

| Metric | Strategy, net | CL, HO and NG bought and held |
| --- | --- | --- |
| Total | −79.4% | +5.5% |
| A year | −48.2% | +2.3% |
| Volatility | 8.5% | 47.4% |
| Sharpe ratio | −8.20 | +0.20 |
| Max drawdown | −79.9% | −42.4% |

The book held a position in 599 of the hours, 4.3% of them, one hour a day as the rule says. Its mean return in a held hour was −14.5 bp, against +3.2 bp for the benchmark in the same hours. Costs came to 84% of capital: the futures have no quoted spread in the registry, so the harness charges a range estimate (#1175), about 13 bp for each day's round trip.

**The thesis did not hold, also before costs.** It named a mean excess over bills after costs at or below zero, or a DSR under the level, as refutations, and both apply. A check outside the harness, on the same Yahoo bars, signs each future's 14:00 bar by its return over the 21 bars to 13:00, as the rule does:

| Future | Days | Mean signed hour | t | Signed hour above 0 | Mean absolute hour |
| --- | --- | --- | --- | --- | --- |
| CL | 599 | +0.50 bp | +0.21 | 49.7% | 38.8 bp |
| HO | 595 | −1.51 bp | −0.47 | 50.4% | 44.5 bp |
| NG | 592 | −2.62 bp | −0.69 | 47.8% | 63.7 bp |
| Pooled | 1,786 | −1.20 bp | −0.66 | | |

The signal predicts none of the settlement hour: its mean is below zero, and its hit rate is a coin's. So a quoted spread would not save it. One tick is about 0.2 bp of CL, 0.4 bp of HO and 0.3 bp of NG, so at the quoted spread the book would still lose about 1.5 bp a day before bills.

**After the source.** The whole sample is after the source's split, the end of 2021 (published 2021, with no sample end given), so the test is all out of sample. Its Sharpe ratio there is −7.71 against the benchmark's +0.28.

## What it had to do without

- Long hourly bars. Yahoo keeps about 730 days, so the test has little power. Databento's CME data would give CL, HO and NG bars from 2010 (#1360, `wanted` in the spec).
- A quoted spread. The registry has none for CL, HO or NG, so the harness charges a range estimate, far above the true one-tick spread (#1175). The signal fails before any cost, so this doesn't change the verdict.
- The paper's own window. Baltussen et al. predict the last half hour from the rest of the day. With hourly bars, this rule holds the hour from 14:00 to 15:00, which holds the 14:28 to 14:30 settlement window and the half hour after it.
- RB, NYMEX gasoline, which settles at 14:30 too. It isn't registered.
- The full text of the source. Its sample end isn't given because the text couldn't be read, and whether its commodity futures show the effect isn't known here.

## Literature

Baltussen et al. (2021) is already queued for review in #1070, and Gao et al. (2018) has its review in `docs/literature/market-intraday-momentum.md`, so no new literature issue was opened.

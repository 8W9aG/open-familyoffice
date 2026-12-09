# Intraday momentum in NYMEX energy futures into the settlement

Draw `draw-1209085347`: an explore draw for an hourly strategy in the futures market. Its suggestions put HO among the first tickers, and no hourly strategy trades HO or NG yet. This thesis was written before any test.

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

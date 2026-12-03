# Intraday momentum in Treasury futures into the settlement

Draw `draw-1203222935`: an explore draw for an hourly strategy in the futures market. Its suggestions put ZN and ZB first. This thesis was written before any test.

## In brief

- **Claim:** The Treasury futures' move from the last settlement to 13:00 carries on into the 15:00 settlement.
- **Rule:** Hold ZN and ZB long or short, by the sign of that move, from 14:00 to 15:00 New York time, else bills.
- **Result:** Sharpe -5.90 against buy and hold's -1.00 from 2024 to 2026, with a drawdown of 13% against 16%; rejected.

## The claim

The return of 10-year and 30-year Treasury futures (ZN, ZB) from the previous day's settlement to 13:00 New York time predicts the sign of their return in the last hour before the 15:00 settlement. Hold each future long after a rise and short after a fall, in that hour only, and bills otherwise. The book earns more than bills after costs.

## Why Treasury futures

`etf-rod-intraday-momentum` and `commodity-etf-intraday-momentum-rod` tested the rest-of-day signal on equity and commodity ETFs. Baltussen, Da, Lammers and Martens (2021) report it across more than 60 futures markets, which include bond futures. No unit here tests it on bond futures. The cost of a futures fill is per contract, not per share, and ZN and ZB are among the most liquid futures in the world.

## The mechanism

Hedging demand (Baltussen et al. 2021). Dealers who are short gamma, funds that target volatility, and trend followers trade in the direction of the day's move, and many of them trade near the close, when the settlement price fixes their margin and their marks. In Treasury futures the settlement is at 15:00 New York (14:00 Chicago), so that flow comes in the last hour before it. The losers are traders who must trade at the settlement whatever the price, and liquidity takers on the other side of the move.

## The sources

- Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. <https://doi.org/10.1016/j.jfineco.2021.04.029>. Published in 2021. Its full text couldn't be read here (ScienceDirect and SSRN refuse the fetch), so its sample end isn't given. Issue #1070 holds its review.
- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414. The first-half-hour form, on SPY (`docs/literature/market-intraday-momentum.md`).

## The exact rule

- Tickers: ZN and ZB, Yahoo's continuous front-month futures, hourly bars. Yahoo stamps 23 bars a day in New York time: 00:00 to 16:00 and 18:00 to 23:00.
- Horizon: hourly.
- Signal: `return(price, 21)`, the change over the last 21 bars. A rule that acts at 13:00 reads the bars closed by 13:00. The 21 bars back from the 12:00 bar's close reach the 14:00 bar's close on the day before, which is 15:00, the settlement. So the score is the rest-of-day return from the last settlement to 13:00. On a Monday the 21 bars reach Friday's 15:00 too.
- Gate: `clock(America/New_York) >= 13 and < 14`. A gate on 13:00 fills at 14:00 and holds to 15:00 (#1235), the last hour before the settlement.
- Sizing: `side: sign`, equal weights: each future is held long when its score is above 0 and short when below, half the book each.
- Benchmark: the default, 1/N of ZN and ZB bought and held.

## The result expected, and what refutes it

Expected: a positive mean return in the held hour before costs, with the last hour's return in the same direction as the rest-of-day return more often than not.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule makes a round trip in each future each day, and the futures' spreads are range-estimated (#1175), so costs may decide it. If so, the sign before costs is the part of the claim that the data can speak to. Yahoo keeps about 730 days of hourly bars, so the test has little power (#1360).

## The result

The test: `scripts/backtest.py treasury-futures-intraday-momentum`, on Yahoo's hourly ZN and ZB futures from 2024-07-15 to 2026-12-03 (13,648 periods), with idle cash at the three-month bill rate.

**Verdict label: rejected.** The deflated Sharpe ratio is about 0 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over the benchmark is −0.000003 a period.

| Metric | Strategy, net | ZN and ZB bought and held |
| --- | --- | --- |
| Total | −12.0% | −8.7% |
| A year | −5.2% | −3.7% |
| Volatility | 1.6% | 7.6% |
| Sharpe ratio | −5.90 | −1.00 |
| Max drawdown | −12.8% | −15.6% |

The book held a position 4.35% of the hours, one hour in 23, as the rule says. Costs came to 22.7% of capital. The harness reports that they take 229% of the Sharpe ratio before costs, so that ratio was positive but small. The volatility is low because the book is in bills for 22 hours of 23, so the Sharpe ratio is large and negative for a small loss a year.

**The thesis did not hold.** It named a mean excess over bills after costs at or below zero, or a DSR under the level, as refutations, and both apply. Before costs the pattern is too small to tell from zero. A check outside the harness, on the same Yahoo bars (594 days), gives a mean of +0.08 bp a day for ZN and +0.19 bp for ZB on the signed last hour, with t-statistics of 0.27 and 0.36. A mean last hour moves ZN by 4.8 bp and ZB by 8.4 bp, so the signal predicts almost none of it. A round trip each day at the range-estimated spread (#1175) costs about 4 bp of the book a day, twenty times the edge before costs.

**After the source.** The whole sample is after the source's split, the end of 2021 (published 2021, with no sample end given), so the test is all out of sample. Its Sharpe ratio there is −3.31 against the benchmark's −0.46.

## What it had to do without

- Long hourly bars. Yahoo keeps about 730 days, so the test has little power. Databento's CME data would give ZN and ZB hourly bars from 2010 (#1360, `wanted` in the spec).
- A quoted spread. ZN's true spread is one tick, 1/64 of a point, about 1.4 bp of the price, and ZB's is 1/32, about 2.7 bp. The range estimate is likely higher, so the true cost is likely lower (#1175). Even at the quoted spread, a round trip each day would cost more than ten times the edge before costs measured here.
- The paper's own window. Baltussen et al. predict the last half hour from the rest of the day. With hourly bars, this rule predicts the last hour from the return to 13:00, one hour earlier.
- The full text of the source. Its sample end isn't given because the text couldn't be read.

## Literature

Baltussen et al. (2021) is already queued for review in #1070, and Gao et al. (2018) has its review in `docs/literature/market-intraday-momentum.md`, so no new literature issue was opened.

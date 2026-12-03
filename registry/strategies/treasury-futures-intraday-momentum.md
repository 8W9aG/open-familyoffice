# Intraday momentum in Treasury futures into the settlement

Draw `draw-1203222935`: an explore draw for an hourly strategy in the futures market. Its suggestions put ZN and ZB first. This thesis was written before any test.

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

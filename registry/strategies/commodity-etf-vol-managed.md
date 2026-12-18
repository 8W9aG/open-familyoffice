# Commodity ETFs held 1/N, each cut in the quarters that it is turbulent against its own past

Draw `draw-1218061523`: revise, commodities, quarterly. A revision of [`commodity-etf-relative-volatility`](commodity-etf-relative-volatility.md), a new trial in the family of [`commodity-etf-low-volatility`](commodity-etf-low-volatility.md).

## Thesis

**What failed in the unit revised.** `commodity-etf-relative-volatility` scored DBA, DBB, DBE, USO, SLV and GLD on their 504-day over 63-day volatility. It held the two highest scores long and the two lowest short, and it was rejected: Sharpe ratio −0.25, and −0.06 after the source's sample end. The ranking changed from quarter to quarter as planned, but the rotation earned nothing. Its write-up gave a reading: a fund that is turbulent against its own past has often just fallen hard, and when it rebounds, the short leg loses. It also said that Moreira and Muir's result is about the timing of risk in one asset, and says nothing about which of six funds earns more. So the unit revised used the volatility signal in a form that its mechanism does not support.

**The claim.** Use the same signal in the form that the mechanism supports: in time, for each fund on its own, and never short. Hold the six funds long in equal shares. Each quarter, cut each fund's share by its 504-day over 63-day volatility when that ratio is below 1, so a fund whose last quarter was more turbulent than its past two years is held at less than its full share, and the rest is in bills. This book earns a higher Sharpe ratio than 1/N of the six held all the time.

**The mechanism.** Moreira and Muir (2017) find that recent volatility predicts the next month's volatility well and the next month's return barely. So when a fund's volatility jumps, its risk rises and its expected return does not rise with it. A holder who cuts the fund then gives up little return for much less risk. With no short leg, a rebound after a sharp fall costs the book only the part of the fund that it sold, not a short position. Who loses to it: a holder who keeps a fixed share through the turbulent quarters carries the extra risk without pay for it.

**The sources.**

- Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility", *Journal of Futures Markets* 35(3), 274–297. The family's main source, kept so that the `after the source` split stays the same as for the other members. Its abstract gives a sample from 1985 to 2011, so the sample end is 2011 and the publication 2015 (issue 1544).
- Moreira, A. and Muir, T. (2017), "Volatility-Managed Portfolios", *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). The source of the mechanism. Its sample ends in 2015. It scales a factor by the inverse of its recent variance, up and down. This unit can only scale down, as the grammar's `scale` is clipped at 1, and it uses the ratio of volatilities, not of variances.
- Cederburg, O'Doherty, Wang and Yan (2020) (`docs/literature/volatility-managed-portfolios-reply.md`). Out of sample, across many portfolios, the time-series rule helps about as often as it hurts. This is a reason to expect a small gain at most.

**What the dependency graph says.** Of the six funds, only GLD has a report (`docs/tickers/GLD.md`, data through 2026-12-10), and its section 4 says that the latest build has no usable edge into GLD. The thesis uses no graph edge.

**The exact rule.** At the start of each quarter, hold each of the six funds long at 1/6 of the book. Multiply each fund's share by the standard deviation of its daily returns over the last `long` = 504 trading days, divided by that over the last `short` = 63 trading days, clipped at 1. The rest of the book is in bills. The benchmark is 1/N of the six funds held long. The windows are the ones of the unit revised and were not tuned.

**The result expected.** A Sharpe ratio above the 1/N benchmark's over the full sample, and a mean gross exposure below 100%, with a smaller maximum drawdown than the benchmark's.

**What refutes it.** A Sharpe ratio at or below the 1/N benchmark's over the full sample, or after 2011.

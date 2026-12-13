# Commodity ETFs calm against their own past over those turbulent against it, held a quarter

Draw `draw-1213142142`: revise, commodities, quarterly. A revision of [`commodity-etf-low-volatility`](commodity-etf-low-volatility.md), a new trial in its family.

## Thesis

**What failed in the unit revised.** `commodity-etf-low-volatility` ranked DBA, DBB, DBE, USO, SLV and GLD on their raw 252-day volatility. It held the two calmest long and the two most volatile short, and it was rejected: Sharpe ratio +0.03, and +0.05 after the source's sample end. Its write-up gave a probable cause. The level of volatility is mostly a fixed trait of each fund: gold and agriculture are usually calm, oil and silver usually volatile. So the book was close to a fixed bet long the one pair against the other, with a beta of −0.33 to the six funds held long, and not a rotation on a signal.

**The claim.** Rank each fund on its recent volatility against its own longer-run volatility, not on the level. The two funds whose last quarter is calmest against their own past two years then earn more over the next quarter than the two funds whose last quarter is most turbulent against their own past. A book long the first two and short the last two earns a positive excess return.

**The mechanism.** Two reasons, both in the sources below. First, the low-volatility effect of Fuertes, Miffre and Fernandez-Perez (2015): investors who like lottery-like payoffs, or who cannot borrow, overpay for volatile contracts. A ratio to the fund's own past keeps that comparison but removes the fixed trait. Each fund can then be on either side, as its risk moves. Second, Moreira and Muir (2017) find that last month's volatility predicts next month's volatility well and next month's return barely. So when a fund's volatility rises, its expected return does not rise with it, and its return per unit of risk falls. A holder who is forced to cut risk when volatility jumps sells at that time, such as a fund with a volatility budget or a margined speculator, and loses to this rule. Holders who buy the calm fund are paid for the risk they take.

**The sources.**

- Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility", *Journal of Futures Markets* 35(3), 274–297. This is the main source, as in the unit revised. Its abstract gives a sample from 1985 to 2011, so the sample end is 2011 and the publication 2015. Its full text was not read (issue 1544).
- Moreira, A. and Muir, T. (2017), "Volatility-Managed Portfolios", *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). Its sample ends in 2015. It scales one factor through time and does not rank assets against each other, so it supports the mechanism only. The reply of Cederburg, O'Doherty, Wang and Yan (2020, `docs/literature/volatility-managed-portfolios-reply.md`) finds that the time-series rule helps about as often as it hurts, which is a reason to expect little.

**What the dependency graph says.** Of the six funds, only GLD has a report (`docs/tickers/GLD.md`), and its section 4 says that the latest build has no usable edge into GLD. The thesis uses no graph edge.

**The exact rule.** At the start of each quarter, score each fund as the standard deviation of its daily returns over the last `long` = 504 trading days, divided by the standard deviation over the last `short` = 63 trading days. A high score means that the last quarter was calm against the fund's own past two years. Hold the `holdings` = 2 highest scores long and the 2 lowest short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long. Only the score changes from the unit revised: the funds, the quarter, the two of six on each side and the equal shares are the same.

**The result expected.** A long-short Sharpe ratio above 0 over the full sample, and a mean excess over the benchmark above 0 after 2011. The ranking should change from quarter to quarter, and the beta to the benchmark should be nearer 0 than the −0.33 of the unit revised.

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2011.

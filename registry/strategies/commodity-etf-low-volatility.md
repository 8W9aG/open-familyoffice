# Low-volatility commodity ETFs over high-volatility ones, held a quarter

Draw `draw-1203022009`: explore, commodities, quarterly.

## Thesis

**The claim.** Among six US-listed commodity funds (DBA, DBB, DBE, USO, SLV, GLD), the two with the lowest past-year volatility earn more over the next quarter than the two with the highest. A book long the two calm funds and short the two volatile ones earns a positive excess return.

**The mechanism.** Fuertes, Miffre and Fernandez-Perez (2015) find that commodity futures with high idiosyncratic volatility earn less than those with low idiosyncratic volatility, as in stocks. Two causes are put forward for this low-volatility effect. Investors who like lottery-like payoffs overpay for the volatile contracts. And investors who cannot borrow buy volatile assets for exposure, in place of leverage. The losers are the investors who hold the volatile funds for their upside, such as retail holders of USO and SLV.

**The sources.** Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility", *Journal of Futures Markets* 35(3), 274–297, March 2015. Its abstract states a sample "over the 1985 to 2011 period". So the sample end is 2011 and the publication 2015. The full text could not be read (the publisher and the repository refused automated reads), so the paper's exact IVol estimate, ranking window and quantiles are not used here.

**The exact rule.** At the start of each quarter, score each fund on the inverse of the standard deviation of its daily returns over the last `window` = 252 trading days. Hold the `holdings` = 2 highest scores (the calmest) long and the 2 lowest (the most volatile) short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long.

**What it does without.** Total volatility stands in for idiosyncratic volatility: the grammar has no regression on a commodity factor. Six funds, not 27 futures, so each leg has only two funds. The 252-day window is my choice, not the paper's.

**The result expected.** A positive mean excess return over the benchmark, with a Sharpe ratio of the long-short book above 0, and a positive mean after the source's sample end (2012 on).

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2011.

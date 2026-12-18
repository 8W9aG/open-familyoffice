# Commodity futures with negative skew over those with positive skew, held a quarter

## Thesis

**The claim.** Among the sixteen commodity futures in the registry (CL, NG, HO, GC, SI, HG, PL, ZC, ZW, ZS, KC, SB, CT, CC, LE, HE), the four whose daily returns had the most negative skewness over the past year earn more over the next quarter than the four with the most positive skewness. A book long the four negative-skew futures and short the four positive-skew ones earns a positive return over bills.

**The mechanism.** Fernandez-Perez, Frijns, Fuertes and Miffre (2018) find that commodity futures with negatively skewed past returns earn more than those with positively skewed past returns. They give two causes. First, investors with the preferences of cumulative prospect theory overweight small chances of a large gain. So they overpay for lottery-like contracts with positive skew, and they underpay for contracts with negative skew. Second, skewness tracks the hedging pressure and the slope of the futures curve. The losers are the buyers of lottery-like contracts, and the hedgers who pay to lay off their tail risk.

**Why this revises `commodity-etf-skewness`.** That unit tested the signal on six US commodity funds (DBA, DBB, DBE, USO, SLV, GLD), and it was rejected with a Sharpe ratio of −0.20. Its write-up gave the reason that six funds cannot form the paper's quintile legs: one fund's jump set the result. Its `wanted` entry asked for a broad cross-section of futures. The registry now has sixteen of Yahoo's continuous futures, which the harness back-adjusts by ratio at each roll (#2836). So this unit makes legs of four contracts, a quarter of the cross-section, near the paper's quintiles of 27. It is a new trial in the family `commodity-etf-skewness`, and that unit's result stays published.

**The draw.** draw-1218204554 drew an explore strategy in futures at a quarterly horizon. The paper holds each portfolio for one month. This unit holds it for a quarter, because the draw asks for a quarterly horizon. The paper's skewness is measured over twelve months, so a signal of that length should change slowly, and a quarter's hold may keep most of it. That is an assumption that this test checks, not a result of the paper.

**The sources.** Fernandez-Perez, A., Frijns, B., Fuertes, A.-M. and Miffre, J. (2018), "The skewness of commodity futures returns", *Journal of Banking & Finance* 86, 143–158. The write-up of `commodity-etf-skewness` read the accepted manuscript. It quotes the sample, "January 1987 to November 2014", for 27 commodity futures. So the sample end is 2014-11-30, and the publication is 2018. The rule there: at each month's end, the moment coefficient of skewness of each commodity's daily returns over the past twelve months. The paper sorts the commodities into quintiles, and holds the most negative quintile long and the most positive short, for one month. Its own backtest is not evidence here. Issue #2030 holds the full review of the paper. This run did not read the paper again: it is unattended, so it uses only the earlier write-up's reading.

**What the dependency graph says.** The rule reads only each future's own daily returns, and it uses no edge. The draw suggested edges into 6E, MGC and HE from the 2020 build. None of them bears on a rank of skewness, so the rule doesn't use them. The ticker reports for HO, CT and HE give each series' skew over its full history (HO −0.35, for example), but no report ranks the futures on skew, so the rule takes nothing from them.

**The rule.**

- Universe: CL, NG, HO, GC, SI, HG, PL, ZC, ZW, ZS, KC, SB, CT, CC, LE, HE, Yahoo's continuous front months, back-adjusted by the harness at each roll.
- At the start of each quarter, score each future on the negative of the skewness of its daily price changes over the last 252 bars (`difference(value(zero), skewness(price, window))`, `window: 252`).
- Hold the four futures with the highest score (the most negative skew) long and the four with the lowest score short, in equal weights, half the gross on each side.
- The benchmark is cash, the three-month bill rate, because a long-short book has no long-only universe to compare with. That is the benchmark of `commodity-momentum-sixteen`, which uses the same sixteen futures.
- One trial. No parameter is searched.

**The result expected.** A Sharpe ratio above 0, with a return a year above bills, over the full sample. A positive mean excess over bills after the source's sample end (December 2014 on).

**What would refute it.** A Sharpe ratio at or below 0. A return a year at or below that of bills. Or a mean excess over bills after 2014-11-30 that isn't above 0. A Sharpe ratio above 0 that fails the deflated Sharpe ratio for the family's trials is not evidence either.

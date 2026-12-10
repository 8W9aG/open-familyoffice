## Thesis

**The claim.** Among six US-listed commodity funds (DBA, DBB, DBE, USO, SLV, GLD), the two whose largest one-day gain over the last month was the smallest earn more over the next week than the two whose largest one-day gain was the biggest. A book long the two low-MAX funds and short the two high-MAX funds, rebalanced each week, earns a positive excess return.

**The mechanism.** Bali, Cakici and Whitelaw (2011) find that stocks with the largest maximum daily return in the past month earn less in the next month. Their explanation is lottery demand: some investors overpay for an asset that has just shown a very large one-day gain, because they overweight a small chance of another one. Commodity funds have such buyers. Retail flows went into USO in April 2020 and into SLV in the "silver squeeze" of January 2021, each after a jump. If such buyers push a fund above its value after a jump, the fund gives back part of the push in the following days, and a fund with no jump does not. The losers are the buyers who chase the last large move. The rule acts each week, not each month, because a fund's price is tied to its futures by creation and redemption, so a push in its price should not last as long as a push in a single stock's.

**The sources.** Bali, T. G., Cakici, N. and Whitelaw, R. F. (2011), "Maxing out: Stocks as lotteries and the cross-section of expected returns", *Journal of Financial Economics* 99(2), 427–446. It is in issue #2451, which is not reviewed yet, and this unattended run did not read it. So the thesis gives the publication year, 2011, from the journal's volume, and no sample end. The rule here moves its signal from stocks to commodity funds; that move is this unit's own assumption, not the paper's finding.

**Related units.** On the same six funds, `commodity-etf-low-volatility` (quarterly, 252-day volatility) and `commodity-etf-skewness` (monthly, 252-day skewness) were both rejected, with Sharpe ratios of +0.03 and −0.20. MAX over 21 days is correlated with volatility, but it reads a shorter window and only the largest gain, and it is rebalanced each week. A third rejection on this universe would say that the six funds' tails carry no next-period signal at any of the three horizons.

**What the dependency graph says.** No report in `docs/tickers/` covers these six funds, and the graph's edges are on the Modal Volume, not in this checkout. The rule uses no edge.

**The exact rule.** At the start of each week, score each fund on the negative of the largest one-day change in its close over the last `window` = 21 daily bars. Hold the `holdings` = 2 highest scores (the smallest maximum gain) long and the 2 lowest (the largest maximum gain) short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long.

**The result expected.** A long-short Sharpe ratio above 0 over the full sample, and a positive mean excess after the source's publication (2012 on).

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2011-12-31.

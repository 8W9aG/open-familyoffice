# Commodity futures that funds sold while the VIX rose

## The claim

When the VIX has risen over a quarter and managed money has cut its net long position in a commodity future over the same quarter, that future then earns more for its risk than the eight futures held all the time. So hold each future only in the weeks after both have happened, and bills otherwise.

## The mechanism

A rise in the VIX tightens the risk limits of financial traders. They sell commodity futures because of their own losses and limits, not because of news about the commodity. Hedgers must then take back price risk that they wanted to pass on. They do so only at a lower price, and the lower price is an expected gain for whoever holds the future next. The losers are the funds that sell under pressure.

The selling is slow to undo. The source finds that the index traders' change in position after a move in the VIX mostly persists over thirteen weeks. So the risk stays with the hedgers for about a quarter, and the pay for it should come over weeks, not hours.

The counter-argument is strong. The VIX also rises when the world economy weakens, and demand for oil, copper and grain then falls. Managed money follows trends, so a cut in its position also marks a falling price, which may go on falling. Gold is bought in stress. In each case the rule buys too early, or buys the wrong thing.

## The sources

- **Cheng, Kirilenko and Xiong, "Convective Risk Flows in Commodity Futures Markets"**, *Review of Finance* 19(5), 2015, pages 1733 to 1781. The draft of March 2014 on the CFTC's website was read. Its data end on 1 June 2011, and its crisis period starts on 15 September 2008. From then, a rise in the VIX of one standard deviation goes with a cut of 0.20 standard deviations in index traders' positions and of 0.12 in hedge funds', and with a rise of 0.16 in hedgers'. Prices fall in the same week. Before the crisis it finds almost no such response. **The paper doesn't test whether prices recover afterwards.** That step is this thesis's own. #3960 asks for the review.
- **Kang, Rouwenhorst and Tang (2020)**, for the general idea that whoever takes the other side of impatient speculators is paid. `silver-hedgers-weekly-trades`, `commodity-hedgers-weekly-trades` and `metals-weekly-reversal-speculators` tested it on one week's trades, and all three were rejected. They traded much of the book each week. This rule differs in two ways: it asks for a rise in the VIX as the reason for the selling, and it reads a quarter, not a week.

`cyclical-commodities-vix-calm` tested the opposite use of the same paper: hold commodities only while the VIX is calm. It was rejected, and it was out of the market while commodities recovered in 2020. The author has read that result, so this thesis isn't blind to those months.

## What the dependency graph says

`registry/graphs/suggested-edges.json` lists no edge into the eight futures. Of the eight, `CL` and `ZC` have a ticker report. `CL`'s report puts its mean daily return at −0.37% in the most stressed of four market conditions, which are fitted on the VIX and the yield curve. That speaks against the thesis, though it is the return during the stress and not after it. The thesis uses no edge.

## The exact rule

- **Universe:** the eight physical commodity futures with a CFTC disaggregated report: `CL`, `GC`, `HG`, `LE`, `SI`, `ZC`, `ZS` and `ZW`.
- **Funds sold:** managed money's net position over open interest, in the newest released report, is below its value 13 reports before.
- **The VIX rose:** FRED's `VIXCLS`, as known then, is above its value 63 daily values before. That is the same quarter.
- **Position:** each future for which both hold is held long, in equal shares, with at most a quarter of the book in each. The rest is in three-month bills.
- **Rebalance:** weekly.
- **Benchmark:** the eight futures held in equal parts.
- The quarter comes from the source's thirteen weeks. No value was tuned, and no other was tried.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of the eight futures held, with each future held about a quarter of the time.

Refuted if the net Sharpe ratio is not above that of the eight futures held, or if the net return is not above that of bills. The mechanism is also refuted if the return in the weeks held is no better than in random spells of the same length.

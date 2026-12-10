## Thesis

**The claim.** Among five US-listed commodity funds (GLD, SLV, DBA, DBB, DBE), the funds that rose over the last 12 months skipping the newest month, and rose in many small steps, keep rising. A long-only book that holds the two smoothest such winners, checked each day, beats 1/N of the five funds.

**The mechanism.** Da, Gurun and Warachka (2014) propose the "frog in the pan" hypothesis: investors notice a few large moves more than many small ones. When a gain arrives as many small daily gains, the price under-reacts to it, and the under-reaction corrects slowly over the next months. When the same gain arrives in a few jumps, investors notice it, and the price does not continue. The losers are the investors who sell a winner too early because they did not notice its slow, steady rise. Commodity funds can have the same effect. A slow change in supply or demand, such as a drought that grows over a season or a steady rise in industrial demand, moves futures prices in small daily steps. A shock, such as an OPEC decision, moves them in one jump.

**The sources.** Da, Z., Gurun, U. G. and Warachka, M. (2014), "Frog in the Pan: Continuous Information and Momentum", *Review of Financial Studies* 27(7), 2171–2218, doi:10.1093/rfs/hhu003. Read from the authors' PDF on 2026-12-10. Its US stock sample "ends in 2007". Its RFS Advance Access was "published February 5, 2014". So the backtest splits at 2007-12-31. The paper defines information discreteness as ID = sgn(PRET) × [%neg − %pos], where PRET is the return "over the past twelve months after skipping the most recent month", and %pos and %neg are the shares of days in that formation period with positive and negative returns. Its momentum decreases "from 5.94% for stocks with continuous information during their formation period to –2.07% for stocks with discrete information". Gray and Vogel (2016), `docs/literature/quantitative-momentum.md`, use the same measure to keep the smoother half of momentum winners. The paper tests stocks. The move to commodity funds is this unit's own assumption, not the paper's finding. Crossref lists no retraction or correction for the DOI.

**Related units.** On the same five funds, `commodities-etf-momentum` holds the top two of the 252-day return, monthly, and was rejected. `time-series-momentum-long-commodities` holds each fund with a positive 252-day return, monthly, and was rejected. `commodity-etf-trend-filter` was also rejected. This unit keeps the winners' gate and changes only which winners it holds: the smoothest, not the largest gain.

**What the dependency graph says.** No report in `docs/tickers/` covers these five funds, and the graph's edges are on the Modal Volume, not in this checkout. The rule uses no edge.

**The exact rule.** At each day's decision, for each fund:

- PRET is the return of its close from `formation` + `skip` = 252 weekday bars ago to `skip` = 21 weekday bars ago.
- Smoothness is %pos − %neg: the share of the 231 one-bar returns in that window above `zero`, less the share below `zero`. For a winner, this is −ID.
- Only a fund with PRET above `zero` can be held.
- Hold the `holdings` = 2 winners with the highest smoothness, in equal shares, each capped at `half` = 0.5. When only one fund is a winner, half the book is in bills. When none is, all of it is.

The benchmark is 1/N of the five funds held long.

**The result expected.** A Sharpe ratio above the benchmark's over the full sample, and a positive mean excess over the benchmark after 2007-12-31. It should also beat `commodities-etf-momentum`, which holds the largest gains in place of the smoothest.

**What refutes it.** A mean excess over the benchmark at or below 0 after costs, over the full sample or after 2007-12-31.

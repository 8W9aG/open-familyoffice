# The calmest third of the S&P 100

Draw `draw-0102144143`: an explore draw for a monthly strategy in the equities market. This thesis is committed before any test.

## The claim

The S&P 100 members whose daily returns varied least over the last three years earn a higher return for their risk than all members held in equal shares, after costs. They need not earn a higher return.

## The mechanism

- **Benchmarks.** A fund manager who is judged against an index, and who can't borrow, gains nothing from a calm stock: it adds tracking error and no return above the index. So managers leave calm stocks too cheap for their risk (Baker, Bradley and Wurgler, 2011).
- **Limits on borrowing.** An investor who wants more return and can't borrow buys riskier stocks instead, which makes those too dear.
- **Lottery demand.** Some buyers pay too much for a stock that may jump.

The losers are the holders of volatile stocks, who accept a lower return for each unit of risk.

Three things could remove the edge here. The source's data ends in 2006, and low-volatility funds have drawn much money since 2011. Calm stocks are often utilities, staples and health care, so they lose when bond yields jump, as in 2022. And the most volatile members of this index since 2009 include the large technology companies, which led the market.

## The sources

- **Main source:** Blitz and van Vliet (2007), *The Volatility Effect*, `docs/literature/the-volatility-effect.md`. It sorts stocks each month on their volatility over the last three years. Its data runs from 1986 to 2006, and it was published in fall 2007. So the whole test here is after the source. The review read the abstract and summaries, not the full paper.
- Baker, Bradley and Wurgler (2011), `docs/literature/benchmarks-limits-to-arbitrage-low-vol.md`, for the mechanism.
- Blitz, van Vliet and Baltussen (2020), `docs/literature/volatility-effect-revisited.md`. It says that the effect lasts, and that a narrow, rigid low-volatility index can become crowded.

No strategy in the registry ranks the S&P 100 on volatility. The `splv-*` strategies hold the fund `SPLV`, and the ranks on volatility here are on commodities and coins.

## What the dependency graph says

The rule ranks the members on their own past prices. It uses no edge of the graph, and the draw suggested none. I didn't read the 157 members' reports, so I don't say whether an edge agrees with the thesis.

## The exact rule

- **Universe:** the `sp100` basket. A ticker can be held only while it is a member of the index as known then.
- **Score:** 1 over the volatility of the daily price returns of the last 756 bars, about three years. A member with a shorter history has no score.
- **Holding:** the 33 highest scores, about a third of the index, long, in equal shares. The rule acts at the start of each month.
- **Parameters:** `window: 756`, from the source, and `holdings: 33`. The source holds a tenth, which here would be ten stocks. A third keeps the risk of one company small, and `share-count-shrink-sp100` uses the same number. Both are fixed before the test, and no other value will be tried in this PR.
- **Benchmarks:** the harness's own, buy and hold and 1/N of the universe.

## The result expected, and what refutes it

I expect a Sharpe ratio above that of 1/N, with a lower volatility, a smaller drawdown and a return a year that is equal or a little lower. Few members change place in a three-year ranking each month, so costs should be small. The verdict also asks for more return than the benchmark after costs and tax, and a calm book held without leverage may fail that check even if the claim holds.

The thesis is refuted if either of these is true:

- The Sharpe ratio, net of costs, is at or below that of 1/N.
- The volatility isn't below that of 1/N, so the past doesn't rank future risk.

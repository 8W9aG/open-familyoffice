# The drawn commodity rules under inverse-volatility weights, weekly

Draw `draw-1223021857`: an explore draw for a weekly portfolio in the commodities market. This thesis was written before any test.

The draw suggested `commodity-momentum`, `commodity-open-interest-growth`, `crypto-absolute-momentum-quarterly`, `gold-after-five-year-yield-falls`, `gold-dollar-trend` and `kalshi-macro-favourites`, with `inverse_volatility` weighting. The weighting is the draw's own.

## The members

The rule that chooses the members does not read their results: every suggested strategy that trades commodities and does not act more often than weekly. They are:

- `gold-dollar-trend` (weekly): holds `GLD` while the broad dollar index is below its 126-day mean, and bills otherwise.
- `commodity-momentum` (quarterly): holds the best of `CL`, `GC`, `HG` and `SI` by 252-day return long, and the worst short, in equal halves.
- `commodity-open-interest-growth` (quarterly): holds `DBA`, `DBE`, `DBB` and `SLV` in equal shares while the open interest of eight commodity futures grows faster than its five-year mean, and bills otherwise.

`gold-after-five-year-yield-falls` acts daily, so it would make the portfolio daily. The other two suggestions trade crypto and Kalshi contracts, which are other markets. No portfolio holds any of the three members.

Each member's own backtest is rejected, and its result was known when this thesis was written: a Sharpe ratio over bills of +0.26, −0.49 and +0.36, in the order above.

## The claim

With weights in inverse proportion to each member's volatility, the three rules give a portfolio whose Sharpe ratio over cash is higher than that of each member alone in the same run.

## The mechanism

- **Three signals from three kinds of data.** The dollar's trend, the rank of past commodity returns and the growth of futures open interest come from different series. So the members should gain and lose at different times.
- **A long and short member offsets a part of the long ones.** `commodity-momentum` is short one commodity at all times. When all commodities fall, its short half can gain while the two long rules lose.
- **Equal risk keeps the wildest member small.** Crude oil makes `commodity-momentum` more volatile than the gold rule. Inverse volatility gives it less capital than equal weights would.

Who loses: hedgers who pay to sell forward, and holders of gold and commodities who stay in while the dollar rises or open interest shrinks. The portfolio adds no edge of its own. It can only spread the risk of its members' edges.

**The weak point.** The weighting gives capital only to members that hold something. When both gates are off, `commodity-momentum` gets all of the capital, because it is always in the market. It is the member with the negative Sharpe ratio. So the portfolio is never in bills, and it gives the most capital to its worst member when the other two see no reason to hold commodities.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`: inverse volatility is the equal-risk-contribution portfolio when the correlations are equal.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do no better than equal ones out of sample. So a rule that estimates only volatilities is the cautious choice.
- The members' sources, as each member's spec gives them: Capie, Mills and Wood (2005) (#1126), Miffre and Rallis (2007) (#1071) and Hong and Yogo (2012) (#1792).

No source tests this combination, so the spec has no `source`, and there is no `after the source` split.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md` and of `docs/tickers/CL.md` reports no usable edge into either ticker in the latest build. The other tickers have no research report. The portfolio uses no graph edge.

## The exact rule

- **Members:** the three strategies above, each with the parameters of its registered spec.
- **Weighting:** `inverse_volatility`, with `window: 252`. At each decision, a member's volatility is that of the positions it holds now, over the last 252 daily bars. A member in bills has weight 0, and the others share its capital. No other window is run.
- **Horizon:** weekly, the finest horizon of the members. Each quarterly member keeps its positions between its own decisions, and the weights are set again each week.
- **Costs and defaults:** the harness's defaults for venue, tax regime and three-month Treasury bills (`DTB3`). Orders are netted across members before costs.

## The result expected, and what refutes it

Expected: the claim does not hold. I expect these four things:

1. The portfolio's Sharpe ratio over cash is between −0.2 and +0.3, below that of `commodity-open-interest-growth`.
2. `commodity-momentum` has the largest mean weight, because it is the only member that is always in the market.
3. The mean pairwise correlation of the members' daily returns is below +0.3.
4. The verdict is `rejected`.

The claim is refuted if the portfolio's Sharpe ratio over cash is not above that of every member alone in the same run. The rule will not change after the test, whatever the result.

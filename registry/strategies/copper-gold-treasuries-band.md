# Ten-year Treasury futures on large moves of the copper-to-gold ratio

Draw `draw-1204090203`: a revise draw for a weekly strategy in the futures market, revising `copper-gold-treasuries`. This thesis was written before any test.

## The claim

The ratio of copper to gold carries news about Treasury yields only when it moves a lot. `copper-gold-treasuries` held the 10-year Treasury note future (ZN) long or short every week on the sign of the ratio's 13-week change, so a small move flipped the whole book. Its costs were 61% of capital over 26 years, and it had no edge after 2013. This revision holds ZN only when the 13-week change is large against its own past year: long when gold has beaten copper by more than one standard deviation above the year's mean, short when copper has beaten gold by more than one below it, and in cash between. Rebalance weekly.

## The mechanism

A large fall in the copper-to-gold ratio says that metals traders have sharply cut their growth expectations. If bond traders take longer to price that, yields fall in the following weeks and ZN rises. A large rise says the opposite. The ones who lose are holders who price bonds on lagging monthly or quarterly macro data. A small move of the ratio is mostly noise from either metal's own supply news, such as a mine strike or central-bank gold buying, and it says little about growth. Trading on it pays the spread for no information. So a band should keep most of the parent's signal and drop most of its costs.

The risk is the same as the parent's: the two markets may price the news in the same week, so that the past 13 weeks hold no information about the next. A band can't fix that. It can only make a weak signal cheaper to trade.

## The sources

- The parent, `copper-gold-treasuries`, and its write-up: the net Sharpe ratio was above ZN's, its costs were 56% of its gross Sharpe ratio, and all of its return came before 2013.
- The copper-to-gold ratio as a guide to the 10-year yield is a practitioner rule of thumb, often credited to DoubleLine's Jeffrey Gundlach. No source states a sample end or a publication date, so the spec sets none.
- A no-trade band around a noisy signal to cut costs is a standard device in the literature on trading with costs (for example Gârleanu and Pedersen, "Dynamic Trading with Predictable Returns and Transaction Costs", Journal of Finance, 2013). This rule uses the plain band, not their model.

## The exact rule

- Ticker traded: ZN, Yahoo's continuous front-month series, not back-adjusted (#464).
- Signal tickers: GC and HG, read with `ticker()`. A `when` true only on ZN keeps them out of the book (#1411).
- Horizon: weekly, on daily bars.
- Signal: `return(ratio(ticker(GC), ticker(HG)), 63)`, the 13-week change of gold over copper, as in the parent.
- Score: `zscore` of that signal over its last 252 daily bars, about one year.
- When: ZN only, and the score is at least +1 or at most −1.
- Sizing: `side: sign`, the whole book long ZN when the score is above +1 and short when it is below −1. In the band, the book is in cash.
- Benchmark: ZN bought and held.
- Parameters: `lookback: 63`, `window: 252`, `band: 1`. These are set before the test and are not tuned. The family has two trials with this one.

## The result expected, and what refutes it

Expected: costs well under the parent's 61% of capital, a net Sharpe ratio above the parent's and above ZN held's, and a net Sharpe ratio above 0 in the years after 2013.

Refuted if the net Sharpe ratio is at or below ZN held's, or the deflated Sharpe ratio is below the harness's level, or the years after 2013 still show no edge.

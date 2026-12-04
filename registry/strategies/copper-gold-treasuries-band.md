# Ten-year Treasury futures on large moves of the copper-to-gold ratio

Draw `draw-1204090203`: a revise draw for a weekly strategy in the futures market, revising `copper-gold-treasuries`. This thesis was written before any test.

## In brief

- **Claim:** The copper-to-gold ratio forecasts Treasury yields only after a large move, so trading only on large moves keeps the signal and drops the costs.
- **Rule:** Each week, hold ZN long when gold's 13-week gain over copper is more than one standard deviation above its one-year mean, short when it is more than one below, and cash between.
- **Result:** Sharpe +0.07 against ZN's -0.35 from 2001 to 2026, with a drawdown of 11% against 28%; rejected.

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

## The result

Rejected. Run on 2001-12-11 to 2026-12-03, 6,291 daily periods, rebalanced weekly. The numbers are from `backtests/copper-gold-treasuries-band.json`.

| Metric | Strategy, net | ZN bought and held | The parent, net |
| --- | --- | --- | --- |
| A year | +2.0% | -0.5% | +1.6% |
| Volatility | 3.5% | 6.1% | 6.1% |
| Sharpe ratio | +0.07 | -0.35 | -0.01 |
| Max drawdown | -10.9% | -28.2% | -23.9% |
| Costs, of capital | 24% | | 61% |
| Time in market | 36% | | 100% |

- The deflated Sharpe ratio is 0.578, under the level of 0.95, over the family's 2 trials. StepM does not reject zero alpha. The mean excess over ZN held, after costs, is above 0, but only because ZN held lost money.
- The band did what it was meant to do on costs. Costs fell from 61% to 24% of capital, and from 56% to 28% of the Sharpe ratio before costs, within Carver's limit of a third. The drawdown fell from 24% to 11%.
- It did not find an edge. Its return a year over bills is +0.4% from 2001-12-11 to 2013-10-10 (Sharpe +0.10), and +0.1% from 2013-10-11 to 2026-12-03 (Sharpe +0.02). Most of its +2.0% a year is the bill rate on the 64% of the time it is in cash. The parent's edge before 2013 is not in the large moves: the band kept the parent's costs low and its signal weak.
- Its daily returns have a beta of 0.01 to ZN, so it is not a disguised bond position.
- Its best years were 2008 (+10%), 2007 and 2016. 2008 alone is about half of its total return over bills.

The thesis is refuted. The net Sharpe ratio is above ZN held's, but the deflated Sharpe ratio is far below the level, and the years after 2013 show no edge. Large moves of the copper-to-gold ratio do not forecast next week's ZN return here, any more than small moves did. The family has now tried the sign and the band. The next revision should change the signal, not how it is traded: for example the ratio's level against its long-run mean, or the change of yields itself, rather than the metals' recent change.

## What it had to do without

- ZN, GC and HG are Yahoo's unadjusted front-month series, so each roll is a jump in the returns and in the signal that no one could trade (#464). A back-adjusted series could change the result in either direction.
- GC and HG are listed as tickers only so that the rule can read them. #1411 asks for a field for tickers that a rule reads but never trades.
- The band of one standard deviation and the one-year window were set before the test and not tuned. Another band is another trial.

## Literature

Gârleanu and Pedersen (2013) is cited only for the idea of a no-trade band, and the rule does not use their model. It is already in the review, `docs/literature/dynamic-trading-transaction-costs.md`. #1640 asks for a no-trade band in sizing, which would let a rule like this one hold a position in the band in place of going to cash. No literature issue was opened: the rule of thumb has no paper to review.

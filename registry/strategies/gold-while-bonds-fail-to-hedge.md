# Gold while Treasuries fail to hedge stocks

Draw `draw-0101083806`: an explore draw for a daily strategy in the commodities market. The draw first gave futures options, and drew again because no registered dataset prices them. It suggested AAAU, DBA, DBE, USO and DBB, with Yahoo Finance prices. This thesis was written before any test.

## The claim

Hold GLD only while the daily returns of SPY and TLT have moved together over the last 63 trading days, and hold bills otherwise. A positive correlation means that Treasuries don't hedge stocks. Investors who want a hedge must then look elsewhere, and gold is the largest other one. The rule should earn a higher Sharpe ratio than GLD bought and held, with a smaller drawdown.

## The mechanism

Most balanced portfolios hold Treasuries to offset a fall in stocks. That works while growth news moves yields. When inflation, policy or fiscal news moves them, stocks and bonds fall together, and the hedge is gone. Gold has no issuer and no coupon, and it has had almost no correlation with stocks. So some of the money that hedges should move from Treasuries to gold. Large funds change their weights slowly, through committees and yearly reviews, so the buying should last for months after the correlation changes sign.

The traders who lose to the rule are the slow ones. They keep a fixed share of bonds, and buy gold only after its price has risen.

There are two reasons for doubt:

- **Real yields.** News that lifts real yields makes the correlation positive, and it also hurts gold, as in 2022. The rule then holds gold at a bad time.
- **The price may already show it.** Anyone can measure the correlation, so gold may jump at once and leave nothing for the rule.

## The sources

- **De Pessemier (2025)**, "You asked, we answered: Gold's optimal portfolio weight in a higher correlated environment?", [World Gold Council](https://www.gold.org/goldhub/gold-focus/2025/05/you-asked-we-answered-golds-optimal-portfolio-weight-higher-correlated), published on 23 May 2025. Its monthly data run from 31 January 1973 to 30 April 2025. It finds that when stocks and bonds move together, "a larger allocation to gold is required to retain the initial level of portfolio risk."
- **That is a claim about weight, not return.** The article says nothing on what gold earns in each state. The step from a larger weight to a higher return is this thesis's own. The publisher is the gold industry's trade body, which gains when people buy gold.
- [Campbell, Sunderam and Viceira](../../docs/literature/campbell-sunderam-viceira-bonds.md) show that the covariance of Treasuries with stocks changes sign over time. They test no trading rule.
- [Baur and Lucey (2010)](../../docs/literature/gold-hedge-or-safe-haven.md) find that gold hedges stocks on average.

**Hindsight.** Gold rose 26.7% in 2024 and 63.7% in 2025 (`docs/tickers/GLD.md`, `data_through` 2026-12-10). `ief-stock-bond-hedge` reported that its one-year correlation was positive from late 2022 to mid-2025. I had read both before I wrote this. So part of the good result, if there is one, was known in advance. The result before 2022 is the fairer test.

## What the dependency graph says

The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4), and the draw suggested none. This thesis uses no edge.

## The exact rule

- **Ticker:** GLD. The rule reads SPY and TLT and never trades them. The benchmark is GLD bought and held.
- **When it acts:** each trading day, at the close.
- **Signal:** the grammar has no correlation operator. The volatility of SPY × TLT is larger than that of SPY ÷ TLT when the covariance of their daily changes is above zero. SPY × TLT is written as `ratio(SPY, ratio(1, TLT))`, as in `ief-stock-bond-hedge`.
- **Position:** all of the book in GLD while the signal holds, and bills otherwise.
- **Window:** 63 trading days, about a quarter. `ief-stock-bond-hedge` used 252 and turned about a year late. `vnq-tlt-while-treasuries-hedge` used 63. I chose it before the test and try no other value.

This is the first trial of a new family.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above GLD's own from 2005 to 2026, and a smaller largest fall. The rule should miss most of gold's fall from 2011 to 2015, when Treasuries mostly hedged stocks. It should also miss much of the rise from 2008 to 2011, and that is the main risk to it.

Refuted if any of these holds:

- The net Sharpe ratio is not above that of GLD bought and held.
- The largest fall is not smaller.
- GLD's mean daily return while the signal holds is not above its mean on the other days.
- The harness's verdict is `rejected`.

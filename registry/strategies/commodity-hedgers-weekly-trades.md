## The claim

Across the eight physical commodity futures that the CFTC's legacy Commitments of Traders report covers in this repo (CL, GC, HG, LE, SI, ZC, ZS, ZW), the futures that the commercial hedgers bought most, on net, in the latest report's week earn more in the next week than the futures that they sold most. So each week, hold the two futures with the largest net buying by the hedgers long and the two with the largest net selling short. The book earns more than bills.

This is a revision of silver-hedgers-weekly-trades, trial 2 of its family. That unit read one market by the sign of its signal and was rejected. Its write-up named the cross-section as the first thing it did without: the paper's spread is across markets, and a rule on one market reads mostly noise and pays a change of side about 21 times a year. This unit sorts across markets, as the paper does, and is long and short at all times, so the common direction of commodities cancels.

## The mechanism

This is the short-term premium of Kang, Rouwenhorst and Tang. Over a week, most position changes come from impatient speculators who want to trade now, and the commercial hedgers take the other side. Speculators who demand immediacy pay for it: the price overshoots in the direction of their trade and reverts in the weeks after. A trader on the hedgers' side earns the reversion. The ones who lose are the speculators who push the price to trade at once. In a cross-section, the reversion in one market is measured against the others, so a move of all commodities together, which a one-market rule must bet on, does not enter the spread.

## The sources

- Kang, Rouwenhorst and Tang (2020), "A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets", *Journal of Finance* 75(1), pp. 377–417. The silver-hedgers-weekly-trades write-up read the working paper of 4 December 2016, whose data "covers 26 commodities that are traded on four North American exchanges (NYMEX, NYBOT, CBOT, and CME) from 1994/01/02 to 2014/11/01". So the sample end is 2014-11-01, and the spec gives the publication as the year 2020.
  - The signal is the net trading measure Q: the change in the commercials' net long position from the report before to the latest report, over the open interest of the report before.
  - In their quintile sorts, the commodities that the hedgers bought most beat those that they sold most by 0.30% in days 5–10 after the Tuesday measurement (t = 3.62), which is after the report's release, and by 0.15% in days 11–20 (t = 1.23).
- Issue #1107 is the open literature issue for this paper.

## The exact rule

- Tickers: CL, GC, HG, LE, SI, ZC, ZS, ZW, the continuous front-month futures that commodity-hedging-pressure trades.
- Signal: each future's own legacy COT report, read with `cot(legacy, ...)` only from its release. Q is the change of `comm_net` from the report before (`lag` of `week: 1` report) to the latest report, over the `open_interest` of the report before.
- Horizon: weekly. The rule acts once a week and holds to the next rebalance. A report comes out on Friday after the close, so the rule acts on prices after the release, the paper's days 5–10 and later.
- Sizing: `side: long_short`, `top: legs` with `legs: 2`: the two futures with the largest Q long, the two with the smallest short, in equal weights.
- Benchmark: cash, three-month Treasury bills, as for commodity-hedging-pressure.

## The result expected, and what refutes it

Expected: a small positive spread, a net return above bills and a net Sharpe ratio above 0, from the reversion in the weeks after the speculators' trades. Eight markets are fewer than the paper's 26, and two legs of two are wider than quintiles, so the spread carries more noise than the paper's.

Refuted if the net return is at or below bills' return, or if the deflated Sharpe ratio, counted over both trials of the family, is below the harness's level. The `after the source` check reads the span after 1 November 2014.

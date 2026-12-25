## In brief

- **Claim:** Commodity futures that the commercial hedgers bought most in a week earn more in the next week than those they sold most.
- **Rule:** Each week, hold the two of eight COT futures with the largest rise in the hedgers' net long position, over open interest, long and the two with the largest fall short.
- **Result:** Return -42.3% a year against bills' +1.9% from 2000 to 2026, Sharpe -3.75, with a drawdown of 100%; rejected.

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

## The result

The harness ran the spec from 18 July 2000 to 9 December 2026, 6,653 daily bars, rebalanced once a week (`backtests/commodity-hedgers-weekly-trades.json`), and reran the family's other member, silver-hedgers-weekly-trades, whose verdict stays rejected. Two trials in the family.

| | The rule, net | Bills |
| --- | --- | --- |
| Return a year | -42.1% | +1.9% |
| Sharpe ratio | -3.48 | |
| Volatility | 15.9% | 0.2% |
| Max drawdown | -100.0% | 0.0% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.000 against the level of 0.95, over two trials. StepM doesn't reject a zero alpha. The mean excess over bills after costs is -0.22% a day. The book is 99% invested, long and short, with a market beta of -0.01. Its turnover is 0.25 of capital a day, about 64 times a year, because the eight scores change rank most weeks.

**Before costs.** The harness's `trading speed` check says the return before costs isn't positive. An independent check outside the harness, on the same cached data, holds the same legs from each Tuesday with the latest released report. It gives +0.9% a year before costs, a Sharpe ratio of +0.04, and a turnover of 0.26 a day, close to the harness's. Almost all of that gain is from two days: on 20 and 21 April 2020, Yahoo's continuous CL went below zero at the May contract's expiry and the book was short CL. When each daily move is cut at ±15%, the gain becomes -2.3% a year, with a Sharpe ratio of -0.17. So the spread before costs is about zero or less, below bills. The costs are about 0.6% of each unit traded, from the daily-range (CHL) estimate of the futures' spreads (`open_familyoffice/costs/spreads.py`). That is far above the quoted spread of a front-month CL or GC future. Issue #1659 records the same estimator overstating futures' spreads on hourly bars. A correct spread would cut the loss a lot, but it would not make the spread before costs beat bills.

**After the source.** The `after the source` check splits at the sample end, 1 November 2014. Before it, over 3,607 bars, the net Sharpe ratio is -2.06. After it, over 3,046 bars, it is -4.63. Before costs, the independent check gives -5.3% a year (Sharpe -0.40) before the split. After the split it gives +8.2% a year (Sharpe +0.29) with the CL days of April 2020, and +1.1% a year (Sharpe +0.08) without them. So the edge didn't hold inside the paper's sample, and after the sample it is no better than noise.

**Did the thesis hold?** No. A sort across eight markets, as the silver write-up asked for, didn't find the reversion. Inside the paper's sample, the futures that the hedgers bought most did worse in the next weeks than those that they sold most. That is the opposite sign to the paper's. Eight markets and legs of two are a far noisier sort than quintiles of 26 markets, and the paper's largest spread is in days 1–4, before the release, which no rule can trade.

## What it did without

- The paper's cross-section. The repo has COT reports for eight physical commodities, not 26, so each leg is two markets, and one market's move decides much of a week.
- The days before the release. The paper's largest spread is in the days between the Tuesday measurement and the Friday release.
- Roll-adjusted futures. Yahoo's continuous front months jump at each roll (#464), and CL's went below zero in April 2020. Those jumps move this book's gross return more than the signal does.
- Quoted futures spreads. The harness estimates each future's spread from its daily range, the estimator that issue #1659 shows overstates futures' spreads on hourly bars. At 64 times a year, that estimate takes about 40% a year.
- The published version. As for silver-hedgers-weekly-trades, the working paper of 4 December 2016 was read in place of the 2020 article.

## Literature

- Issue #1107: Kang, Rouwenhorst and Tang (2020), already open. No new issue.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −3.74 to −3.75, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.

# S&P 100 stocks whose insiders were net buyers

Draw `draw-1202001208`: an explore draw for a weekly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** Stocks that insiders net bought beat their peers over the next months.
- **Rule:** Each week, hold in equal shares the S&P 100 members with net insider buying over 126 days, else bills.
- **Result:** Sharpe +0.42 against buy-and-hold's +1.00 from 2008 to 2026, with a drawdown of 43% against 36%; rejected.

## The claim

Insiders know their own company. When a company's officers and directors buy more of its shares on the open market than they sell, the stock does better than its peers over the next months. So each week, hold in equal shares the S&P 100 members whose insiders bought more shares than they sold over the last 126 trading days (about 6 months). Hold bills when none qualify. This beats an equal-weighted book of the same universe.

## The mechanism

Insiders sell for many reasons, such as diversification, taxes and planned sales, but they buy for one: they think the shares are cheap. So net buying carries information that net selling doesn't. The market takes time to price a Form 4, because most investors don't read them. The ones who lose to the rule are the sellers to insiders, and the investors who ignore the filings.

## The sources

- Lakonishok, J. and Lee, I. (2001). Are insider trades informative? *The Review of Financial Studies* 14(1), 79–111. #910 holds its review, not yet written. Only its indexed summary was read: net purchases predict returns, mostly in small companies, and sales predict little.
- Cohen, Malloy and Pomorski (2012), #911: routine trades carry no information, and opportunistic trades do. The `sec-insiders` dataset holds daily sums, so this rule can't separate them.
- The `sec-insiders` dataset (`registry/datasets/sec-insiders.yaml`): Form 4 open-market purchases (code P) and sales (code S) from 2006, each known from the day after its filing.

## The exact rule

- Universe: graham-defensive's 140 tickers, the S&P 100 of 2026-11-29 and the 39 former members still trading. A stock is held only while `member(sp100)` is 1 as known then.
- Horizon: weekly.
- Signal: `sum(insider(buys), window) > sum(insider(sells), window)`, in shares, with `window: 126` daily bars.
- Sizing: equal shares of the stocks that qualify, long only. With none, bills.
- Benchmark: the default, 1/N of the universe.

## The result expected, and what refutes it

Expected: a small positive excess over 1/N, with a Sharpe ratio a little above it. Lakonishok and Lee found the effect mostly in small companies, and these are the largest in the US, so the edge may be thin.

Refuted if the mean excess over 1/N after costs and tax is at or below zero, or the deflated Sharpe ratio is below the harness's level. Insiders of large companies rarely buy, so the book may hold few stocks, or none, for long spells. That too would count against the rule as a strategy.

## The result

**Note, 2026-12-25 (#4329): rerun after a data fix, still rejected.** Before the merger of 2009-11-03, `MRK` read the insiders' trades of Schering-Plough, whose CIK the merged company kept. It now reads Old Merck's. At the same date, the Sharpe ratio is +0.422, against +0.427. The return a year is 8.72%, against 8.84%. The DSR is 0.910, against 0.915.

**Note, 2026-12-23 (#3904): rerun after a data fix, still rejected.** `sec-insiders` counted some trades twice. On the corrected sums, at the same date, the rule earns 8.9% a year at a Sharpe ratio of +0.43, as before the fix. The drawdown is 42.1%, against 42.9%. The DSR is 0.917 over 3 trials, against 0.918. The notes and numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 35.9% of the starting capital, against 131.3% before. The Sharpe ratio is +0.42, against +0.34, and the return a year is 9.2%, against 7.1%. Buy-and-hold has a Sharpe ratio of +0.87. The DSR is 0.926 over 2 trials, against 0.861. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `scripts/backtest.py insider-net-buyers`, on Yahoo's daily prices and the SEC's Form 4 data sets, with idle cash at the three-month bill rate and UK tax. The span is 1962-01-03 to 2026-12-01 (16,337 periods), because the prices start then. Form 4 data start in 2006, so the rule holds nothing before 2006, and it is in bills there.

**The first run held nothing.** The SEC's quarterly files before 2023 have no 10b5-1 column, so every Form 4 pull failed, and the backtest ran on with no insider data. #1159 fixed the fetcher, and now stops a backtest when a series its rule reads fails to pull. That run gave no result about insiders.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** Decision rule version 6 takes the PSR, the DSR and the trials' Sharpe variance over the excess over the bills, not over the raw returns. The bill rate alone no longer counts as skill. The rerun (`backtests/insider-net-buyers.json`) has a DSR of 0.927, against 0.956 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.966 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%.

| Metric | Strategy, net | Buy and hold |
| --- | --- | --- |
| Total | +290.8% | +177,580.5% |
| A year | +2.1% | +12.2% |
| Volatility | 13.0% | 17.0% |
| Sharpe ratio | +0.23 | +0.76 |
| Max drawdown | −43.7% | −55.7% |

Mean gross exposure was 27.7%, and costs took 43% of the Sharpe ratio before costs, over Carver's limit of a third.

**The check "excess after costs and tax" passes, but its number is wrong.** It reports a mean excess of +0.009154 a period. Before tax, the strategy's mean return is +0.000117 a period and buy-and-hold's is +0.000515, so the strategy trails. The harness divides the benchmark's lifetime tax, millions on a book that grew to about $178M, by the starting capital of $100,000 (#1170). The verdict doesn't rest on this check here, because StepM fails, so it can't be a paper trade.

**The thesis did not hold.** It expected a small positive excess over the universe, and named an excess at or below zero as a refutation. Before tax, the excess is negative. The strategy's Sharpe ratio is positive and its DSR passes, so the net buyers did earn more than bills. But over the 20 years with data they didn't beat holding the whole universe. The mean exposure of 28% over the whole span is about 86% over the 5,261 periods from 2006. Insiders of large companies were net buyers often enough to keep the book almost fully invested, so it held much of the universe, less some of its best performers.

## What it did without

- **Small companies.** Lakonishok and Lee found the effect mostly in small companies. These are the largest in the US.
- **Routine and opportunistic trades.** The dataset holds daily sums, so routine trades, which carry no information, can't be dropped (#911).
- **A survivor-free universe.** The universe is today's S&P 100 and 39 former members still trading. Members that failed or were taken over are missing.
- **Data before 2006.** The SEC's data sets start in 2006.

## Literature issues opened

- None new. #910 (Lakonishok & Lee 2001) and #911 (Cohen, Malloy & Pomorski 2012) already hold the reviews.
- Issue #1159, not literature: the Form 4 fetcher fix, merged.
- Issue #1170, not literature: the after-tax excess check's tax term.

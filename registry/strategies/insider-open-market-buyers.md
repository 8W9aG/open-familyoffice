# S&P 100 stocks with any insider open-market purchase

Draw `draw-1204165111`: a revise draw for a weekly strategy in the equities market. It revises `insider-net-buyers`, as a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** Stocks whose insiders bought on the open market beat their peers, whatever the insiders sold.
- **Rule:** Each week, hold in equal shares the S&P 100 members with any insider purchase over 126 days, else bills.
- **Result:** Sharpe +0.69 against buy-and-hold's +1.00 from 2008 to 2026, with a drawdown of 40% against 36%; candidate.

## The claim

When an insider of a large company buys its shares on the open market, the stock does better than its peers over the next months, whatever the insiders sold. So each week, hold in equal shares the S&P 100 members (as known then) whose insiders made any open-market purchase in the last 126 trading days. Hold bills when none qualify. This beats an equal-weighted book of the same universe.

## What failed in the unit it revises

`insider-net-buyers` held a stock only when its insiders bought more shares than they sold over 126 days. Its Sharpe ratio was +0.34 against the equal-weight book's +0.88, and it was rejected. The executives of S&P 100 companies sell shares all the time, from grants and from 10b5-1 plans. So a net count of shares mostly measures routine sales, and a purchase counts only where sales happen to be small. Lakonishok and Lee found that the information is in the purchases and that sales predict nothing. The net rule mixed that noise into the signal. This revision drops the sales and reads the purchases only.

## The mechanism

Insiders sell for many reasons, such as diversification, taxes and planned sales, but they buy for one: they think the shares are cheap. An open-market purchase by an insider of a mega-cap is rare, and it costs the insider their own cash. The market takes time to price a Form 4, because most investors don't read them. The ones who lose to the rule are the sellers to insiders, and the investors who ignore the filings.

## The sources

- Lakonishok, J. and Lee, I. (2001). Are insider trades informative? *The Review of Financial Studies* 14(1), 79–111. Its sample is the NYSE, AMEX and Nasdaq companies of 1975–1995, so its sample end is 1995. It was published in January 2001. Its abstract, as read: "informativeness of insiders' activities is coming from purchases", and "insider selling appears to have no predictive ability". #910 holds its review, not yet written.
- Cohen, Malloy and Pomorski (2012), #911: routine trades carry no information. Routine trades are mostly sales, which this rule drops. The dataset holds daily sums, so routine purchases still can't be dropped.
- The `sec-insiders` dataset: Form 4 open-market purchases (code P) from 2006, each known from the day after its filing.

## The exact rule

- Universe: the same 140 tickers as `insider-net-buyers`. A stock is held only while `member(sp100)` is 1 as known then.
- Horizon: weekly.
- Signal: `sum(insider(buys), window) > zero`, in shares, with `window: 126` daily bars and `zero: 0`.
- Sizing: equal shares of the stocks that qualify, long only. With none, bills.
- Benchmark: the default, 1/N of the universe.
- Family: `insider-net-buyers`.

## The result expected, and what refutes it

Expected: a small positive excess over 1/N. The book holds more names than the net rule, so it should be less concentrated and nearer the universe, with a higher Sharpe ratio than `insider-net-buyers`.

Refuted if the mean excess over 1/N after costs and tax is at or below zero, or the deflated Sharpe ratio is below the harness's level. If the Sharpe ratio isn't above `insider-net-buyers`'s +0.34, dropping the sales didn't help.

## The result

**Note, 2026-12-25 (#4329): rerun after a data fix, still candidate.** Before the merger of 2009-11-03, `MRK` read the insiders' trades of Schering-Plough, whose CIK the merged company kept. It now reads Old Merck's. At the same date, the Sharpe ratio is +0.691, against +0.693. The return a year is 13.01%, against 13.03%. The DSR is 0.993, against 0.994.

**Note, 2026-12-23 (#3904): rerun after a data fix, still a candidate.** `sec-insiders` counted some trades twice. On the corrected sums, at the same date, the rule earns 13.0% a year at a Sharpe ratio of +0.69, as before the fix. The drawdown is still 39.9%. The DSR is 0.994 over 3 trials, against 0.993. The notes and numbers below are from the earlier runs.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still a candidate.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 39.7% of the starting capital, against 126.1% before. The Sharpe ratio is +0.63, against +0.57, and the return a year is 12.8%, against 11.4%. Buy-and-hold has a Sharpe ratio of +0.87. The DSR is 0.990 over 2 trials, against 0.980. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `scripts/backtest.py insider-open-market-buyers`, on Yahoo's daily prices and the SEC's Form 4 data sets, with idle cash at the three-month bill rate and UK tax. The span is 2008-12-09 to 2026-12-03 (4,524 periods).

**Verdict label: candidate.** The deflated Sharpe ratio is 0.981 against the level 0.95, over 2 trials of the family. StepM doesn't reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000385 a period, so that check fails too.

| Metric | Strategy, net | Buy and hold (1/N of the universe) |
| --- | --- | --- |
| Total | +617.2% | +2,583.2% |
| A year | +11.6% | +20.1% |
| Volatility | 19.9% | 21.8% |
| Sharpe ratio | +0.58 | +0.88 |
| Max drawdown | −39.7% | −35.9% |

Mean gross exposure was 100%: some S&P 100 member had an insider purchase in every 126-day window. Turnover was 2.0% a period, and costs took 15% of the Sharpe ratio before costs, within Carver's limit of a third.

**After the source.** The source's sample ends in 1995, and the backtest starts in 2008, so the whole span is out of sample. There, the Sharpe ratio is +0.65 against the benchmark's +0.95, and the mean excess is −0.000307 a period. The edge didn't hold after the source.

**The thesis did not hold.** It named a mean excess over 1/N at or below zero as a refutation, and the excess is negative. The revision did what it aimed at against `insider-net-buyers`: the Sharpe ratio rose from +0.34 to +0.58, so dropping the sales took out noise. But the stocks that insiders bought still trailed the rest of the S&P 100 by about 8 points a year. The label is candidate because the DSR measures the excess over bills, not over the universe. It isn't evidence that insider purchases in large companies predict returns.

## What it did without

- **Small companies.** Lakonishok and Lee found the effect mostly in small companies. These are the largest in the US.
- **Routine and opportunistic trades.** The dataset holds daily sums, so routine purchases can't be dropped (#911).
- **The size of a purchase.** Any purchase counts, a director's $10,000 the same as a CEO's $10M. The rule doesn't scale the purchase by the company's size.
- **A survivor-free universe.** The universe is today's S&P 100 and 39 former members still trading.
- **Data before 2006.** The SEC's data sets start in 2006, and the backtest starts in 2008.

## Literature issues opened

- None new. #910 (Lakonishok & Lee 2001) and #911 (Cohen, Malloy & Pomorski 2012) already hold the reviews.

# S&P 100 stocks with any insider open-market purchase

Draw `draw-1204165111`: a revise draw for a weekly strategy in the equities market. It revises `insider-net-buyers`, as a new trial in its family. This thesis was written before any test.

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

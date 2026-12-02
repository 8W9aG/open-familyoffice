# S&P 100 stocks whose insiders were net buyers

Draw `draw-1202001208`: an explore draw for a weekly strategy in the equities market. This thesis was written before any test.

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

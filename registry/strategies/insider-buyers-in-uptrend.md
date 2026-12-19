# S&P 100 stocks with insider purchases, held only in an uptrend

Draw `draw-1219221313`: a revise draw for a weekly strategy in the equities market. It revises `insider-net-buyers`, as a new trial in its family. This thesis was written before any test.

## The claim

When insiders of a large company buy its shares on the open market, the stock does better than its peers, but only after its price stops falling. So each week, hold in equal shares the S&P 100 members (as known then) that had an insider open-market purchase in the last 126 trading days and that close above their own 200-day mean price. Hold bills when none qualify. This beats an equal-weighted book of the same universe.

## What failed in the units it revises

- `insider-net-buyers` held a stock when its insiders bought more shares than they sold over 126 days. Its Sharpe ratio is +0.42 against the 1/N book's +0.87, and it is rejected. Sales by the executives of large companies are mostly routine, so the net count measured the sales more than the purchases.
- `insider-open-market-buyers` dropped the sales and held any stock with a purchase. Its Sharpe ratio rose to +0.63, but its mean excess over 1/N is still negative, about 8 points a year. The stocks that insiders bought trailed the rest of the S&P 100.

Lakonishok and Lee (2001) report that insiders are contrarian: they buy after prices fall. In the largest companies, a purchase is often a director's show of faith after a fall. The price can keep falling for months after it, and stocks that fell over the past year tend to keep trailing (momentum). Both earlier rules held these falling stocks. This revision keeps the purchase signal and adds one condition that addresses that failure: the stock must close above its 200-day mean. So the book holds a bought stock only once its price has turned up.

## The mechanism

A purchase tells that an insider thinks the shares are cheap. It doesn't tell when the market will agree. A trend filter waits for other buyers to come in. The rule then holds stocks that have both an informed buyer and a rising price, and it avoids the falling stocks that pulled down the earlier rules. The ones who lose to it are the investors who sell into a recovery that insiders saw coming and that the price has started to show.

## The sources

- Lakonishok, J. and Lee, I. (2001). Are insider trades informative? *The Review of Financial Studies* 14(1), 79–111. #910 holds its review, not yet written. Its sample ends in 1995, and it was published in 2001, as `insider-open-market-buyers` gives. Purchases carry the information, and insiders trade against the past trend.
- Moskowitz, Ooi and Pedersen (2012), `docs/literature/time-series-momentum.md`: an asset's own past return predicts its next return, in futures from 1985 to 2009. The 200-day mean is a common form of such a trend rule. It is a supporting source for the filter, not the source of the signal.
- The `sec-insiders` dataset (`registry/datasets/sec-insiders.yaml`): Form 4 open-market purchases (code P), each known from the day after its filing, from 2006.

## What the dependency graph says

The graph has no edge from `sec-insiders` (`registry/graphs/suggested-edges.json` names none), and the rule reads no other series to predict these stocks. So the thesis uses no edge of the graph. The ticker reports, such as `docs/tickers/AAPL.md` and `docs/tickers/DIS.md`, say that open-market purchases by insiders of these companies are rare. This rule uses no idea from those reports.

## The exact rule

- Universe: `sp100-listed`, the basket of `insider-net-buyers`: the S&P 100 of 2026-11-29 and the former members still trading. A stock is held only while `member(sp100)` is 1 as known then.
- Horizon: weekly.
- Signal: `sum(insider(buys), window) > 0`, with `window: 126` daily bars, and `ratio(price, mean(price, trend)) > 1`, with `trend: 200` daily bars.
- Sizing: equal shares of the stocks that qualify, long only. With none, bills.
- Benchmark: the default, 1/N of the universe.
- Family: `insider-net-buyers`. This is the third trial of the family. Each parameter is fixed before the test, and no other value is tried.

## The result expected, and what refutes it

Expected: a mean excess over 1/N above that of `insider-open-market-buyers`, and a Sharpe ratio above its +0.63. The filter will hold the book in bills more often, so the volatility and the drawdown should be lower.

Refuted if the mean excess over 1/N after costs and tax is at or below zero. If the excess is still negative but closer to zero than `insider-open-market-buyers`'s, the filter helped, but the thesis that insider purchases beat the S&P 100 still fails.

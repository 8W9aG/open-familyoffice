# S&P 100 stocks with insider purchases, held only in an uptrend

Draw `draw-1219221313`: a revise draw for a weekly strategy in the equities market. It revises `insider-net-buyers`, as a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** Stocks with insider purchases beat their peers once their price trends up.
- **Rule:** Each week, hold in equal shares the S&P 100 members with an insider purchase over 126 days that close above their 200-day mean, else bills.
- **Result:** Sharpe +0.56 against buy-and-hold's +1.00 from 2008 to 2026, with a drawdown of 41% against 36%; candidate.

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

## The result

**Note, 2026-12-25 (#4329): rerun after a data fix, still candidate.** Before the merger of 2009-11-03, `MRK` read the insiders' trades of Schering-Plough, whose CIK the merged company kept. It now reads Old Merck's. At the same date, the Sharpe ratio is +0.562, against +0.561. The return a year is 9.56%, against 9.54%. The DSR is 0.973, against 0.973.

The test: `scripts/backtest.py insider-buyers-in-uptrend`, on Yahoo's daily prices and the SEC's Form 4 data sets, with idle cash at the three-month bill rate and UK tax. The span is 2008-12-09 to 2026-12-18 (4,535 periods). The family is then rerun with `--family`, so each member counts 3 trials.

**Note, 2026-12-23 (#3904): rerun after a data fix, still a candidate.** `sec-insiders` counted some trades twice. On the corrected sums, at the same date, the rule earns 9.6% a year, as before the fix. The Sharpe ratio is +0.57, against +0.56. The drawdown is still 41.4%, and the DSR is still 0.974. The numbers below are from the first run.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.974 against the level 0.95, over 3 trials of the family. StepM doesn't reject a zero alpha at a family-wise error of 10%. The check "excess after costs and tax" fails: the mean excess over the benchmark is −0.000341 a period. As with `insider-open-market-buyers`, the label comes from the DSR, which measures the excess over bills, not over the universe.

| Metric | Strategy, net | Buy and hold (1/N of the universe) | `insider-open-market-buyers` |
| --- | --- | --- | --- |
| Total | +419.0% | +2,159.7% | +799.4% |
| A year | +9.6% | +18.9% | +13.0% |
| Volatility | 17.6% | 19.4% | 19.8% |
| Sharpe ratio | +0.56 | +1.00 | +0.69 |
| Max drawdown | −41.4% | −36.3% | −39.9% |

The numbers of `insider-open-market-buyers` are from its record in `backtests/`, as rerun with this family.

Mean gross exposure was 99.4%: on almost every week, some bought stock was above its 200-day mean. So the filter almost never put the book in bills, and it didn't cut the drawdown. Turnover was 6.9% a period, against 2.0% for `insider-open-market-buyers`, because stocks cross their 200-day mean often. Costs took 20% of the Sharpe ratio before costs, within Carver's limit of a third. Costs over the whole test were 47.0% of the starting capital.

**After the source.** The sample of Lakonishok and Lee ends in 1995, and the backtest starts in 2008, so the whole span is out of sample. There, the Sharpe ratio is +0.65 against the benchmark's +1.08, and the mean excess is −0.034% a period. The edge didn't hold after the source.

**The thesis did not hold.** It named a mean excess over 1/N at or below zero as a refutation, and the excess is negative. It also expected a Sharpe ratio above `insider-open-market-buyers`'s, and a lower volatility and drawdown. The Sharpe ratio fell from +0.69 to +0.56, and the drawdown rose. The trend filter didn't remove the stocks that trailed. It added turnover, and it likely sold bought stocks early in their recoveries, while they were still below the mean. This test didn't measure that. So the trailing of the bought stocks isn't explained by a falling price after the purchase. Three trials of this family on the S&P 100 now say the same: in the largest US companies, the stocks that insiders buy don't beat the rest.

## What it did without

- **Small companies.** Lakonishok and Lee found the effect mostly in small companies. These are the largest in the US.
- **Routine and opportunistic trades.** The dataset holds daily sums, so routine purchases can't be dropped (#911).
- **The size of a purchase.** Any purchase counts, whatever its value against the company's size.
- **A survivor-free universe.** The universe is today's S&P 100 and the former members still trading.
- **Data before 2006.** The SEC's data sets start in 2006, and the backtest starts in 2008.

## Literature issues opened

- None new. #910 (Lakonishok & Lee 2001) and #911 (Cohen, Malloy & Pomorski 2012) already hold the reviews, and `docs/literature/time-series-momentum.md` covers Moskowitz, Ooi and Pedersen (2012).

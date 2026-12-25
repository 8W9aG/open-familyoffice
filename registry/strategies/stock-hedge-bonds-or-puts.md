# Hedge stocks with Treasuries while the two move apart, and with puts while they move together

Draw `draw-1225180942`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## The claim

Keep half the book in the S&P 500 at all times, and choose only its hedge. While 7-10 year Treasuries have moved against stocks over the last year, the hedge is Treasuries: half in `SPY` and half in `IEF`. While the two have moved together, the hedge is a bought put: half in `CBOE-PPUT`, the S&P 500 with a one-month 95% put bought each month, and half in three-month bills. This earns a higher net Sharpe ratio than `SPY`, with a smaller drawdown. It also earns a higher one than each of its two books held all the time, so the switch itself adds value.

## The mechanism

A hedge pays when stocks fall. Two hedges are easy to hold, and they fail at different times.

- **Treasuries hedge growth news.** When weak growth is what stocks fear, yields fall as stocks fall, and the hedge also pays a coupon. When inflation or the central bank is what they fear, yields rise as stocks fall. Treasuries then add to the loss.
- **A put pays whatever the news is.** Its payoff depends only on the size of the month's fall. It costs its premium every month, and on average that is more than the put pays back: the variance risk premium. So it is the hedge to buy only when the free one is broken.
- **The sign lasts.** The kind of news in charge changes slowly. So the sign of last year's correlation should say which hedge will work next month.
- **Who is on the other side.** Investors with a fixed mix of stocks and bonds keep the bonds when these stop hedging. The put's seller prices one month of stock volatility, and need not price what bonds do for the buyer. This is a gain in risk for the buyer, not a mispriced put.

Against it: a positive correlation can also mean a higher term premium, so the rule may leave bonds just as they start to pay more. The put bears the first 5% of each month's fall, so a slow fall never reaches it. And a one-year window turns late.

## The sources

- Campbell, J. Y., Sunderam, A. and Viceira, L. M. (2017). Inflation Bets or Deflation Hedges? The Changing Risks of Nominal Bonds. *Critical Finance Review* 6(2). Its review is `docs/literature/campbell-sunderam-viceira-bonds.md`. It finds that the covariance of Treasuries with stocks changes sign over time: positive in the early 1980s, negative in the 2000s. Its sample ends in 2014Q4, and it was published on 2017-09-05. It tests no trading rule and no option.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. Its review is `docs/literature/variance-risk-premiums.md`. It supports the cost of holding index options on the S&P 500.

Neither tests this switch. That step is this draw's own.

**Related units.** `ief-stock-bond-hedge` uses the same sign to hold `IEF` or bills each quarter, and was rejected: `IEF` returned about the same in both states. This rule doesn't claim that `IEF` earns less in one state. It claims that `IEF` hedges less, and it replaces the hedge. `sell-calls-uptrend-buy-puts-downtrend` found that puts chosen by the stock trend paid in one quarter of 29.

**Hindsight.** I know that Treasuries fell with stocks in 2022, and that the correlation was also positive in a part of 2005 to 2007. I know that the fall of 2022 was slow, which is bad for a 5% put. So no span is fully out of sample, and there are few spells with a positive correlation. I haven't read the return of `CBOE-PPUT` in those spells.

## What the dependency graph says

`SPY`, `IEF` and `CBOE-PPUT` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 hold none onto them, and the draw suggested none. The report on `TLT` says that long Treasuries mostly moved against stocks, but not in 2022, which agrees with the thesis. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Tickers: `CBOE-PPUT`, `SPY` and `IEF`. Benchmark: `SPY` bought and held.
- Rebalance: monthly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: the sign of the correlation of the daily price changes of `SPY` and `IEF` over 252 trading days. The grammar has no correlation operator. The changes of `SPY` ÷ `IEF` vary more than those of `SPY` × `IEF` when the correlation is below zero, and less when it is above. So the rule compares their volatilities, as `ief-stock-bond-hedge` does.
- When the correlation is below zero: 50% `SPY` and 50% `IEF`. Otherwise: 50% `CBOE-PPUT` and 50% bills.
- Parameters: `window: 252`, the usual one-year window and that of the earlier unit. `half: 0.5`, an equal split. `one: 1` tells the tickers apart in the grammar. None is tuned, and this draw will try no other value.
- Costs: the registry's spread and roll cost of the index, and each fund's spread and fee.

## The result expected, and what refutes it

Expected: the puts are held for 20% to 30% of the months, in two or three spells. Volatility is about half of `SPY`'s, so the return is lower too, and the check on the mean excess return over `SPY` should fail even if the thesis holds. The Sharpe ratio gains over `SPY` mostly because half the book is a diversifier, so that alone proves nothing about the switch.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `SPY`'s.
- The net Sharpe ratio is at or below that of 50% `SPY` and 50% `IEF`, rebalanced monthly on the same days.
- The net Sharpe ratio is at or below that of 50% `CBOE-PPUT` and 50% bills on the same days.
- In the months after a positive correlation, the put book's maximum drawdown is not smaller than that of the `SPY` and `IEF` book.

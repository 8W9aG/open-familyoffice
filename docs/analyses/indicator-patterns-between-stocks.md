# Does a pattern in one stock's indicator lead a pattern in another's? (2026-12-29)

The maintainer asked whether a pattern in the RSI of stock X makes a pattern in the RSI of stock Y, and to put 10 well-known indicators through the same matrix. `shapes-that-predict.md` tested only shapes of price, and only what the same stock did next. This page fixes the test before it is run.

## The indicators

Each is computed for each stock and day from adjusted prices and volume.

1. RSI, 14 days.
2. MACD histogram (12, 26, 9), divided by the price.
3. Bollinger %B, 20 days.
4. ADX, 14 days.
5. ATR as a share of the price, 14 days, in logs.
6. The volatility of 5 days over that of 60 days, in logs.
7. Volume over its mean of 60 days, in logs.
8. Chaikin money flow, 20 days.
9. The overnight return less the daytime return, summed over 20 days.
10. The return less that of the market, summed over 20 days.
11. The log price, to compare with. An indicator is worth its place only if it does better.

The mean of the universe on each day is taken off each indicator. So a move of the whole market isn't a link between two stocks.

## The matrix

- **Universe:** in each week, the 1,500 stocks with the highest mean dollar volume over the past 60 days, a price of USD 5 or more, and 260 days of history. Stocks that left the market later are in it.
- **Links:** testing each pair of 1,500 stocks would be over 2 million pairs, and luck would fill the result. So Y is linked to 10 stocks X, those with the highest correlation of daily returns less the market's over the past 250 days. The links are set again every 13 weeks, from past data only.
- **Shapes:** for each indicator, k-means finds 12 shapes of 20 days in the windows of 2011 to 2014. Each window is scaled to a mean of 0 and a standard deviation of 1. The step doesn't see what followed.
- **The pattern in X:** for each Y, the share of its 10 linked stocks that make shape k now.
- **The pattern in Y:** how closely the next 20 days of Y's indicator match shape m, as a correlation. The next 20 days don't overlap the window of X.
- **Y's own past is removed.** In each week, both sides are taken after a regression on Y's own last 20 days of the indicator, its returns of 5, 20 and 60 days, its volatility and its dollar volume. Without this, a link would show only because X and Y already moved together.

## What is tested

| Question | Tests |
| --- | --- |
| A, pattern to pattern: shape k in X, then shape m in Y, in the same indicator | 11 × 12 × 12 = 1,584 |
| B, pattern to return: shape k in X, then the return of Y from the next open over 5 days, less the market's | 11 × 12 = 132 |

- **Statistic:** in each week, the correlation over the stocks. Its t uses the weeks, with a Newey-West correction of 5 weeks.
- **Found:** 2012 to 2017, a t above the Bonferroni bar at 5%, for A and B apart.
- **Proved:** 2018 to 2026, the same sign, and a one-sided t above the Bonferroni bar for the number found.
- **Only B can earn money.** A pattern in an indicator isn't a return. A result in A alone answers the question, and gives no trade.
- **Trading:** only if B is proved. The rule then gets its own commit, with real spreads and borrow fees.

## Checks on the method

- **Random links:** with 10 random stocks in place of the linked ones, almost nothing may be proved.
- **Planted effects:** a small link added to one test of A and one of B must be proved.
- **No look-ahead:** when the future is changed, the pattern in X must stay the same.

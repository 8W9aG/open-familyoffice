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

## Result for stocks: no pattern predicts a return, and the pattern links are arithmetic

Run once on 777 weeks with about 1,450 stocks in each week.

| Question | Tests | Found in 2012 to 2017 | Held in 2018 to 2026 | With random links |
| --- | --- | --- | --- | --- |
| A, pattern to pattern | 1,584 | 181 | 173 | 0 |
| B, pattern to return | 132 | 0 | 0 | 0 |

The 173 are in relative strength (70), overnight less daytime (54), MACD (44), relative volume (4) and money flow (1). RSI, %B, ADX, ATR, the volatility ratio and the price have none.

**These links passed the rule set before the test, but they aren't predictions.** Most are in indicators that sum or average past days. The path of a 20-day sum over the next days also depends on the old days that drop out of it. X and Y shared those days. Three checks were added after the result was seen:

| Check | Links that still hold |
| --- | --- |
| Y's window starts 20 days later | 0 of 173 |
| Y's last 40 daily returns are also removed | 162 of 173 |
| Relative strength only: Y keeps its past, but its **future returns are those of a random stock** | **70 of 70** |

The last check decides it. The future there is made up, and the links stay, so they come from the past. The second check failed to show this, because each path is scaled, and a linear regression doesn't remove that. The third check was run only for relative strength. For the other indicators, the cause is inferred from the first check. The random links couldn't show the fault, because random stocks don't share a past.

**What the test could miss:** the planted effect in B, a correlation of 0.015, is worth very roughly 7 basis points a week for a stock with one more standard deviation of the pattern. It passed the search bar in 6 of the 11 indicators. So effects of that size aren't ruled out, but they are below the cost of weekly trades.

# The same test on futures (2026-12-29)

It is fixed here before any of its prices is pulled. The links between futures have physical reasons, and futures are cheap to trade. Crypto comes later, because this project charges 90 basis points for each fill of a coin.

- **Markets and links:** Yahoo's front contracts. Each market is linked to the others of its group.
  - Energy: CL, BZ, HO, RB, NG. Grains: ZC, ZW, KE, ZS, ZM, ZL. Meats: LE, GF, HE. Softs: KC, SB, CC, CT.
  - Metals: GC, SI, PL, PA, HG. Rates: ZT, ZF, ZN, ZB. Shares: ES, NQ, YM, RTY. Currencies: 6E, 6B, 6J, 6A, 6C, 6S.
- **Indicators and shapes:** the same 11, and 12 shapes of 20 days for each, learned to 2009. No market mean is taken off. Relative strength is against the mean of the group.
- **X:** the share of Y's linked markets that make shape k now.
- **Y:** only the return, from the next open over 5 sessions, divided by Y's own volatility over the past 60 days. Pattern to pattern isn't tested again, because of the fault above.
- **Y's own past is removed** with one regression in each span, on Y's own 20 days of the indicator, its scaled returns of 5, 20 and 60 days, and one constant for each market.
- **Statistic:** the mean over weeks of the weekly sum of products, with a Newey-West correction of 5 weeks. 132 tests.
- **Found:** to 2017, a t above the Bonferroni bar of 3.55. **Proved:** from 2018, the same sign and the one-sided bar for the number found.
- **Checks:** links to random markets outside the group must prove nothing, and a planted correlation of 0.03 must be found.
- **Rolls:** Yahoo's series jump when the contract changes. So anything proved must also hold in funds that track the same markets, before any trading rule.

## Result for futures: nothing found

Run once on 37 markets, with 885 weeks to 2017 and 467 from 2018. RTY has prices on Yahoo only from July 2017.

- **Linked markets: 0 of 132 found.** The largest t to 2017 is 3.1 in size, for relative volume, and the bar is 3.55. The random links give 2.7 as their largest.
- **Nothing carries over.** The effects of the two spans have correlations from -0.49 to +0.54 over the indicators, about as many below 0 as above.
- **The planted effect was mostly missed.** A correlation of 0.03 passed the bar in 4 of the 11 indicators. So the test is weak, as 37 markets are few. It rules out large effects only.
- **Data faults:** 6J has a wrong price on 17 December 2001, and moves are cut at 25% a day. No repair was needed, because nothing was found.

No trading rule follows from either test.

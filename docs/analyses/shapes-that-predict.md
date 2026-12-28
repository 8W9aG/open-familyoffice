# When a price makes this shape, does something follow? (2026-12-28)

The matrix profile and shapelets find shapes that repeat in a series. This repository has used the matrix profile to ask whether today is new, and once to forecast from the nearest past windows (`papers/matrix-profile-novelty/`). It hasn't tested a statement of the form "when shape X appears, result Y follows".

A search of shapes is a search of many rules, so some look good by luck. This page fixes the shapes, the proof and the trading rule before any price is analysed.

## The data

- **Stocks:** 9,252 US common stocks from Alpha Vantage's lists of every March and September since 2010. Stocks that left the market later are in the lists.
- **Weekly universe:** the 1,000 stocks with the highest mean dollar volume over the past 60 days, a price of USD 5 or more, and 90 days of history. It reads the past only.
- **Learning years:** 2010 to 2017. **Test years:** 2018 to 2026.

## The shapes (X)

- A shape is the path of the past days to the last close of the week. Each path is scaled to a mean of 0 and a standard deviation of 1, as STUMPY does. So the size of the move isn't part of the shape.
- There are three sets of 50 shapes: 20 days of price, 60 days of price in 20 steps of three days, and 20 days of price with 20 days of volume.
- K-means on the learning years finds the shapes. **It doesn't see what followed.** So no shape is chosen because of its result.
- Each window belongs to its nearest shape.

## The result (Y) and its proof

- Y is a stock's return from the next open to the open five trading days later, less the mean of the universe.
- The effect of a shape is the mean over weeks of the mean Y of its stocks. Its t uses the weeks, with a Newey-West correction of 4 weeks.
- **Found:** the effect in the learning years passes Bonferroni for 150 shapes at 5% (a t above 3.6 in size).
- **Proved:** a found shape has the same sign in the test years, and passes Bonferroni for the number found, one-sided.
- **Beyond simple rules:** the same test on Y after a weekly regression on the past returns of 5, 20 and 60 days, the volatility and the dollar volume. A shape that fails here only repeats a known effect, such as short-term reversal.
- **Checks on the method:** Y shuffled among the stocks of each week must give about no found shape. A planted effect of 0.2% a week on one shape must be found.

## The trading rule T1

- **Score:** for each stock, the sum over the three sets of its shape's effect. Each effect is learned again each January from all past years, from 2010. It is multiplied by max(0, 1 − 1/t²), so weak shapes count little.
- **Hold:** 20 stocks long and 20 short, with USD 2,500 in each, on USD 100,000. Buy the highest scores and short the lowest. Keep a stock until it leaves the best 100 on its side.
- **Trade:** at the first open of the week.
- **Costs:** 5 basis points a side for the spread, USD 0.005 a share with a minimum of USD 1, and 0.5% a year to borrow.
- **Pass:** all three of these, with costs: a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 by two standard errors from 2018, and a return above 0 from 2023.
- **If it passes:** P19 is P18 with T1, at 0.75% for each source.

## Limits known before the test

- Published work finds that chart images predict returns best in small stocks, where trading costs the most. This universe is of large stocks.
- The spread is a guess.
- A symbol can be used again by another company. A price history counts only for the weeks between the first and last list that hold the symbol, with 200 days on each side.

## Result: no shape passes

Run once on 9,217 stocks and 882 weeks, with 1,000 stocks in each week. Two symbols had bad names, and 33 were unknown to the provider.

- **Found: 0 of 150.** The largest t of the learning years is 2.6 in size, and the bar is 3.6. Luck alone gives about 2.7 as the largest of 150.
- **After the simple rules: 0 of 150.** The largest is 3.0.
- **Nothing carries over.** The 150 effects of the learning years have a correlation of +0.05 with those of the test years, and -0.01 after the simple rules. 54% keep their sign.
- **Shuffled results:** no shape found in five tries, as it should be.
- **One check of the method failed.** A planted effect of 0.2% a week was to be found, and it wasn't. It raised the t of its shape from -0.5 to 1.9. So the test is weaker than planned. It finds an effect of about 0.5% a week in 80% of cases.

**So the test rejects large effects, and not small ones.** A shape whose stocks gain 0.2% a week can still exist. This rule couldn't trade it, because its costs are about 0.18% a week.

### The trading rule T1: fails

| Period | Sharpe ratio, with costs | t | Return a year | Before costs |
| --- | --- | --- | --- | --- |
| From 2018 | -0.99 | -3.0 | -7.8% | +0.17 |
| From July 2021 | -0.77 | -1.8 | -6.5% | +0.31 |
| From 2023 | -0.78 | -1.6 | -7.1% | +0.22 |

Costs are about 9% a year. The rule makes 1.4% a year before them, which is 0.5 standard errors above 0.

### What this doesn't cover

The shapes were not chosen for what follows them. A learned shapelet is, so it can find a shape that this test blurs with its neighbours. It also needs a larger correction for its search. Small stocks, days inside the week and other markets weren't tested either.

# Second test: shapes chosen because they predict (2026-12-29)

The first test found its shapes without seeing what followed. A shapelet is chosen because of what followed. This test does that, and pays for the search. It is fixed here before it is run. The first test read the same prices, so its test years aren't new, but it found nothing that could guide this one.

- **Stocks:** the 3,000 with the highest mean dollar volume over the past 60 days, with the same limits as before. So small stocks are in it.
- **Candidates (X):** 4,000 real paths of price, drawn at random from the stocks and weeks of 2010 to 2014. 1,000 have each length: 5, 10, 20 and 40 days. Each is scaled as before, and each ends on the last day of the week. So a match is always current.
- **A match:** in each week, the 2% of stocks (60) whose path is closest to the candidate.
- **The result (Y):** the return from the next open to the open five trading days later, less the mean of the week. It is taken after the weekly regression on the past returns of 5, 20 and 60 days, volatility and dollar volume. So a shape must add to these known effects.
- **Three separate spans:**
  1. **Search, 2010 to 2014:** keep the candidates whose t is larger in size than luck gives. Luck is the largest t among all 4,000 when the results are shuffled among the stocks of each week, at its 95th percentile over 40 shuffles.
  2. **If none passes that bar,** the 40 with the largest t still go on, so that the search gets a fair chance.
  3. **Confirm, 2015 to 2017:** the same sign, and a one-sided t above the Bonferroni bar for the number that went on.
  4. **Proof, 2018 to 2026:** the same sign, and a one-sided t above the Bonferroni bar for the number confirmed.
- **Also reported:** the correlation of the 4,000 effects between the spans. It shows whether shapes carry any information, even when no single one passes.
- **Checks on the method:** a planted effect of 0.2% a week on one candidate must reach the proof. Shuffled results must confirm none.
- **Trading:** only if a shape is proved. The rule then gets its own commit, with real spreads and borrow fees.

## Result of the second test: no shape is proved

Run on 9,198 stocks and 882 weeks, with about 2,970 stocks in each week.

| Step | Result |
| --- | --- |
| Largest t of the 4,000 in the search | 4.17 |
| Largest t that luck gives, in the middle case and at the 95th percentile | 3.87 and 4.41 |
| Over the luck bar | 0 |
| Went on, as the best 40 | 40 |
| Confirmed in 2015 to 2017 | 0 |
| **Proved in 2018 to 2026** | **0** |

- **The best 40 lose their effect.** They gain 17.6 basis points a week in the years that chose them, -0.1 in the next three years, and 2.3 in the last nine.
- **There may be a trace of information.** The effects of the 4,000 shapes have correlations of -0.17 to +0.30 between the spans, and 10 of the 12 are above 0. The shapes overlap, so this isn't a proof. It is far too small to pay for weekly trades.
- **The planted effect wasn't proved.** An effect of 0.2% a week gave a t of 2.8 in the search, and the bar is 4.4. A search of 4,000 shapes needs an effect of roughly twice that size. So small effects aren't ruled out.

**The data was repaired once.** The first run gave -1,066 basis points a week in the last span. `ZBZZT`, a symbol that Nasdaq uses for tests, was in the list as a stock and rose 14,285 times in a week. The table shows the run without 19 test symbols and warrants. In the first run, one shape passed the luck bar, and it wasn't confirmed either. The first test of this page also had a warrant in it, `STI-WS-B`.

No trading rule follows. P18 at 0.75% stands at +1.77.

# Third test: does a stock repeat its own shapes? (2026-12-29)

The first two tests looked for shapes that mean the same in every stock. The maintainer asked whether they looked for shapes that repeat in a single stock. They didn't. This test does. It is fixed here before it is run.

`papers/matrix-profile-novelty/` made a near test on 13 tickers. It matched windows without scaling each one, and the matches told only the volatility. This test scales each window, as STUMPY does by default, and it uses thousands of stocks.

- **Stocks and weeks:** those of the second test, 3,000 a week, for a stock with 500 days of history or more.
- **Match:** the path of log prices over the past 10, 20 and 40 days, each scaled to a mean of 0 and a standard deviation of 1. It is compared with every earlier window of **the same stock**. A match can't overlap the window of today, and what followed it must be known today. Two matches can't be closer than a quarter of the length. The 10 closest count.
- **Forecast:** the mean of what followed the 10 matches, less the mean of what followed all of the stock's earlier windows. What followed is the return from the next open to the open five days later, less that of the universe, cut at 30% either way. The forecasts of the three lengths are ranked in each week, and the mean of the ranks is the score.
- **Result:** the return over the next five days, after the weekly regression on the known effects, as in the second test.

**Question 1, all stocks together:** the rank correlation of score and result in each week. It is proved when its mean from 2018 is above 0 with a t of 2 or more, and its mean from 2012 to 2017 is above 0 too.

**Question 2, one stock at a time:** for each stock with 150 weeks or more in both spans, the correlation over time of its score and result.

- **Search:** the stocks that pass at a false discovery rate of 5% in 2012 to 2017, one-sided.
- **Proof:** those that pass the Bonferroni bar for that number from 2018.
- **Also reported:** the spread of all the t values, which is 1 when there is only luck, and the correlation of the t values between the two spans.

**Checks on the method:** results shuffled among the stocks of each week must prove nothing. A planted effect must be found: each stock gets its own secret shape of 20 days, and gains 1% in the five days after the 5% of days that look most like it.

**Trading:** only if question 1 or 2 is proved. The rule then gets its own commit, with real spreads and borrow fees.

## Result of the third test: a trace that is too small to trade

Run once on 9,198 stocks. The t of the shuffled results was never above 1.4 in size for the score, and the planted effect was found (t of 7.3 and 5.9). A slow second calculation gave the same forecast, and a change of the future changed none.

| Question 1, all stocks | 2012 to 2017 | 2018 to 2026 |
| --- | --- | --- |
| Rank correlation of score and result | +0.0065 (t = 4.0) | +0.0023 (t = 2.1) |
| Best tenth less worst tenth, a week, before costs | 7.7 bp (t = 3.4) | 3.3 bp (t = 1.4) |

- **Question 1 is proved by the bar set before the test, and only just.** It is the first result on shapes in this search that is. It is also the third test on the same years, so a t of 2.1 is weak evidence.
- **Question 2: no single stock is proved.** Of 1,924 stocks, none passed the search. The spread of their t values is 1.02, which is what luck gives.
- **No trading rule is made, which departs from the plan.** The plan gave a proved question its own trading rule. A gain of 3.3 basis points a week can't pay for weekly trades, because T1 paid about 18. A test of it would only add a trial.

# Fourth test: shapes that count only when the move is large (2026-12-29)

Each test above scaled every path to the same spread, so a quiet drift and a crash with one outline were the same shape. This test keeps only large moves. It is fixed here before it is run.

- **Stocks and weeks:** those of the second test, about 3,000 a week.
- **Large:** the range of the log price over the past L days, divided by the stock's daily volatility over the 60 days before those, times the root of L. The 10% of stocks with the highest value in each week count. L is 5 and 20.
- **Shapes (X):** 24 for each L, by k-means on the scaled paths of large moves to 2017. The step doesn't see what followed. That makes 48 tests.
- **Result (Y):** the return from the next open over five sessions, less the mean of the week, after the regression on the known effects.
- **Found:** to 2017, a t above the Bonferroni bar for 48, with the correction of 4 weeks. **Proved:** from 2018, the same sign and the one-sided bar for the number found.
- **Checks:** shuffled results must prove nothing. A planted effect of 0.3% a week on one shape must be found. That is about the size that could pay for weekly trades.
- **Trading:** only if a shape is proved with an effect above 0.18% a week, which is what T1's trades cost.

## Result of the fourth test: none proved

Run once on 882 weeks, with about 297 stocks in a large move in each week.

- **Found: 1 of 48. Proved: 0.** The one is a jump up that holds, over 20 days. It gains 37.7 basis points a week to 2017 (t = 3.9), and 7.5 from 2018 (t = 0.6).
- **The best shapes look like slow reactions to news.** After a jump that holds, prices rise a little more, and after a long slide they fall a little more. The effects of the two spans have a correlation of +0.39. That fits the known drift after earnings, which the registry has rules on already.
- **The checks passed.** Three shuffles found nothing. The planted 0.3% a week was proved (t of 4.0 and 3.3). So an effect large enough to trade in most of these shapes would probably have shown.

No trading rule follows.

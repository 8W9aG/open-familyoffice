# Do option prices tell which stocks will rise? (2026-12-29)

A trader with news can buy options before the stock. So a call that costs more than its put, or a cheap low-strike put, may point to a rise. Cremers and Weinbaum (2010) report the first, and Xing, Zhang and Zhao (2010) the second. The registry has five rules on option signals, each on one or two tickers. This page tests the claim over many stocks. It is fixed here before any return is computed. Only six chains were read, to see that the data exists, also for stocks that later left the market.

## The data

- **Chains:** Alpha Vantage's end-of-day chains on the last session of each month, from September 2010 to November 2026.
- **Universe:** at each month's end, the 150 stocks with the highest mean dollar volume over the past 60 days, a price of USD 5 or more, and stocks that later left the market in it.
- **The provider's implied volatilities aren't used,** because some are plainly wrong. A put on BBBY with a mid price of 0.79 had a volatility of 1.5%. This page computes them from the mid of the bid and ask with Black and Scholes, the bill rate, the stock's close, and the dividends with an ex-date before the expiry.

## The rule O1, fixed before the test

- **Expiry:** the one nearest to 30 days, from 15 to 60 days.
- **Quotes used:** a bid above 0, and a spread of at most half of the mid.
- **Signal 1, call less put:** the mean over strikes from 95% to 105% of the stock price, where both are quoted, of the call's volatility less the put's.
- **Signal 2, smirk:** the volatility of the put with the strike nearest to 95%, from 85% to 95%, less the mean volatility of the calls of signal 1.
- **Score:** the rank of signal 1 less the rank of signal 2, among the stocks with both.
- **Hold:** the 30 highest scores long and the 30 lowest short, in equal weights, each side at 100% of the sleeve. A stock stays until its rank leaves the best 45 on its side.
- **Trade:** at the close of the next session. The weights are reset each month.
- **Costs:** 5 basis points a side with a minimum of USD 1 a trade on USD 100,000, and 0.5% a year to borrow.
- **Pass, all needed:** from 2018, a monthly Sharpe ratio of +0.4 or more, a return above 0 by two standard errors, and a return above 0 from 2023. If it passes, the real spreads and the broker's own borrow fees replace the guesses, and it must pass again.
- **Portfolio:** P18 at 0.75% with O1, only if it passes twice. The figure to beat is +1.77.

## Also reported

- Each signal alone.
- **Does X lead Y?** The mean score of the 10 stocks most correlated with Y, in place of Y's own score. This is the maintainer's question put to options. It is a second trial, so its bar is 2.24 standard errors.

## Limits known before the test

- **The effect was published in 2010,** and all the data is later. So this is a test out of sample, and many published effects have faded since.
- **Large stocks have the least mispricing.** They also have the lowest costs.
- **The stock's close and the option quotes may differ by some minutes.** That adds noise to signal 1.

## The result: O1 fails (2026-12-30)

It ran once, on 28,958 of about 29,200 stock-months with a chain. Both signals exist for 89% of them. A chain read under a company's old ticker counts only when its own prices agree with the stock's close within 5%.

| Score | Sharpe, 2010 to 2026 | 2010 to 2017 | From 2018 | From 2023 | From 2018, before costs |
|---|---|---|---|---|---|
| **O1, both signals** | -0.33 | -0.17 | **-0.42** (t -1.3) | -0.22 | -0.24 |
| Call less put alone | -0.40 | -0.14 | -0.55 | -0.74 | -0.36 |
| Smirk alone | -0.30 | -0.39 | -0.27 | -0.05 | -0.15 |
| X leads Y | -0.23 | -0.06 | -0.32 (t -1.0) | -0.08 | -0.22 |

- **No score earns anything, even before costs.** So a cheaper way to trade can't save the rule.
- **X does not lead Y through options.** The scores of a stock's ten nearest neighbours say nothing about its next month.
- **It agrees with the limits above.** The effect was published in 2010, and these are the most traded stocks.
- **The rule is not reversed.** The loss is within the noise, and a reversed rule would be a new trial.

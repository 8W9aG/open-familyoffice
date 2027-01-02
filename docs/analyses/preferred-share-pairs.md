# Do the preferred shares of one company return to each other? (2026-12-28)

A company can list many preferred shares. They have the same credit risk, so their returns should be close. Small investors hold most of them, and they trade little. So one can move away from the others for no reason and come back. This is the idea of the closed-end fund rule, in another market.

This page fixes the rule before any price is read.

## The data

- **Shares:** the 854 preferred shares in Alpha Vantage's lists of every March and September since 2010, including those that were called or left the market. The lists hold about 70 to 100 until March 2014, and about 400 after.
- **Prices:** daily closes, adjusted for dividends, and volumes.
- **A check before any return:** a preferred share pays about 1.5% each quarter. A missing payment would look like a fall in price. So a share counts only if its record shows 3 or more payments in each full year, on average.

## The rule R1P

- **Group:** the shares of one issuer, when two or more of them have 90 days of history and a price of USD 15 to 30.
- **Gap:** the logarithm of a share's total-return index, less the mean of its group's others. The signal is the gap less its own mean over the past 60 days.
- **Open:** at a close, buy a share with a signal of -1.5% or less, and short a share with a signal of +1.5% or more. A signal over 10% in size is taken for bad data or a corporate event. The strongest come first, up to 20 long and 20 short, with USD 2,500 in each, on USD 100,000.
- **Close:** when the signal crosses 0, after 60 trading days, or when the share or its group ends.
- **Hedge:** if the two sides differ in size, the fund `PFF` covers the difference, once a day when it is over USD 2,500.
- **Fill:** the next day's close, on a day with volume. An order is at most 5% of the mean volume of the past 20 days.
- **Costs:** 10 basis points a side for the spread (1 for `PFF`), USD 0.005 a share with a minimum of USD 1, and 3% a year to borrow.
- **Test years:** from 2015, when the list is wide. No setting is learned from the data.
- **Pass:** all three of these, with costs: a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 by two standard errors from 2018, and a return above 0 from 2023.
- **If it passes:** P19 is P18 with R1P, at 0.75% for each source.

## Limits known before the test

- **The last price can be a bid or an offer.** A part of each gap is then not real. The next day's fill removes most of that, not all of it.
- **Borrowing:** a small preferred share is often not there to borrow. The result of the long side with the `PFF` hedge alone is shown too, but it doesn't decide the pass.
- The spread is a guess.

## Result of R1P: it passes at the guessed costs, and fails at the real ones

703 of the 854 shares have a full record. These are monthly Sharpe ratios.

| Version | From 2015 | From 2018 | t | From 2023 | Return a year from 2018 |
| --- | --- | --- | --- | --- | --- |
| Before costs | +2.54 | +2.45 | 7.3 | +2.92 | 8.4% |
| As fixed above | +1.19 | +1.22 | 3.7 | +1.70 | 4.0% |
| **Real spreads and borrow fees** | **-1.44** | **-1.41** | **-4.2** | **-1.29** | **-4.8%** |
| Real costs, long side with `PFF` | -0.17 | -0.17 | -0.5 | +0.83 | -0.6% |

As fixed, the rule passes. **It is counted as a failure,** because the costs in it were guesses, and they were too low:

- **Spread:** the guess was 10 basis points a side. The execution reports that exchanges file under SEC Rule 605 give a mean of 28 on the trades made, and a median of 18. In March 2020 the median share had 49.
- **Borrow fee:** the guess was 3% a year. The broker's list of 27 December 2026 gives a mean of 20% on the shares that the rule shorts, and a median of 9%.

The gaps do close, so the effect is real. It isn't large enough to pay for the trades. A later fill also weakens it: one more day of delay cuts the ratio at the guessed costs from 1.22 to 0.89.

## The rule R2P, fixed before its test

R2P is R1P with one change. A trade must pay for itself.

- **Open:** the size of the signal must be 1.5% or more, plus the trade's own costs. These are twice the half spread of the share on that day, 0.1% for the fees, and for a short, the borrow fee of 20 trading days.
- **Costs:** the real spreads and the broker's fees. A share that isn't on the broker's list has the median fee of the list.
- **Pass:** a monthly Sharpe ratio of +0.4 or more from 2018, a return above 0 from 2023, and a return above 0 by **2.24** standard errors from 2018. The last bar is higher because this is the second trial.
- **No third version.** If R2P fails, the idea ends here.
- **Limit:** the borrow fees are those of December 2026, for all years. Spreads between the reports are interpolated, so the rule knows a spread a little early.

## Result of R2P: fails

| Version | From 2015 | From 2018 | t | From 2023 | Return a year from 2018 |
| --- | --- | --- | --- | --- | --- |
| **R2P** | **-0.48** | **-0.45** | **-1.3** | **-0.10** | **-1.6%** |
| R2P, long side with `PFF` | -0.12 | -0.14 | -0.4 | +0.85 | -0.5% |

All three conditions fail. The higher bar for a trade removed only 9% of the trades, because large signals are common in the shares that cost the most. The short side lost USD 50,220 and the long side made USD 33,729.

The long side has done better since 2023, but that was seen after the test, and its t is 1.7. So the idea ends here, and P18 at 0.75% stands at +1.77.

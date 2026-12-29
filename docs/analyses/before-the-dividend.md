# Buying a stock in the days before its dividend (2026-12-29)

Investors who want income buy a stock before it goes without its dividend, and don't look at the price they pay. Hartzmark and Solomon (2013) report that US stocks earn 0.4% to 0.5% more in the months of an expected dividend, and that the gain comes before the ex-date and turns after it. Their data ends in 2011. The registry has no strategy on it. The date is known a year before, as in the rights offerings.

## The rule DV1, fixed before any return is computed

- **Stocks:** at each month's end, the 500 stocks with the highest mean dollar volume over 60 days and a price of USD 5 or more, from the price files that include stocks that later left the market.
- **Dividend dates:** a step in the ratio of the adjusted close to the raw close, from 0.03% to 6%. A stock counts as a regular payer when it had three to five of these in the last 370 days.
- **The expected date:** the ex-date of a year before, plus 364 days, so that it is the same day of the week.
- **Open:** buy at the close of the session 10 before the expected date.
- **Close:** sell at the close of the session before the real ex-date. By then the company has declared it. When none has come, sell at the close 5 sessions after the expected date. When the ex-date comes before the purchase, there is no trade.
- **No dividend is received,** so there is no tax on it.
- **Size:** 20 places of 5% of the capital. When there are more stocks than places, the one with the highest yield over the last year comes first, because its dividend matters most to these buyers.
- **Hedge:** short SPY, IWM and IEF. One regression of the stock's returns over 5 sessions on theirs, on the last 120 sessions before the trade, gives the sizes, with none below 0.
- **Costs, one way:** 2 basis points of spread, and USD 0.005 a share with a minimum of USD 1, on a book of USD 100,000. 1 basis point for each hedge trade, and a fee of 0.5% a year on the hedge.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t of 2 or more from 2010, and a ratio above 0 from 2023.
- **Then:** a pass is repeated in the harness, and joins the pool as a new trial.

## Also reported

- **The control:** the same stocks and rule 30 sessions later, in the middle between two dividends. DV1 must earn more.
- Double costs, and the mean move on each day around the ex-date.

## Expected

About +0.4. The effect was published 13 years ago, and large stocks have the least mispricing.

## Result: it fails, because the gain is as small as the cost

Run once, from 2010, on 8,283 trades.

| Monthly | Before costs | After costs | t | Since 2018 | Since 2023 | Mean trade before costs |
| --- | --- | --- | --- | --- | --- | --- |
| **DV1** | +0.37 | **-0.10** | -0.4 | **+0.08** | -0.33 | +0.113% (error 0.055%) |
| The control, 30 sessions later | -0.29 | -0.72 | -3.0 | -0.45 | -0.43 | -0.077% (error 0.056%) |
| Double costs | +0.37 | -0.47 | -1.9 | -0.24 | -0.62 | |

- **The effect is still there.** A trade before the ex-date earns 0.19% more than the control, which is 2.4 standard errors.
- **It is too small to trade.** A round trip costs 0.11%, and the mean trade gains 0.11%.
- **The days agree.** Against SPY, a stock gains about 1 basis point a day in the ten sessions before the ex-date, and loses about 1 a day after it.

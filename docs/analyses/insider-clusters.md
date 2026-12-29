# Buying a stock after several insiders buy it (2026-12-30)

The registry's rules on insider purchases hold only the 100 largest stocks, or biotechnology stocks. Published work finds the effect mostly in small and mid-sized companies. Cohen, Malloy and Pomorski (2012) report it for purchases that aren't routine. So this page tests it on every stock with prices.

**Who pays:** a holder who sells without the news that the insiders have. The holders of small companies hear of an insider's purchase late, because few people read the filings.

## IN1, fixed before the test

No return after an insider's purchase was computed before this section was committed.

- **Purchases:** code P (open market) of common stock on form 4, filed by an officer or a director, from the SEC's insider data sets since 2008. A holder of 10% who is neither is left out. A filing more than 10 days after its last purchase is left out. Changed filings (4/A) are left out.
- **Signal:** on the day of a filing, at least **three** different insiders have filed purchases of the company within the last 30 days, and these are worth USD 100,000 or more together.
- **Stocks:** those of `shapes-that-predict.md`, with the stocks that later left the market. The price is USD 3 or more, and the median dollar volume over the last 60 days is USD 1 million or more.
- **Buy:** at the close of the first session after the filing's date. A filing can come after the close, so the same day's close isn't used.
- **Sell:** at the close 63 sessions later, or at the last price of a stock that leaves the market. There is no second purchase of a stock while it is held.
- **Size:** 2% of the capital for each stock, with at most 50 at a time, first come first served.
- **Hedge:** short IWM and SPY. The sizes come from a regression of the stock's daily returns on theirs over the last 252 sessions, with 60 or more, and no negative size.
- **Costs:** a stock pays half of the spread that `scripts/listing_spreads.py` fits, on its own dollar volume, volatility and price, and a commission of USD 0.005 a share with a minimum of USD 1, on a book of USD 100,000. A hedge pays 2 basis points a trade and 0.5% a year to borrow.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t-statistic of 2 or more on the whole sample, and a ratio above 0 from 2023.
- **Reported, but never a pass:** two insiders in place of three, a hold of 21 or 126 sessions, and the half of the stocks with the lower dollar volume.
- **Then:** if it passes, it joins the pool at a risk of 0.75% a year, and is built in the harness.

## Result of IN1: fails

| Monthly, after costs | From April 2008 | t | From 2018 | t | From 2023 |
| --- | --- | --- | --- | --- | --- |
| **IN1** | **+0.15** | **0.7** | **-0.15** | **-0.4** | **+0.25** |
| The half with the lower dollar volume | +0.56 | 2.4 | +0.21 | 0.6 | +0.53 |
| The half with the higher dollar volume | -0.12 | -0.5 | -0.20 | -0.6 | -0.28 |
| Hold of 21 sessions | -0.01 | 0.0 | -0.21 | -0.6 | +0.29 |
| Hold of 126 sessions | +0.24 | 1.1 | -0.08 | -0.3 | -0.18 |
| Two insiders | +0.10 | 0.4 | +0.00 | 0.0 | +0.42 |

- **Two of the three conditions fail.** The rule traded 2,909 times, so the test had enough events.
- **Costs aren't the reason.** Before costs, the ratio from 2018 is +0.02.
- **The effect was strong once.** 2009 gave 40% of the capital, when insiders bought after the crash. From 2011 to 2015 the rule lost each year.
- **It is in the smaller stocks, as published,** but too small there too: +0.21 from 2018. The split was at the median of the whole sample, which isn't known in advance.
- **About half of the symbols have no prices.** Most of them are very small, traded over the counter, or written in another way in the filings.

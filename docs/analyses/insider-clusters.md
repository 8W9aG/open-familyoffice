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

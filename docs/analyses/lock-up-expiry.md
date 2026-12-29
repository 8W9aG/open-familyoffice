# Selling a new stock short before its insiders can sell (2026-12-29)

After a company lists, its insiders usually can't sell for 180 days. On a known date, that limit ends and many shares can come to the market. Field and Hanka (2001) report a fall of about 1.5% in the three days around it, and Brav and Gompers (2003) a similar one. It is the same kind of source as the rights offerings, the best find of this search: **a holder who must or wants to sell, on a date that is known before.** The registry has no strategy on it.

## The rule LU1, fixed before any return is computed

- **Stocks:** each common stock whose first trading day on Alpha Vantage's lists is from June 2009 to June 2026, on a US exchange, also when it later left the market. Names of shell companies, funds, trusts, preferred shares, warrants and units are left out. 4,700 of about 5,600 have prices.
- **The date E:** the first session on or after 180 days from the first trading day. The lists don't give each company's own terms.
- **Open:** sell short at the close of the session 10 before E. The stock then needs a price of USD 5 or more, a mean dollar volume of USD 2,000,000 or more over 20 sessions, and a volatility of 25% a year or more over 60 sessions. The last limit removes shells that wait for a merger.
- **Close:** buy back at the close of the session after E.
- **Hedge:** IWM and QQQ. One regression of the stock's returns over 5 sessions on theirs, on the last 100 sessions before the trade, gives the sizes, with none below 0.
- **Size:** 5% of the capital for each short, at most 20 at a time, first come first served, in the order of the alphabet on one day.
- **Costs, one way:** half of the spread, estimated from daily prices and at least 0.1% whole, plus 5 basis points. 1 basis point for each hedge trade. A fee of 10% a year to borrow the stock.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t of 2 or more on the whole sample, and a ratio above 0 from 2023.
- **Then:** a pass is repeated in the harness, and joins the pool as a new trial.

## Also reported

- The same trade around day 120 and day 240, where no lock-up ends. New stocks fall in general, so the trade at day 180 must earn more than these.
- Double costs, and a fee of 30% a year.

## Limits known before the test

- **Some of the stocks had no lock-up:** companies split from a parent, moved from another market, or listed directly. They add noise.
- **Some lock-ups end early or in parts,** above all since 2020.
- **The real fee to borrow a new stock isn't known,** and it can be far above 10% just before the date.
- **The effect was published in 2001,** so others trade it. Expected: about +0.3.

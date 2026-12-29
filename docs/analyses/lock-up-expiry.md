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

## Result: it fails, and the lock-up isn't the cause

The rule ran once, on 1,497 trades from 2010. Then the costs were checked. The spread estimated from daily prices was compared with the measured spreads of 1,200 stocks in 2013 (SEC MIDAS). For stocks like these, the estimate had a mean of 46 basis points. The quoted spread was 19, and the spread that trades paid was 12. So the test ran again with quoted spreads fitted to the measured ones. The rule and the bar didn't change.

| Monthly | Before costs | After costs, first run | After costs, measured spreads | t | Since 2018 | Since 2023 | Mean trade before costs |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **LU1, day 180** | +0.86 | +0.10 | **+0.40** | 1.7 | **+0.44** | +0.41 | +1.55% (error 0.36%) |
| Day 120, no lock-up ends | +0.93 | +0.10 | +0.47 | 1.9 | +0.86 | +1.54 | +1.67% (error 0.36%) |
| Day 240, no lock-up ends | +0.18 | -0.73 | -0.34 | -1.4 | -0.14 | -0.42 | +0.29% (error 0.33%) |
| LU1 with a fee of 30% a year | +0.86 | -0.40 | -0.10 | -0.4 | -0.03 | +0.03 | |

- **LU1 needs +0.6 since 2018 and a t of 2, so it fails.**
- **The lock-up isn't the cause.** The same trade two months before earns as much. New stocks fall for some months after they list, and stop by about the eighth month. Ritter (1991) reports the long fall of new stocks.
- **The fee to borrow decides the size of the gain.** It was assumed to be 10% a year.
- **The same estimate of the spread was used for the micro-caps.** Their result doesn't change. None of the six rules had a t above its bar even before costs.

# LU2: one longer short in new stocks, fixed before its test (2026-12-29)

LU1 paid for a round trip to hold for 11 sessions. The fall seems to last from about the fourth month to the seventh. So this rule holds one short through that time. It was chosen after LU1 and its two controls, so it is the second trial of this family, and part of its days were seen.

- **Open:** at the close of the first session on or after day 100 from the first trading day, with LU1's limits on price, volume and volatility. **Close:** at the close of the first session on or after day 200.
- **Hedge, size and places:** as in LU1. The sizes of the hedge are set once, at the start.
- **Costs:** the quoted spread fitted to the measured ones, plus 5 basis points, one way. The fee to borrow is the mean fee on the broker's list of 27 December 2026, over the stocks that listed 90 to 200 days before and pass the limits. That mean is computed before this rule runs, and it stands in for every year.
- **Pass, all needed:**
  1. a monthly Sharpe ratio from 2018 of +0.6 or more,
  2. a t of 2.24 or more from 2010, the bar for two trials,
  3. a ratio above 0 from 2023,
  4. **on the days that nobody has seen, 122 to 164,** a mean fall per trade above 0 by two standard errors, after the hedge and before costs.
- **Then:** a pass is repeated in the harness and joins the pool as a new trial.
- **Also reported:** double the spread, and fees of 10% and 20% a year.

## Result of LU2: the fall is real, and the assumed fee decides the rest

The broker's list gave a mean fee of 15.1% a year for the 42 young stocks that pass the limits. Five of them have fees from 35% to 215%, and the median is about 2%.

| Monthly | After costs from 2010 | t | Since 2018 | Since July 2021 | Since 2023 |
| --- | --- | --- | --- | --- | --- |
| **LU2, a fee of 15.1%** | **+0.42** | **1.7** | **+0.50** | +0.90 | +0.75 |
| Double the spread | +0.35 | 1.4 | +0.43 | +0.85 | +0.69 |
| A fee of 10% | +0.64 | 2.6 | +0.69 | +1.08 | +0.91 |
| A fee of 20% | +0.20 | 0.8 | +0.31 | +0.73 | +0.58 |

- **LU2 fails.** It needs +0.6 since 2018 and a t of 2.24.
- **The unseen days pass.** From day 122 to day 164, 1,664 stocks fell by 4.1% more than their hedge, which is 7.1 standard errors. Counted by the month of the start, the mean is 2.8% and 3.3 standard errors.
- **The mean trade gains 7.0%** before costs, with an error of 1.05%, over 950 trades. It gains in each of the three periods.
- **One mean fee is a poor model.** Most of these stocks cost about 2% a year to borrow, and a few cost more than the trade can earn. A trader sees the fee before the trade and can refuse it.

# LU3: LU2 with each stock's own fee from its options, fixed before its test (2026-12-29)

A share that is dear to borrow has puts that are dear against its calls. So the options of each stock show its fee at that time. No chain of these stocks was read before this section was committed.

- **The fee:** from Alpha Vantage's chain of the session before the trade. The expiry is the one nearest to 100 days, from 30 to 200 days. The four strikes nearest to the close are used, among those where the call and the put both have a bid. For each strike, forward = strike + (call − put) × exp(rate × time), at mid prices. The fee is the rate less log(forward / close) / time. The stock's fee is the median of the strikes. At least two strikes are needed.
- **The trade:** LU2's, only in stocks that have such a fee, and only when it is 20% a year or less.
- **The charge:** each stock's own fee for the whole trade, and at least 0.5% a year.
- **Everything else** is as in LU2, with the fitted spreads.
- **Pass, all needed:** a monthly Sharpe ratio from 2018 of +0.6 or more, a t of 2.39 or more from 2010, the bar for three trials, and a ratio above 0 from 2023.
- **Also reported:** the stocks left out, with their mean fall. Twice the fees. The fee that the options show for the stocks that are on the broker's list today, as a check of the method.
- **Limits:** the fee can rise during the trade. An early exercise of a put makes the fee look a little higher than it is. Stocks that changed their ticker may have no chain.

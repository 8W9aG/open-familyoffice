# Ten random FRED signals, ten rules each

The maintainer asked for 10 random series from FRED and 10 strategies for each. This page states the 100 rules, which a commit fixed before any return was seen. The results came later.

## The draw

The list had the 3,000 most popular national US series. A series stayed if it was daily to monthly, still updated, and started by 2005. Discontinued series and series that the registry already had were left out. The seed is 20270102, with one series from each data release. The first draw had a broken filter and let in M2, which the registry has. So M2 dropped out, and the next series in the same order took its place.

## The test, fixed in advance

- **Timing:** each rule decides at a month's end. It uses only values that were published by then, and holds for a month.
- **Costs:** 5 basis points a side for a fund, 10 for a stock, and 0.5% a year for a short.
- **Measure:** the Sharpe ratio of monthly returns over bills, on the longest history of the prices.
- **Luck:** the signal is moved round in time against the returns, and the ratio is measured again at each shift. This keeps each rule's time in the market. The best of 100 is compared with the best of 100 at each shift.
- **Revisions:** the first pass uses today's values. A rule that passes must also pass on the values first published.
- **Pass:** the best-of-100 chance is 5% or less, and the ratio is above 0 in both halves.

Stock baskets hold firms that we know today, so their results look too good.

## The result

**No rule passes.** Four rules have a chance of 5% or less alone, and luck alone gives about five. The best rule's best-of-100 chance is 39%, and the limit was 5%. So we did not run the second pass on first-published values.

- **The highest ratio is +0.73.** It is rule 26, which holds QQQ near its 12-month high. Holding QQQ all the time gives +0.44. This is a known trend rule, and its best-of-100 chance is 50%.
- **The strongest against luck is rule 45**, valve makers when valve prices gain on steel. Its ratio is +0.42, its chance alone is 1% and its best-of-100 chance is 39%. Its firms are ones that we know today, so the ratio is too good.
- **Bets on the plain reading often lost.** Staffing firms, media firms, car makers and car dealers all did worse when their own data was good. That fits prices that move before the data, but it is also within luck for 100 rules.

Some tests differ from the plain reading of a rule. April receipts come out in May, so rule 83 uses the year before for May. Rule 90 does the same with February receipts in March.

In the tables, *Chance* is the share of shifts that did as well as the rule, before any correction for 100 tries.

## The rules

### Unemployment Rate - Less Than a High School Diploma, 25 Yrs. & over (`LNS14027659`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 1 | SPY, but bills when the 3-month average is 0.5 points or more above its 12-month low | 1993-02 | +0.55 | 0.22 |
| 2 | SPY when the 3-month average is below the 12-month average, else IEF | 2002-07 | +0.71 | 0.09 |
| 3 | SPY when the rate is above its 5-year average, else bills | 1997-02 | +0.34 | 0.48 |
| 4 | Staples over cyclicals when the gap to graduates widens over 6 months | 1998-12 | -0.20 | 0.85 |
| 5 | Small over large companies when the gap to graduates narrows over 6 months | 2000-05 | -0.14 | 0.64 |
| 6 | Discount shops over SPY when the rate falls over 6 months | 1999-10 | -0.08 | 0.67 |
| 7 | IEF when the rate rises faster than the overall rate over 6 months, else bills | 2002-07 | +0.25 | 0.27 |
| 8 | Fast food over cyclicals when the rate falls over 6 months | 1999-10 | -0.00 | 0.36 |
| 9 | High-yield bonds when the rate falls over 12 months, else IEF | 2007-04 | +0.30 | 0.48 |
| 10 | Staffing firms over SPY when the rate falls over 6 months | 1999-10 | -0.03 | 0.52 |

### Average Price: Chicken Legs, Bone-In (Cost per Pound/453.6 Grams) in U.S. City Average (`APU0000706212`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 11 | Chicken producers when the price rises over 3 months, else bills | 1999-10 | +0.26 | 0.89 |
| 12 | Chicken producers over SPY when the price rises over 3 months | 1999-10 | -0.16 | 0.66 |
| 13 | Chicken producers over SPY when chicken rises against corn over 6 months | 1999-10 | +0.06 | 0.31 |
| 14 | Staples over chicken producers when yearly growth is above its 5-year average | 1999-10 | +0.15 | 0.27 |
| 15 | Staples over cyclicals when chicken rises against beef over 6 months | 1998-12 | +0.11 | 0.26 |
| 16 | Discount shops over SPY when chicken rises against beef over 6 months | 1999-10 | -0.15 | 0.48 |
| 17 | Restaurants over SPY when the chicken price falls over 12 months | 1999-10 | -0.11 | 0.57 |
| 18 | DBA (farm futures) when yearly growth is above its 5-year average, else bills | 2007-01 | +0.05 | 0.45 |
| 19 | Inflation-linked over plain Treasuries when the price rises over 3 months | 2003-12 | -0.38 | 0.67 |
| 20 | Kroger over SPY when the price falls over 12 months | 1999-10 | -0.08 | 0.60 |

### NASDAQ Composite (`NASDAQCOM`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 21 | QQQ when the index is above its 10-month average, else bills | 1999-03 | +0.61 | 0.05 |
| 22 | QQQ when the index against SPY is above its 10-month average, else SPY | 1999-03 | +0.51 | 0.10 |
| 23 | QQQ when the return from 12 months to 1 month ago is positive, else IEF | 2002-07 | +0.67 | 0.46 |
| 24 | Value over growth when the index against SPY is below its 10-month average | 2000-05 | +0.01 | 0.31 |
| 25 | QQQ after a month with a fall of over 5%, else bills | 1999-03 | -0.01 | 0.87 |
| 26 | QQQ when the index is within 5% of its 12-month high, else bills | 1999-03 | +0.73 | 0.03 |
| 27 | Value over growth when 3-year growth is above its 10-year median | 2000-05 | -0.01 | 0.45 |
| 28 | QQQ when the month of daily moves is calmer than its 12-month median, else bills | 1999-03 | +0.34 | 0.39 |
| 29 | Small companies over SPY after a month when the index beat SPY | 2000-05 | -0.23 | 0.66 |
| 30 | QQQ when the index is 20% or more below its 3-year high, else bills | 1999-03 | +0.02 | 0.83 |

### Light Weight Vehicle Sales (`LTOTALNSA`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 31 | SPY when 3-month sales are above a year before, else bills | 1993-02 | +0.59 | 0.10 |
| 32 | Cyclicals over staples when 3-month sales are above a year before | 1998-12 | +0.06 | 0.30 |
| 33 | Car dealers over SPY when 3-month sales are above a year before | 1999-10 | -0.34 | 0.93 |
| 34 | Repair-part shops over SPY when 3-month sales are below a year before | 1999-10 | +0.07 | 0.23 |
| 35 | Car makers over SPY when 3-month sales are above a year before | 1999-10 | -0.36 | 0.96 |
| 36 | Car makers when 12-month sales are below their 10-year average, else bills | 1999-10 | +0.26 | 0.19 |
| 37 | Car suppliers over SPY when yearly sales growth speeds up over 3 months | 1999-10 | -0.14 | 0.64 |
| 38 | IEF when 3-month sales are below a year before, else bills | 2002-07 | +0.08 | 0.73 |
| 39 | SPY when 12-month sales are below their 10-year average, else bills | 1993-02 | +0.26 | 0.68 |
| 40 | Energy over SPY when 3-month sales are above a year before | 1998-12 | -0.19 | 0.83 |

### Producer Price Index by Industry (`PCU332911332911F`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 41 | Valve makers over SPY when yearly price growth rises over 3 months | 1999-10 | +0.05 | 0.17 |
| 42 | Valve makers when yearly price growth is above its 3-year average, else bills | 1999-10 | +0.32 | 0.80 |
| 43 | Valve makers over SPY when valve prices grow faster than all producer prices over a year | 1999-10 | +0.00 | 0.45 |
| 44 | Energy over SPY when yearly price growth is above its 3-year average | 1998-12 | +0.15 | 0.16 |
| 45 | Valve makers over SPY when valve prices gain on steel prices over 6 months | 1999-10 | +0.42 | 0.01 |
| 46 | Inflation-linked over plain Treasuries when yearly price growth is above its 3-year average | 2003-12 | -0.18 | 0.64 |
| 47 | IEF when yearly price growth falls over 6 months, else bills | 2002-07 | +0.31 | 0.15 |
| 48 | Valve makers over SPY after a month when the valve price rose | 1999-10 | -0.21 | 0.48 |
| 49 | Utilities over SPY when yearly price growth falls over 6 months | 1998-12 | -0.12 | 0.69 |
| 50 | Industrial distributors over SPY when yearly price growth rises over 3 months | 1999-10 | +0.13 | 0.11 |

### Total Assets, All Commercial Banks (`TLAACBW027SBOG`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 51 | Financials when yearly growth is below its 5-year average, else bills | 1998-12 | +0.26 | 0.36 |
| 52 | Financials over SPY when 3-year growth is below its 10-year median | 1998-12 | -0.09 | 0.65 |
| 53 | SPY when 3-month growth is above its 3-year average, else bills | 1993-02 | +0.56 | 0.15 |
| 54 | IEF when 3-month growth is 1.5 deviations above its 5-year average, else bills | 2002-07 | +0.29 | 0.10 |
| 55 | Small companies over SPY when yearly growth rises over 6 months | 2000-05 | -0.27 | 0.89 |
| 56 | Corporate over Treasury bonds when yearly growth rises over 6 months | 2002-07 | -0.14 | 0.55 |
| 57 | Gold when yearly growth is above its 5-year average, else bills | 2004-11 | +0.18 | 0.83 |
| 58 | TLT when yearly growth falls over 6 months, else bills | 2002-07 | +0.03 | 0.73 |
| 59 | Property when 3-year growth is below its 10-year median, else bills | 2004-09 | +0.45 | 0.16 |
| 60 | Emerging markets over SPY when 1-month growth is above its 12-month average | 2003-04 | -0.57 | 0.97 |

### Job Openings: Information (`JTU5100JOL`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 61 | Software over SPY when 3-month openings are above a year before | 2001-07 | -0.26 | 0.91 |
| 62 | SPY over software when yearly growth is above its 5-year average | 2006-02 | +0.36 | 0.05 |
| 63 | QQQ over SPY when the sector gains share of all openings over a year | 2001-05 | -0.02 | 0.29 |
| 64 | QQQ when openings are below their 5-year average, else bills | 2006-02 | +0.49 | 0.50 |
| 65 | Media firms over SPY when 3-month openings are above a year before | 2001-05 | -0.45 | 0.98 |
| 66 | Telecoms over SPY when 3-month openings are below a year before | 2001-05 | -0.23 | 0.88 |
| 67 | IEF when 3-month openings are below a year before, else bills | 2002-07 | -0.02 | 0.86 |
| 68 | Staffing firms over SPY when 3-month openings are above a year before | 2001-05 | -0.53 | 1.00 |
| 69 | Growth over value when 3-month openings are above a year before | 2001-05 | -0.00 | 0.35 |
| 70 | Software when 3-month openings are 25% or more below a year before, else bills | 2001-07 | +0.20 | 0.51 |

### Research Consumer Price Index: Housing (`CPIEHOUSE`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 71 | Apartment owners over all property when yearly growth rises over 6 months | 2000-06 | +0.19 | 0.09 |
| 72 | IEF when yearly growth falls over 6 months, else bills | 2002-07 | +0.20 | 0.42 |
| 73 | Home builders over SPY when yearly growth falls over 6 months | 1999-10 | +0.04 | 0.32 |
| 74 | Inflation-linked over plain Treasuries when house prices grow faster than housing inflation | 2003-12 | -0.11 | 0.46 |
| 75 | TLT when house prices grow slower than housing inflation, else bills | 2002-07 | +0.15 | 0.45 |
| 76 | Gold when yearly growth is above its 5-year average, else bills | 2004-11 | +0.23 | 0.93 |
| 77 | Staples over cyclicals when housing inflation is above wage growth | 1998-12 | -0.08 | 0.62 |
| 78 | SPY when yearly growth falls over 6 months, else bills | 1993-02 | +0.46 | 0.29 |
| 79 | Property over SPY when 3-month growth is above the yearly rate | 2000-06 | -0.29 | 0.86 |
| 80 | Financials over utilities when yearly growth rises over 6 months | 1998-12 | -0.29 | 0.93 |

### Total Federal Receipts (`MTSR133FMS`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 81 | SPY when 12-month receipts are above a year before, else bills | 1993-02 | +0.52 | 0.34 |
| 82 | Cyclicals over staples when 3-month growth is above 12-month growth | 1998-12 | -0.14 | 0.65 |
| 83 | SPY, but bills in May and June after April receipts above a year before | 1993-02 | +0.50 | 0.63 |
| 84 | SPY, but bills in the four months with quarterly tax dates | 1993-02 | +0.41 | 0.59 |
| 85 | TLT when 12-month receipts grow faster than 6 months before, else bills | 2002-07 | -0.01 | 0.81 |
| 86 | Gold when 12-month growth falls over 6 months, else bills | 2004-11 | +0.41 | 0.43 |
| 87 | Small companies over SPY when 12-month growth rises over 6 months | 2000-05 | +0.05 | 0.25 |
| 88 | SPY over other developed markets when 12-month growth rises over 6 months | 2001-08 | -0.27 | 0.81 |
| 89 | Treasury over corporate bonds when 12-month growth falls over 6 months | 2002-07 | -0.17 | 0.55 |
| 90 | Discount shops over SPY in March and April after weaker February receipts, else bills | 1999-10 | +0.04 | 0.51 |

### 10-Year Real Interest Rate (`REAINTRATREARAT10Y`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 91 | Gold when the real rate falls over 3 months, else bills | 2004-11 | +0.36 | 0.42 |
| 92 | Silver over gold when the real rate falls over 3 months | 2006-04 | +0.24 | 0.09 |
| 93 | Inflation-linked bonds when the real rate is above its 10-year average, else bills | 2003-12 | -0.25 | 0.99 |
| 94 | Value over growth when the real rate rises over 3 months | 2000-05 | +0.18 | 0.09 |
| 95 | Financials over utilities when the real rate rises over 3 months | 1998-12 | -0.09 | 0.58 |
| 96 | IEF when the real rate is 1 deviation above its 5-year average, else bills | 2002-07 | +0.05 | 0.67 |
| 97 | QQQ over SPY when the real rate falls over 3 months | 1999-03 | +0.04 | 0.24 |
| 98 | Property when the real rate falls over 3 months, else bills | 2000-06 | +0.06 | 0.94 |
| 99 | Gold, metals and farm futures when the real rate is below 0.5%, else bills | 2004-11 | +0.01 | 0.80 |
| 100 | Emerging markets over SPY when the real rate falls over 3 months | 2003-04 | -0.18 | 0.68 |

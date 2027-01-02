# Ten random FRED signals, ten rules each

The maintainer asked for 10 random series from FRED and 10 strategies for each. This page states the 100 rules. It was committed before any return was seen.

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

## The rules

### Unemployment Rate - Less Than a High School Diploma, 25 Yrs. & over (`LNS14027659`)

| No. | Rule |
| --- | --- |
| 1 | SPY, but bills when the 3-month average is 0.5 points or more above its 12-month low |
| 2 | SPY when the 3-month average is below the 12-month average, else IEF |
| 3 | SPY when the rate is above its 5-year average, else bills |
| 4 | Staples over cyclicals when the gap to graduates widens over 6 months |
| 5 | Small over large companies when the gap to graduates narrows over 6 months |
| 6 | Discount shops over SPY when the rate falls over 6 months |
| 7 | IEF when the rate rises faster than the overall rate over 6 months, else bills |
| 8 | Fast food over cyclicals when the rate falls over 6 months |
| 9 | High-yield bonds when the rate falls over 12 months, else IEF |
| 10 | Staffing firms over SPY when the rate falls over 6 months |

### Average Price: Chicken Legs, Bone-In (Cost per Pound/453.6 Grams) in U.S. City Average (`APU0000706212`)

| No. | Rule |
| --- | --- |
| 11 | Chicken producers when the price rises over 3 months, else bills |
| 12 | Chicken producers over SPY when the price rises over 3 months |
| 13 | Chicken producers over SPY when chicken rises against corn over 6 months |
| 14 | Staples over chicken producers when yearly growth is above its 5-year average |
| 15 | Staples over cyclicals when chicken rises against beef over 6 months |
| 16 | Discount shops over SPY when chicken rises against beef over 6 months |
| 17 | Restaurants over SPY when the chicken price falls over 12 months |
| 18 | DBA (farm futures) when yearly growth is above its 5-year average, else bills |
| 19 | Inflation-linked over plain Treasuries when the price rises over 3 months |
| 20 | Kroger over SPY when the price falls over 12 months |

### NASDAQ Composite (`NASDAQCOM`)

| No. | Rule |
| --- | --- |
| 21 | QQQ when the index is above its 10-month average, else bills |
| 22 | QQQ when the index against SPY is above its 10-month average, else SPY |
| 23 | QQQ when the return from 12 months to 1 month ago is positive, else IEF |
| 24 | Value over growth when the index against SPY is below its 10-month average |
| 25 | QQQ after a month with a fall of over 5%, else bills |
| 26 | QQQ when the index is within 5% of its 12-month high, else bills |
| 27 | Value over growth when 3-year growth is above its 10-year median |
| 28 | QQQ when the month of daily moves is calmer than its 12-month median, else bills |
| 29 | Small companies over SPY after a month when the index beat SPY |
| 30 | QQQ when the index is 20% or more below its 3-year high, else bills |

### Light Weight Vehicle Sales (`LTOTALNSA`)

| No. | Rule |
| --- | --- |
| 31 | SPY when 3-month sales are above a year before, else bills |
| 32 | Cyclicals over staples when 3-month sales are above a year before |
| 33 | Car dealers over SPY when 3-month sales are above a year before |
| 34 | Repair-part shops over SPY when 3-month sales are below a year before |
| 35 | Car makers over SPY when 3-month sales are above a year before |
| 36 | Car makers when 12-month sales are below their 10-year average, else bills |
| 37 | Car suppliers over SPY when yearly sales growth speeds up over 3 months |
| 38 | IEF when 3-month sales are below a year before, else bills |
| 39 | SPY when 12-month sales are below their 10-year average, else bills |
| 40 | Energy over SPY when 3-month sales are above a year before |

### Producer Price Index by Industry (`PCU332911332911F`)

| No. | Rule |
| --- | --- |
| 41 | Valve makers over SPY when yearly price growth rises over 3 months |
| 42 | Valve makers when yearly price growth is above its 3-year average, else bills |
| 43 | Valve makers over SPY when valve prices grow faster than all producer prices over a year |
| 44 | Energy over SPY when yearly price growth is above its 3-year average |
| 45 | Valve makers over SPY when valve prices gain on steel prices over 6 months |
| 46 | Inflation-linked over plain Treasuries when yearly price growth is above its 3-year average |
| 47 | IEF when yearly price growth falls over 6 months, else bills |
| 48 | Valve makers over SPY after a month when the valve price rose |
| 49 | Utilities over SPY when yearly price growth falls over 6 months |
| 50 | Industrial distributors over SPY when yearly price growth rises over 3 months |

### Total Assets, All Commercial Banks (`TLAACBW027SBOG`)

| No. | Rule |
| --- | --- |
| 51 | Financials when yearly growth is below its 5-year average, else bills |
| 52 | Financials over SPY when 3-year growth is below its 10-year median |
| 53 | SPY when 3-month growth is above its 3-year average, else bills |
| 54 | IEF when 3-month growth is 1.5 deviations above its 5-year average, else bills |
| 55 | Small companies over SPY when yearly growth rises over 6 months |
| 56 | Corporate over Treasury bonds when yearly growth rises over 6 months |
| 57 | Gold when yearly growth is above its 5-year average, else bills |
| 58 | TLT when yearly growth falls over 6 months, else bills |
| 59 | Property when 3-year growth is below its 10-year median, else bills |
| 60 | Emerging markets over SPY when 1-month growth is above its 12-month average |

### Job Openings: Information (`JTU5100JOL`)

| No. | Rule |
| --- | --- |
| 61 | Software over SPY when 3-month openings are above a year before |
| 62 | SPY over software when yearly growth is above its 5-year average |
| 63 | QQQ over SPY when the sector gains share of all openings over a year |
| 64 | QQQ when openings are below their 5-year average, else bills |
| 65 | Media firms over SPY when 3-month openings are above a year before |
| 66 | Telecoms over SPY when 3-month openings are below a year before |
| 67 | IEF when 3-month openings are below a year before, else bills |
| 68 | Staffing firms over SPY when 3-month openings are above a year before |
| 69 | Growth over value when 3-month openings are above a year before |
| 70 | Software when 3-month openings are 25% or more below a year before, else bills |

### Research Consumer Price Index: Housing (`CPIEHOUSE`)

| No. | Rule |
| --- | --- |
| 71 | Apartment owners over all property when yearly growth rises over 6 months |
| 72 | IEF when yearly growth falls over 6 months, else bills |
| 73 | Home builders over SPY when yearly growth falls over 6 months |
| 74 | Inflation-linked over plain Treasuries when house prices grow faster than housing inflation |
| 75 | TLT when house prices grow slower than housing inflation, else bills |
| 76 | Gold when yearly growth is above its 5-year average, else bills |
| 77 | Staples over cyclicals when housing inflation is above wage growth |
| 78 | SPY when yearly growth falls over 6 months, else bills |
| 79 | Property over SPY when 3-month growth is above the yearly rate |
| 80 | Financials over utilities when yearly growth rises over 6 months |

### Total Federal Receipts (`MTSR133FMS`)

| No. | Rule |
| --- | --- |
| 81 | SPY when 12-month receipts are above a year before, else bills |
| 82 | Cyclicals over staples when 3-month growth is above 12-month growth |
| 83 | SPY, but bills in May and June after April receipts above a year before |
| 84 | SPY, but bills in the four months with quarterly tax dates |
| 85 | TLT when 12-month receipts grow faster than 6 months before, else bills |
| 86 | Gold when 12-month growth falls over 6 months, else bills |
| 87 | Small companies over SPY when 12-month growth rises over 6 months |
| 88 | SPY over other developed markets when 12-month growth rises over 6 months |
| 89 | Treasury over corporate bonds when 12-month growth falls over 6 months |
| 90 | Discount shops over SPY in March and April after weaker February receipts, else bills |

### 10-Year Real Interest Rate (`REAINTRATREARAT10Y`)

| No. | Rule |
| --- | --- |
| 91 | Gold when the real rate falls over 3 months, else bills |
| 92 | Silver over gold when the real rate falls over 3 months |
| 93 | Inflation-linked bonds when the real rate is above its 10-year average, else bills |
| 94 | Value over growth when the real rate rises over 3 months |
| 95 | Financials over utilities when the real rate rises over 3 months |
| 96 | IEF when the real rate is 1 deviation above its 5-year average, else bills |
| 97 | QQQ over SPY when the real rate falls over 3 months |
| 98 | Property when the real rate falls over 3 months, else bills |
| 99 | Gold, metals and farm futures when the real rate is below 0.5%, else bills |
| 100 | Emerging markets over SPY when the real rate falls over 3 months |

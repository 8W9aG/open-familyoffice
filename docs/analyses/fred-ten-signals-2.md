# Ten more random FRED signals, ten rules each

The maintainer asked for a second draw like [the first one](fred-ten-signals.md). This page states rules 101 to 200. A commit fixed them before any of their returns was seen.

## The draw

It goes on down the same random order, with the same filters. It takes one series from each data release that the first draw did not use.

The draw gave the Fed's gold certificate account. That account almost never changes, because the law fixes its price. We kept it, because to drop it would be to choose. Its rules use the market value of that gold against the Fed's other accounts.

## The test, fixed in advance

The timing, costs, measure and shifts are those of the first draw. One thing is stricter: the best-of-many chance now counts all 200 rules. A rule passes when that chance is 5% or less and its ratio is above 0 in both halves. It must also pass on the values first published.

Stock baskets hold firms that we know today, so their results look too good.

## The result

**No rule passes.** Three of these rules have a chance of 5% or less alone, and luck alone gives about five. Over both draws it is 7 of 200, and luck gives about 10.

- **The highest ratio is +0.66.** It is rule 152, which holds gold while gold rises faster than the Fed's assets. Holding gold all the time gives +0.51. In effect it follows gold's trend.
- **The strongest against luck is rule 135**, building suppliers when fewer finished homes wait for a buyer. Its ratio is +0.39, its chance alone is 1% and its best-of-200 chance is 78%.

**All the rules together don't help either.** This check was not part of the plan. It weighs each rule by its past volatility, from 2005 to November 2026.

| What is held | Sharpe | Left after SPY |
| --- | --- | --- |
| SPY | +0.60 | |
| All 200 rules | +0.41 | -0.12 |
| The 88 rules that hold a fund, switch or wait in bills | +0.61 | +0.20 |
| The 112 long-short rules | -0.49 | -0.52 |
| The best 10 on past results, chosen each month | +0.50 | +0.12 |

*Left after SPY* is the ratio of the part that SPY doesn't explain. No part above zero has a t-statistic over 1.

## The exact rules

[fred-random-signals.jsonl](fred-random-signals.jsonl) has one line for each of these 200 rules and the 100 of [the third draw](fred-ten-signals-3.md). It gives the condition, the FRED series, the holdings and the results. In a condition, each value is the latest one published by the month's end:

- `g(x, k)` is the growth over `k` months, and `d(x, k)` is the change.
- `gs(x, k)` is the growth of a `k`-month sum over the same months a year before.
- `m3` and `m12` are averages over 3 and 12 months, and `z(x, k)` is the distance from a `k`-month average in deviations.
- `SP` and `GP` are the closes of SPY and GLD. `NV` is the deviation of a month's daily moves in the Nasdaq index.
- `MO` is the month held. `APR` and `FEB` are the yearly growth of the last published April and February receipts.

## The rules

### 6-Month Treasury Bill Secondary Market Rate, Discount Basis (`DTB6`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 101 | SPY when the bill rate is below its 12-month average, else bills | 1993-02 | +0.45 | 0.38 |
| 102 | TLT when the bill rate is below its 12-month average, else bills | 2002-07 | +0.16 | 0.45 |
| 103 | Banks over SPY when the 10-year yield less the bill rate widens over 6 months | 2005-11 | -0.10 | 0.61 |
| 104 | IEF when the bill rate is below the Fed funds rate, else bills | 2002-07 | +0.19 | 0.42 |
| 105 | SPY when the bill rate is below the Fed funds rate by over 0.25 points, else QQQ | 1999-03 | +0.51 | 0.10 |
| 106 | Small companies over SPY when the bill rate falls over 6 months | 2000-05 | +0.15 | 0.10 |
| 107 | Gold when the bill rate less yearly inflation is below zero, else bills | 2004-11 | +0.23 | 0.91 |
| 108 | SPY when the 10-year yield is above the bill rate, else bills | 1993-02 | +0.51 | 0.65 |
| 109 | Utilities over SPY when the bill rate falls over 3 months | 1998-12 | -0.03 | 0.42 |
| 110 | Value over growth when the bill rate is above its 5-year average | 2000-05 | -0.18 | 0.73 |

### New Privately-Owned Housing Units Authorized in Permit-Issuing Places: Total Units (`PERMIT`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 111 | SPY when 3-month permits are above a year before, else bills | 1993-02 | +0.49 | 0.38 |
| 112 | Home builders over SPY when 3-month permits are above a year before | 1999-10 | +0.13 | 0.39 |
| 113 | Home builders when 12-month permits are below their 10-year average, else bills | 1999-10 | +0.11 | 0.91 |
| 114 | Building suppliers over SPY when 3-month permits beat the 12-month average | 1999-10 | +0.01 | 0.58 |
| 115 | SPY when the 12-month swing in permit growth is below its 5-year average, else bills | 1993-02 | +0.47 | 0.33 |
| 116 | IEF when 3-month permits are 10% or more below a year before, else bills | 2002-07 | +0.16 | 0.49 |
| 117 | Banks over SPY when 3-month permits are above a year before | 2005-11 | +0.11 | 0.18 |
| 118 | Home-improvement shops over SPY when 12-month permits are above the year before | 1999-10 | +0.07 | 0.41 |
| 119 | Cyclicals over staples when 3-month permits beat the 12-month average | 1998-12 | +0.08 | 0.32 |
| 120 | Property when permits are below their 5-year average, else bills | 2000-06 | +0.18 | 0.66 |

### Disposable Personal Income: Per capita: Current dollars (`A229RC0`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 121 | SPY when real yearly income growth is positive, else bills | 1993-02 | +0.65 | 0.06 |
| 122 | Cyclicals over staples when real 6-month income growth is positive | 1998-12 | +0.18 | 0.20 |
| 123 | Restaurants over SPY when yearly income growth rises over 6 months | 1999-10 | +0.04 | 0.27 |
| 124 | Hotels, cruises and parks over SPY when real 6-month income growth is positive | 1999-10 | +0.04 | 0.66 |
| 125 | SPY when yearly income growth is below its 5-year average, else bills | 1993-02 | +0.22 | 0.87 |
| 126 | Off-price shops over SPY when real 6-month income growth is negative | 1999-10 | -0.06 | 0.12 |
| 127 | Card firms over SPY when yearly income growth is above 4% | 1999-10 | -0.01 | 0.37 |
| 128 | IEF when yearly income growth falls over 6 months, else bills | 2002-07 | +0.12 | 0.62 |
| 129 | SPY after the saving rate rises over 6 months, else bills | 1993-02 | +0.37 | 0.53 |
| 130 | Inflation-linked over plain Treasuries when yearly income growth is above its 5-year average | 2003-12 | -0.27 | 0.70 |

### New Houses for Sale by Stage of Construction, Completed (`NHFSEPCS`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 131 | Home builders over SPY when completed homes for sale fall over 6 months | 1999-10 | +0.04 | 0.24 |
| 132 | Home builders when completed homes are below their 5-year average, else bills | 2004-02 | +0.36 | 0.22 |
| 133 | SPY when completed homes are less than 25% above a year before, else bills | 2000-02 | +0.34 | 0.75 |
| 134 | Home builders over SPY when completed homes in months of sales fall over 6 months | 1999-10 | -0.05 | 0.47 |
| 135 | Building suppliers over SPY when completed homes fall over 6 months | 1999-10 | +0.39 | 0.01 |
| 136 | TLT when completed homes rise over 12 months, else bills | 2002-07 | +0.26 | 0.15 |
| 137 | Banks over SPY when completed homes fall over 12 months | 2005-11 | +0.12 | 0.23 |
| 138 | Apartment and other property over home builders when completed homes rise over 6 months | 2000-06 | -0.08 | 0.52 |
| 139 | Home-improvement shops over SPY when completed homes rise over 6 months | 1999-10 | -0.41 | 1.00 |
| 140 | Home builders after completed homes reach a 5-year high within 12 months, else bills | 2004-02 | +0.11 | 0.90 |

### KC Fed Labor Market Conditions Index, Momentum Indicator (`FRBKCLMCIM`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 141 | SPY when the momentum index is above zero, else bills | 1993-02 | +0.62 | 0.07 |
| 142 | SPY when the momentum index rises over 3 months, else IEF | 2002-07 | +0.21 | 0.91 |
| 143 | SPY when the momentum index is 1 or more below zero, else bills | 1993-02 | +0.03 | 0.79 |
| 144 | Small companies over SPY when the momentum index rises over 3 months | 2000-05 | -0.28 | 0.78 |
| 145 | High-yield bonds when the momentum index is above zero, else IEF | 2007-04 | +0.33 | 0.38 |
| 146 | Cyclicals over staples when the momentum index is above its 12-month average | 1998-12 | +0.12 | 0.17 |
| 147 | IEF when the momentum index is below its 12-month average, else bills | 2002-07 | +0.18 | 0.46 |
| 148 | Staffing firms over SPY when the momentum index rises over 3 months | 1999-10 | -0.17 | 0.68 |
| 149 | Financials over utilities when the momentum index is above zero | 1998-12 | +0.07 | 0.28 |
| 150 | Value over growth when the momentum index rises over 6 months | 2000-05 | +0.22 | 0.03 |

### Assets: Other: Gold Certificate Account: Wednesday Level (`WGCAL`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 151 | Gold when its cover of the Fed assets is below the 5-year average, else bills | 2007-12 | +0.23 | 0.82 |
| 152 | Gold when its cover of the Fed assets rises over 6 months, else bills | 2004-11 | +0.66 | 0.02 |
| 153 | Gold when Fed assets grow against the gold certificates over 3 months, else bills | 2004-11 | +0.14 | 0.96 |
| 154 | SPY when Fed assets grow against the gold certificates over 3 months, else bills | 2003-03 | +0.41 | 0.69 |
| 155 | Silver over gold when gold cover rises over 6 months | 2006-04 | +0.23 | 0.14 |
| 156 | TLT when Fed assets shrink against the gold certificates over 6 months, else bills | 2003-06 | -0.04 | 0.74 |
| 157 | Gold over inflation-linked bonds when currency grows over 5% a year against the certificates | 2004-11 | -0.50 | 1.00 |
| 158 | Gold in the 3 months after the certificate account changes, else bills | 2004-11 | +0.14 | 0.49 |
| 159 | Emerging markets over SPY when Fed assets grow against the certificates over 6 months | 2003-06 | +0.11 | 0.25 |
| 160 | SPY over gold when gold cover is above its 5-year average | 2007-12 | -0.28 | 0.88 |

### Total Construction Spending: Health Care in the United States (`TLHLTHCONS`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 161 | Hospitals over health care when yearly spending growth is below its 5-year average | 2007-03 | +0.02 | 0.39 |
| 162 | Health property over all property when yearly spending is falling | 2002-06 | -0.55 | 0.88 |
| 163 | Hospital equipment firms over health care when yearly spending growth is positive | 2002-06 | +0.12 | 0.43 |
| 164 | Building contractors over SPY when yearly spending growth rises over 6 months | 2002-09 | +0.01 | 0.33 |
| 165 | Health care over SPY when health building outgrows all building over a year | 2003-03 | -0.17 | 0.73 |
| 166 | Hospitals over SPY when yearly spending growth rises over 6 months | 2002-09 | -0.33 | 0.95 |
| 167 | Health property when yearly spending is falling, else bills | 2002-06 | +0.33 | 0.27 |
| 168 | Biotech over health care when yearly spending growth is below its 5-year average | 2007-03 | -0.02 | 0.37 |
| 169 | Health insurers over hospitals when yearly spending growth is above its 5-year average | 2007-03 | +0.01 | 0.44 |
| 170 | Health care when yearly spending growth is above 5%, else bills | 2002-06 | +0.05 | 1.00 |

### Consumer Price Index for All Urban Consumers: Commodities Less Food and Energy Commodities in U.S. City Average (`CUSR0000SACL1E`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 171 | IEF when yearly goods inflation falls over 6 months, else bills | 2002-07 | +0.02 | 0.90 |
| 172 | SPY when yearly goods inflation is below 1%, else bills | 1993-02 | +0.30 | 0.97 |
| 173 | Department shops over SPY when yearly goods inflation rises over 6 months | 1999-10 | -0.05 | 0.50 |
| 174 | Clothing makers over SPY when yearly goods inflation is positive | 1999-10 | -0.12 | 0.73 |
| 175 | Inflation-linked over plain Treasuries when 3-month goods inflation is above the yearly rate | 2003-12 | -0.46 | 0.83 |
| 176 | Cyclicals over staples when goods prices rise slower than services prices by over 2 points | 1998-12 | +0.21 | 0.08 |
| 177 | Gold when yearly goods inflation is above its 5-year average, else bills | 2004-11 | +0.45 | 0.24 |
| 178 | Car makers over SPY when 3-month goods inflation is above the yearly rate | 1999-10 | -0.05 | 0.46 |
| 179 | Value over growth when yearly goods inflation rises over 6 months | 2000-05 | +0.19 | 0.11 |
| 180 | TLT when goods prices fall over a year, else bills | 2002-07 | +0.17 | 0.34 |

### Fitted Yield on a 1 Year Zero Coupon Bond (`THREEFY1`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 181 | IEF when the 1-year yield is below its 12-month average, else bills | 2002-07 | +0.21 | 0.37 |
| 182 | SPY when the 1-year yield is above the Fed funds rate, else bills | 1993-02 | +0.48 | 0.39 |
| 183 | IEF when the 1-year yield is 0.25 points or more below the Fed funds rate, else bills | 2002-07 | +0.01 | 0.63 |
| 184 | TLT when the 10-year less the 1-year fitted yield is above its 5-year average, else bills | 2002-07 | +0.12 | 0.54 |
| 185 | Banks over SPY when the 10-year less the 1-year fitted yield widens over 6 months | 2005-11 | -0.33 | 0.92 |
| 186 | Growth over value when the 1-year yield falls over 6 months | 2000-05 | +0.12 | 0.20 |
| 187 | SPY when the 1-year yield has not risen over 1 point in 12 months, else bills | 1993-02 | +0.57 | 0.19 |
| 188 | Property over SPY when the 1-year yield falls over 6 months | 2000-06 | -0.29 | 0.88 |
| 189 | IEF when the 1-year forward rate in one year is above the 1-year yield, else bills | 2002-07 | +0.25 | 0.39 |
| 190 | Emerging markets over SPY when the 1-year yield falls over 6 months | 2003-04 | +0.06 | 0.30 |

### Retail Sales: Hobby, Toy, and Game Stores (`MRTSSM45112USN`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 191 | Toy makers over SPY when 3-month sales are above a year before | 1999-10 | +0.12 | 0.23 |
| 192 | Toy makers when 12-month sales are above the year before, else bills | 1999-10 | +0.11 | 0.92 |
| 193 | GameStop over SPY when 3-month sales are above a year before | 2002-02 | +0.16 | 0.48 |
| 194 | Cyclicals over staples when toy shops outgrow all retail over a year | 1998-12 | -0.22 | 0.70 |
| 195 | SPY when 3-month sales are above a year before, else bills | 1993-02 | +0.45 | 0.53 |
| 196 | Hotels, cruises and parks over SPY when toy shops lose ground to all retail | 1999-10 | +0.27 | 0.11 |
| 197 | Toy makers over SPY when yearly sales growth speeds up over 3 months | 1999-10 | -0.28 | 0.88 |
| 198 | Department shops over SPY when 3-month sales are above a year before | 1999-10 | -0.20 | 0.84 |
| 199 | Amazon over toy makers when toy shops lose ground to all retail | 1999-10 | +0.04 | 0.58 |
| 200 | IEF when 3-month sales are below a year before, else bills | 2002-07 | +0.10 | 0.62 |

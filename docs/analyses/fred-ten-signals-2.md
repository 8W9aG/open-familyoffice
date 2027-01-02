# Ten more random FRED signals, ten rules each

The maintainer asked for a second draw like [the first one](fred-ten-signals.md). This page states rules 101 to 200. A commit fixed them before any of their returns was seen.

## The draw

It goes on down the same random order, with the same filters. It takes one series from each data release that the first draw did not use.

The draw gave the Fed's gold certificate account. That account almost never changes, because the law fixes its price. We kept it, because to drop it would be to choose. Its rules use the market value of that gold against the Fed's other accounts.

## The test, fixed in advance

The timing, costs, measure and shifts are those of the first draw. One thing is stricter: the best-of-many chance now counts all 200 rules. A rule passes when that chance is 5% or less, its ratio is above 0 in both halves, and it also passes on the values first published.

Stock baskets hold firms that we know today, so their results look too good.

## The rules

### 6-Month Treasury Bill Secondary Market Rate, Discount Basis (`DTB6`)

| No. | Rule |
| --- | --- |
| 101 | SPY when the bill rate is below its 12-month average, else bills |
| 102 | TLT when the bill rate is below its 12-month average, else bills |
| 103 | Banks over SPY when the 10-year yield less the bill rate widens over 6 months |
| 104 | IEF when the bill rate is below the Fed funds rate, else bills |
| 105 | SPY when the bill rate is below the Fed funds rate by over 0.25 points, else QQQ |
| 106 | Small companies over SPY when the bill rate falls over 6 months |
| 107 | Gold when the bill rate less yearly inflation is below zero, else bills |
| 108 | SPY when the 10-year yield is above the bill rate, else bills |
| 109 | Utilities over SPY when the bill rate falls over 3 months |
| 110 | Value over growth when the bill rate is above its 5-year average |

### New Privately-Owned Housing Units Authorized in Permit-Issuing Places: Total Units (`PERMIT`)

| No. | Rule |
| --- | --- |
| 111 | SPY when 3-month permits are above a year before, else bills |
| 112 | Home builders over SPY when 3-month permits are above a year before |
| 113 | Home builders when 12-month permits are below their 10-year average, else bills |
| 114 | Building suppliers over SPY when 3-month permits beat the 12-month average |
| 115 | SPY when the 12-month swing in permit growth is below its 5-year average, else bills |
| 116 | IEF when 3-month permits are 10% or more below a year before, else bills |
| 117 | Banks over SPY when 3-month permits are above a year before |
| 118 | Home-improvement shops over SPY when 12-month permits are above the year before |
| 119 | Cyclicals over staples when 3-month permits beat the 12-month average |
| 120 | Property when permits are below their 5-year average, else bills |

### Disposable Personal Income: Per capita: Current dollars (`A229RC0`)

| No. | Rule |
| --- | --- |
| 121 | SPY when real yearly income growth is positive, else bills |
| 122 | Cyclicals over staples when real 6-month income growth is positive |
| 123 | Restaurants over SPY when yearly income growth rises over 6 months |
| 124 | Hotels, cruises and parks over SPY when real 6-month income growth is positive |
| 125 | SPY when yearly income growth is below its 5-year average, else bills |
| 126 | Off-price shops over SPY when real 6-month income growth is negative |
| 127 | Card firms over SPY when yearly income growth is above 4% |
| 128 | IEF when yearly income growth falls over 6 months, else bills |
| 129 | SPY after the saving rate rises over 6 months, else bills |
| 130 | Inflation-linked over plain Treasuries when yearly income growth is above its 5-year average |

### New Houses for Sale by Stage of Construction, Completed (`NHFSEPCS`)

| No. | Rule |
| --- | --- |
| 131 | Home builders over SPY when completed homes for sale fall over 6 months |
| 132 | Home builders when completed homes are below their 5-year average, else bills |
| 133 | SPY when completed homes are less than 25% above a year before, else bills |
| 134 | Home builders over SPY when completed homes in months of sales fall over 6 months |
| 135 | Building suppliers over SPY when completed homes fall over 6 months |
| 136 | TLT when completed homes rise over 12 months, else bills |
| 137 | Banks over SPY when completed homes fall over 12 months |
| 138 | Apartment and other property over home builders when completed homes rise over 6 months |
| 139 | Home-improvement shops over SPY when completed homes rise over 6 months |
| 140 | Home builders after completed homes reach a 5-year high within 12 months, else bills |

### KC Fed Labor Market Conditions Index, Momentum Indicator (`FRBKCLMCIM`)

| No. | Rule |
| --- | --- |
| 141 | SPY when the momentum index is above zero, else bills |
| 142 | SPY when the momentum index rises over 3 months, else IEF |
| 143 | SPY when the momentum index is 1 or more below zero, else bills |
| 144 | Small companies over SPY when the momentum index rises over 3 months |
| 145 | High-yield bonds when the momentum index is above zero, else IEF |
| 146 | Cyclicals over staples when the momentum index is above its 12-month average |
| 147 | IEF when the momentum index is below its 12-month average, else bills |
| 148 | Staffing firms over SPY when the momentum index rises over 3 months |
| 149 | Financials over utilities when the momentum index is above zero |
| 150 | Value over growth when the momentum index rises over 6 months |

### Assets: Other: Gold Certificate Account: Wednesday Level (`WGCAL`)

| No. | Rule |
| --- | --- |
| 151 | Gold when its cover of the Fed assets is below the 5-year average, else bills |
| 152 | Gold when its cover of the Fed assets rises over 6 months, else bills |
| 153 | Gold when Fed assets grow against the gold certificates over 3 months, else bills |
| 154 | SPY when Fed assets grow against the gold certificates over 3 months, else bills |
| 155 | Silver over gold when gold cover rises over 6 months |
| 156 | TLT when Fed assets shrink against the gold certificates over 6 months, else bills |
| 157 | Gold over inflation-linked bonds when currency grows over 5% a year against the certificates |
| 158 | Gold in the 3 months after the certificate account changes, else bills |
| 159 | Emerging markets over SPY when Fed assets grow against the certificates over 6 months |
| 160 | SPY over gold when gold cover is above its 5-year average |

### Total Construction Spending: Health Care in the United States (`TLHLTHCONS`)

| No. | Rule |
| --- | --- |
| 161 | Hospitals over health care when yearly spending growth is below its 5-year average |
| 162 | Health property over all property when yearly spending is falling |
| 163 | Hospital equipment firms over health care when yearly spending growth is positive |
| 164 | Building contractors over SPY when yearly spending growth rises over 6 months |
| 165 | Health care over SPY when health building outgrows all building over a year |
| 166 | Hospitals over SPY when yearly spending growth rises over 6 months |
| 167 | Health property when yearly spending is falling, else bills |
| 168 | Biotech over health care when yearly spending growth is below its 5-year average |
| 169 | Health insurers over hospitals when yearly spending growth is above its 5-year average |
| 170 | Health care when yearly spending growth is above 5%, else bills |

### Consumer Price Index for All Urban Consumers: Commodities Less Food and Energy Commodities in U.S. City Average (`CUSR0000SACL1E`)

| No. | Rule |
| --- | --- |
| 171 | IEF when yearly goods inflation falls over 6 months, else bills |
| 172 | SPY when yearly goods inflation is below 1%, else bills |
| 173 | Department shops over SPY when yearly goods inflation rises over 6 months |
| 174 | Clothing makers over SPY when yearly goods inflation is positive |
| 175 | Inflation-linked over plain Treasuries when 3-month goods inflation is above the yearly rate |
| 176 | Cyclicals over staples when goods prices rise slower than services prices by over 2 points |
| 177 | Gold when yearly goods inflation is above its 5-year average, else bills |
| 178 | Car makers over SPY when 3-month goods inflation is above the yearly rate |
| 179 | Value over growth when yearly goods inflation rises over 6 months |
| 180 | TLT when goods prices fall over a year, else bills |

### Fitted Yield on a 1 Year Zero Coupon Bond (`THREEFY1`)

| No. | Rule |
| --- | --- |
| 181 | IEF when the 1-year yield is below its 12-month average, else bills |
| 182 | SPY when the 1-year yield is above the Fed funds rate, else bills |
| 183 | IEF when the 1-year yield is 0.25 points or more below the Fed funds rate, else bills |
| 184 | TLT when the 10-year less the 1-year fitted yield is above its 5-year average, else bills |
| 185 | Banks over SPY when the 10-year less the 1-year fitted yield widens over 6 months |
| 186 | Growth over value when the 1-year yield falls over 6 months |
| 187 | SPY when the 1-year yield has not risen over 1 point in 12 months, else bills |
| 188 | Property over SPY when the 1-year yield falls over 6 months |
| 189 | IEF when the 1-year forward rate in one year is above the 1-year yield, else bills |
| 190 | Emerging markets over SPY when the 1-year yield falls over 6 months |

### Retail Sales: Hobby, Toy, and Game Stores (`MRTSSM45112USN`)

| No. | Rule |
| --- | --- |
| 191 | Toy makers over SPY when 3-month sales are above a year before |
| 192 | Toy makers when 12-month sales are above the year before, else bills |
| 193 | GameStop over SPY when 3-month sales are above a year before |
| 194 | Cyclicals over staples when toy shops outgrow all retail over a year |
| 195 | SPY when 3-month sales are above a year before, else bills |
| 196 | Hotels, cruises and parks over SPY when toy shops lose ground to all retail |
| 197 | Toy makers over SPY when yearly sales growth speeds up over 3 months |
| 198 | Department shops over SPY when 3-month sales are above a year before |
| 199 | Amazon over toy makers when toy shops lose ground to all retail |
| 200 | IEF when 3-month sales are below a year before, else bills |

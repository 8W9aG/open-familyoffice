# A third draw of ten FRED signals, ten rules each

The maintainer asked for one more draw like [the first](fred-ten-signals.md) and [the second](fred-ten-signals-2.md). This page states rules 201 to 300. A commit fixed them before any of their returns was seen.

## The draw

It goes on down the same random order, with the same filters. It takes one series from each data release that the first two draws did not use. More of the rules here are about the companies that a number affects.

## The test, fixed in advance

The timing, costs, measure and shifts are those of the first draw. The best-of-many chance now counts all 300 rules. A rule passes when that chance is 5% or less and its ratio is above 0 in both halves. It must also pass on the values first published.

Two series need care. The overnight balance starts in October 2013, when the Fed's facility was new, and we use its month average. The population series has projections for later months, and we use none of them.

Stock baskets hold firms that we know today, so their results look too good.

## The rules

### Industrial Production: Manufacturing: Durable Goods: Fabricated Metal Product (NAICS = 332) (`IPG332S`)

| No. | Rule |
| --- | --- |
| 201 | Metal-product makers over SPY when yearly output growth rises over 3 months |
| 202 | Metal-product makers over SPY when metal-product output outgrows all industry over 6 months |
| 203 | Metal-product makers when 3-month output growth is positive, else bills |
| 204 | Steel makers over SPY when metal-product output grows over 3 months |
| 205 | Metal-product makers over SPY when yearly output growth is below its 5-year average |
| 206 | SPY when yearly output growth is positive, else bills |
| 207 | Industrial distributors over SPY when output grows over 3 months |
| 208 | IEF when output falls over 6 months, else bills |
| 209 | Materials over SPY when yearly output growth rises over 6 months |
| 210 | Small companies over SPY when output grows over 6 months |

### Exports of Goods, Balance of Payments Basis (`BOPGEXP`)

| No. | Rule |
| --- | --- |
| 211 | Big exporters over SPY when 3-month exports are above a year before |
| 212 | Freight forwarders over SPY when yearly export growth rises over 3 months |
| 213 | Farm-machine makers over SPY when 3-month exports are above a year before |
| 214 | Emerging markets over SPY when yearly export growth rises over 6 months |
| 215 | Developed markets abroad over SPY when 3-month exports are above a year before |
| 216 | Big exporters over SPY when exports outgrow imports over a year |
| 217 | SPY when 3-month exports are above a year before, else bills |
| 218 | Small home-market companies over big exporters when exports are below a year before |
| 219 | Railroads over SPY when yearly export growth rises over 3 months |
| 220 | Technology over SPY when yearly export growth is above its 5-year average |

### Business Applications: Professional Services in the United States (`BABANAICS54SAUS`)

| No. | Rule |
| --- | --- |
| 221 | Payroll and tax software over SPY when 3-month applications are above a year before |
| 222 | Listed consultants over SPY when 3-month applications are below a year before |
| 223 | Small companies over SPY when 3-month applications beat the 12-month average |
| 224 | SPY when 3-month applications are above a year before, else bills |
| 225 | Regional banks over SPY when 3-month applications are above a year before |
| 226 | SPY when yearly application growth is below its 3-year average, else bills |
| 227 | Software over SPY when professional applications outgrow all applications over a year |
| 228 | Staffing firms over SPY when 3-month applications are below a year before |
| 229 | Card firms over SPY when 3-month applications are above a year before |
| 230 | Growth over value when 3-month applications beat the 12-month average |

### Manufacturers' New Orders: Iron and Steel Mills and Ferroalloy and Steel Product Manufacturing (`A31ANO`)

| No. | Rule |
| --- | --- |
| 231 | Steel makers over SPY when 3-month orders are above a year before |
| 232 | SPY when steel orders against shipments are below their 5-year average, else bills |
| 233 | Steel makers over SPY when orders against shipments are below their 5-year average |
| 234 | Steel users over SPY when 3-month orders are below a year before |
| 235 | Steel makers over SPY when yearly order growth speeds up over 3 months |
| 236 | Steel makers when 12-month orders are below the year before, else bills |
| 237 | Railroads over SPY when 3-month steel orders are above a year before |
| 238 | Corporate over Treasury bonds when steel orders against shipments are below their 5-year average |
| 239 | Metals futures when 3-month steel orders are above a year before, else bills |
| 240 | Cyclicals over staples when yearly order growth speeds up over 3 months |

### Export Price Index (End Use): All Commodities (`IQ`)

| No. | Rule |
| --- | --- |
| 241 | Farm-machine makers over SPY when export prices rise over 6 months |
| 242 | Crop and fertilizer firms over SPY when export prices rise over 3 months |
| 243 | Materials over SPY when yearly export-price growth rises over 3 months |
| 244 | SPY when export prices gain on import prices over 12 months, else bills |
| 245 | Emerging markets over SPY when export prices rise over 6 months |
| 246 | Inflation-linked over plain Treasuries when export prices rise over 3 months |
| 247 | IEF when export prices fall over 6 months, else bills |
| 248 | Gold when yearly export-price growth rises over 6 months, else bills |
| 249 | Farm futures when export prices rise over 3 months, else bills |
| 250 | Value over growth when yearly export-price growth rises over 6 months |

### Overnight Reverse Repurchase Agreements: Treasury Securities Sold by the Federal Reserve in the Temporary Open Market Operations (`RRPONTSYD`)

| No. | Rule |
| --- | --- |
| 251 | SPY when the month-average balance falls over 3 months, else bills |
| 252 | QQQ over SPY when the balance falls over 3 months |
| 253 | SPY when Fed assets less the Treasury account less the balance rise over 3 months, else bills |
| 254 | Small companies over SPY when Fed assets less the Treasury account less the balance rise over 3 months |
| 255 | Gold when the balance falls over 3 months, else bills |
| 256 | TLT when the balance falls over 3 months, else bills |
| 257 | Banks over SPY when the balance falls over 6 months |
| 258 | Corporate over Treasury bonds when the balance falls over 3 months |
| 259 | Emerging markets over SPY when the balance falls over 6 months |
| 260 | SPY when the balance is above its 12-month average, else IEF |

### US Diesel Sales Price (`GASDESW`)

| No. | Rule |
| --- | --- |
| 261 | Truckers over SPY when diesel falls over 3 months |
| 262 | Railroads over truckers when diesel rises over 3 months |
| 263 | Airlines over SPY when diesel falls over 3 months |
| 264 | SPY when diesel has not risen over 5% in a month, else bills |
| 265 | Refiners over energy when diesel gains on crude over 3 months |
| 266 | Refiners over SPY when diesel gains on gasoline over 3 months |
| 267 | Cyclicals over staples when diesel falls over 3 months |
| 268 | Energy over SPY when diesel rises over 3 months |
| 269 | Farm-machine makers over SPY when diesel falls over 6 months |
| 270 | Inflation-linked over plain Treasuries when diesel rises over 1 month |

### Sticky Price Consumer Price Index less Food and Energy (`CORESTICKM159SFRBATL`)

| No. | Rule |
| --- | --- |
| 271 | SPY when the sticky rate falls over 6 months, else bills |
| 272 | TLT when the sticky rate falls over 6 months, else bills |
| 273 | Inflation-linked over plain Treasuries when the sticky rate is above headline inflation |
| 274 | IEF when the flexible rate is below the sticky rate, else bills |
| 275 | Household-goods makers over SPY when the sticky rate rises over 6 months |
| 276 | Gold when the bill rate is below the sticky rate, else bills |
| 277 | Value over growth when the sticky rate rises over 6 months |
| 278 | Utilities over SPY when the sticky rate falls over 6 months |
| 279 | SPY when the sticky rate is below 3%, else bills |
| 280 | Banks over SPY when the sticky rate rises over 6 months |

### Total Population: All Ages including Armed Forces Overseas (`POP`)

| No. | Rule |
| --- | --- |
| 281 | Home builders over SPY when yearly population growth rises over 12 months |
| 282 | Apartment owners over all property when yearly population growth rises over 12 months |
| 283 | Household-goods makers over SPY when yearly population growth is above its 5-year average |
| 284 | Water utilities over utilities when yearly population growth rises over 12 months |
| 285 | Storage owners over all property when yearly population growth rises over 12 months |
| 286 | SPY when yearly population growth is above its 5-year average, else bills |
| 287 | Funeral firms over SPY when yearly population growth falls over 12 months |
| 288 | Life insurers over financials when yearly population growth rises over 12 months |
| 289 | Home builders when permits per person are below their 10-year average, else bills |
| 290 | Car makers when 12-month car sales per person are below their 10-year average, else bills |

### Merchant Wholesalers: Inventories to Sales Ratio (`WHLSLRIRSA`)

| No. | Rule |
| --- | --- |
| 291 | SPY when the ratio is below its 12-month average, else bills |
| 292 | Wholesalers over SPY when the ratio falls over 3 months |
| 293 | Truckers over SPY when the ratio falls over 6 months |
| 294 | SPY when the ratio is above its 5-year average, else bills |
| 295 | IEF when the ratio rises over 6 months, else bills |
| 296 | Metal-product makers over SPY when the ratio falls over 3 months |
| 297 | Cyclicals over staples when the ratio falls over 6 months |
| 298 | Freight forwarders over SPY when the ratio falls over 6 months |
| 299 | Small companies over SPY when the ratio is below its 12-month average |
| 300 | Discount shops over SPY when the wholesale ratio rises against the retail ratio over 6 months |

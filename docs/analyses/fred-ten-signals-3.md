# A third draw of ten FRED signals, ten rules each

The maintainer asked for one more draw like [the first](fred-ten-signals.md) and [the second](fred-ten-signals-2.md). This page states rules 201 to 300. A commit fixed them before any of their returns was seen.

## The draw

It goes on down the same random order, with the same filters. It takes one series from each data release that the first two draws did not use. More of the rules here are about the companies that a number affects.

## The test, fixed in advance

The timing, costs, measure and shifts are those of the first draw. The best-of-many chance now counts all 300 rules. A rule passes when that chance is 5% or less and its ratio is above 0 in both halves. It must also pass on the values first published.

Two series need care. The overnight balance starts in October 2013, when the Fed's facility was new, and we use its month average. The population series has projections for later months, and we use none of them.

Stock baskets hold firms that we know today, so their results look too good.

## The result

**No rule passes.** Seven of these rules have a chance of 5% or less alone, and luck alone gives about five. Over the three draws it is 14 of 300, and luck gives about 15.

- **The highest ratio is +0.87.** It is rule 253, which holds SPY while the Fed's net liquidity rises. It starts in 2014, and SPY alone gives +0.80 from then. So it mostly shows a good period for shares.
- **The strongest against luck is rule 290**, car makers when few cars are sold per person. Its ratio is +0.40, its chance alone is 1% and its best-of-300 chance is 74%. It changed only 9 times in 27 years.
- **Sticky inflation had four of the nine strongest rules**: 271, 273, 275 and 277. It also had three of the weakest: 276, 278 and 280. So this is not evidence for the series.

**All the rules together don't help.** This check was first made after the second draw. It weighs each rule by its past volatility, from 2005 to November 2026.

| What is held | Sharpe | Left after SPY |
| --- | --- | --- |
| SPY | +0.60 | |
| All 300 rules | +0.47 | -0.04 |
| The 118 rules that hold a fund, switch or wait in bills | +0.65 | +0.27 |
| The 182 long-short rules | -0.39 | -0.42 |
| The best 10 on past results, chosen each month | +0.50 | +0.12 |

The +0.27 has a t-statistic of 1.3, so it can be luck.

[fred-random-signals.jsonl](fred-random-signals.jsonl) has the exact condition, series, holdings and results of all 300 rules. The second page explains the conditions.

## The rules

### Industrial Production: Manufacturing: Durable Goods: Fabricated Metal Product (NAICS = 332) (`IPG332S`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 201 | Metal-product makers over SPY when yearly output growth rises over 3 months | 1999-10 | -0.11 | 0.57 |
| 202 | Metal-product makers over SPY when metal-product output outgrows all industry over 6 months | 1999-10 | -0.47 | 0.97 |
| 203 | Metal-product makers when 3-month output growth is positive, else bills | 1999-10 | +0.41 | 0.43 |
| 204 | Steel makers over SPY when metal-product output grows over 3 months | 1999-10 | +0.03 | 0.50 |
| 205 | Metal-product makers over SPY when yearly output growth is below its 5-year average | 1999-10 | +0.22 | 0.07 |
| 206 | SPY when yearly output growth is positive, else bills | 1993-02 | +0.63 | 0.13 |
| 207 | Industrial distributors over SPY when output grows over 3 months | 1999-10 | +0.07 | 0.47 |
| 208 | IEF when output falls over 6 months, else bills | 2002-07 | +0.17 | 0.46 |
| 209 | Materials over SPY when yearly output growth rises over 6 months | 1998-12 | -0.29 | 0.94 |
| 210 | Small companies over SPY when output grows over 6 months | 2000-05 | -0.24 | 0.89 |

### Exports of Goods, Balance of Payments Basis (`BOPGEXP`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 211 | Big exporters over SPY when 3-month exports are above a year before | 1999-10 | -0.08 | 0.91 |
| 212 | Freight forwarders over SPY when yearly export growth rises over 3 months | 1999-10 | -0.15 | 0.67 |
| 213 | Farm-machine makers over SPY when 3-month exports are above a year before | 1999-10 | -0.18 | 0.94 |
| 214 | Emerging markets over SPY when yearly export growth rises over 6 months | 2003-04 | -0.19 | 0.71 |
| 215 | Developed markets abroad over SPY when 3-month exports are above a year before | 2001-08 | -0.06 | 0.19 |
| 216 | Big exporters over SPY when exports outgrow imports over a year | 1999-10 | -0.32 | 0.90 |
| 217 | SPY when 3-month exports are above a year before, else bills | 1993-02 | +0.41 | 0.76 |
| 218 | Small home-market companies over big exporters when exports are below a year before | 2000-05 | -0.07 | 0.92 |
| 219 | Railroads over SPY when yearly export growth rises over 3 months | 1999-10 | -0.03 | 0.43 |
| 220 | Technology over SPY when yearly export growth is above its 5-year average | 1999-03 | -0.27 | 0.88 |

### Business Applications: Professional Services in the United States (`BABANAICS54SAUS`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 221 | Payroll and tax software over SPY when 3-month applications are above a year before | 2004-11 | -0.04 | 0.56 |
| 222 | Listed consultants over SPY when 3-month applications are below a year before | 2004-11 | -0.17 | 0.45 |
| 223 | Small companies over SPY when 3-month applications beat the 12-month average | 2004-08 | -0.27 | 0.81 |
| 224 | SPY when 3-month applications are above a year before, else bills | 2004-11 | +0.55 | 0.34 |
| 225 | Regional banks over SPY when 3-month applications are above a year before | 2006-06 | -0.15 | 0.58 |
| 226 | SPY when yearly application growth is below its 3-year average, else bills | 2007-08 | +0.29 | 0.72 |
| 227 | Software over SPY when professional applications outgrow all applications over a year | 2004-11 | +0.02 | 0.36 |
| 228 | Staffing firms over SPY when 3-month applications are below a year before | 2004-11 | +0.17 | 0.13 |
| 229 | Card firms over SPY when 3-month applications are above a year before | 2004-11 | +0.35 | 0.13 |
| 230 | Growth over value when 3-month applications beat the 12-month average | 2004-08 | -0.15 | 0.77 |

### Manufacturers' New Orders: Iron and Steel Mills and Ferroalloy and Steel Product Manufacturing (`A31ANO`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 231 | Steel makers over SPY when 3-month orders are above a year before | 1999-10 | -0.25 | 0.98 |
| 232 | SPY when steel orders against shipments are below their 5-year average, else bills | 1997-04 | +0.35 | 0.50 |
| 233 | Steel makers over SPY when orders against shipments are below their 5-year average | 1999-10 | +0.06 | 0.27 |
| 234 | Steel users over SPY when 3-month orders are below a year before | 1999-10 | +0.15 | 0.15 |
| 235 | Steel makers over SPY when yearly order growth speeds up over 3 months | 1999-10 | +0.02 | 0.42 |
| 236 | Steel makers when 12-month orders are below the year before, else bills | 1999-10 | +0.36 | 0.40 |
| 237 | Railroads over SPY when 3-month steel orders are above a year before | 1999-10 | +0.01 | 0.55 |
| 238 | Corporate over Treasury bonds when steel orders against shipments are below their 5-year average | 2002-07 | +0.06 | 0.16 |
| 239 | Metals futures when 3-month steel orders are above a year before, else bills | 2007-01 | -0.17 | 0.88 |
| 240 | Cyclicals over staples when yearly order growth speeds up over 3 months | 1998-12 | +0.18 | 0.12 |

### Export Price Index (End Use): All Commodities (`IQ`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 241 | Farm-machine makers over SPY when export prices rise over 6 months | 1999-10 | +0.06 | 0.51 |
| 242 | Crop and fertilizer firms over SPY when export prices rise over 3 months | 1999-10 | +0.33 | 0.07 |
| 243 | Materials over SPY when yearly export-price growth rises over 3 months | 1998-12 | -0.34 | 0.93 |
| 244 | SPY when export prices gain on import prices over 12 months, else bills | 1993-02 | +0.64 | 0.02 |
| 245 | Emerging markets over SPY when export prices rise over 6 months | 2003-04 | +0.15 | 0.19 |
| 246 | Inflation-linked over plain Treasuries when export prices rise over 3 months | 2003-12 | -0.36 | 0.78 |
| 247 | IEF when export prices fall over 6 months, else bills | 2002-07 | +0.12 | 0.51 |
| 248 | Gold when yearly export-price growth rises over 6 months, else bills | 2004-11 | +0.24 | 0.80 |
| 249 | Farm futures when export prices rise over 3 months, else bills | 2007-01 | -0.01 | 0.61 |
| 250 | Value over growth when yearly export-price growth rises over 6 months | 2000-05 | +0.05 | 0.29 |

### Overnight Reverse Repurchase Agreements: Treasury Securities Sold by the Federal Reserve in the Temporary Open Market Operations (`RRPONTSYD`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 251 | SPY when the month-average balance falls over 3 months, else bills | 2014-01 | +0.58 | 0.49 |
| 252 | QQQ over SPY when the balance falls over 3 months | 2014-01 | +0.22 | 0.12 |
| 253 | SPY when Fed assets less the Treasury account less the balance rise over 3 months, else bills | 2014-01 | +0.87 | 0.05 |
| 254 | Small companies over SPY when Fed assets less the Treasury account less the balance rise over 3 months | 2014-01 | -0.06 | 0.44 |
| 255 | Gold when the balance falls over 3 months, else bills | 2014-01 | +0.56 | 0.10 |
| 256 | TLT when the balance falls over 3 months, else bills | 2014-01 | +0.11 | 0.23 |
| 257 | Banks over SPY when the balance falls over 6 months | 2014-04 | -0.35 | 0.87 |
| 258 | Corporate over Treasury bonds when the balance falls over 3 months | 2014-01 | -0.23 | 0.57 |
| 259 | Emerging markets over SPY when the balance falls over 6 months | 2014-04 | +0.32 | 0.01 |
| 260 | SPY when the balance is above its 12-month average, else IEF | 2013-10 | +0.47 | 0.25 |

### US Diesel Sales Price (`GASDESW`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 261 | Truckers over SPY when diesel falls over 3 months | 1999-10 | -0.22 | 0.65 |
| 262 | Railroads over truckers when diesel rises over 3 months | 1999-10 | -0.06 | 0.49 |
| 263 | Airlines over SPY when diesel falls over 3 months | 1999-10 | -0.25 | 0.85 |
| 264 | SPY when diesel has not risen over 5% in a month, else bills | 1994-04 | +0.54 | 0.38 |
| 265 | Refiners over energy when diesel gains on crude over 3 months | 1999-10 | -0.17 | 0.72 |
| 266 | Refiners over SPY when diesel gains on gasoline over 3 months | 1999-10 | +0.36 | 0.10 |
| 267 | Cyclicals over staples when diesel falls over 3 months | 1998-12 | +0.06 | 0.16 |
| 268 | Energy over SPY when diesel rises over 3 months | 1998-12 | -0.03 | 0.50 |
| 269 | Farm-machine makers over SPY when diesel falls over 6 months | 1999-10 | +0.07 | 0.21 |
| 270 | Inflation-linked over plain Treasuries when diesel rises over 1 month | 2003-12 | -0.08 | 0.09 |

### Sticky Price Consumer Price Index less Food and Energy (`CORESTICKM159SFRBATL`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 271 | SPY when the sticky rate falls over 6 months, else bills | 1993-02 | +0.72 | 0.02 |
| 272 | TLT when the sticky rate falls over 6 months, else bills | 2002-07 | +0.01 | 0.79 |
| 273 | Inflation-linked over plain Treasuries when the sticky rate is above headline inflation | 2003-12 | +0.24 | 0.03 |
| 274 | IEF when the flexible rate is below the sticky rate, else bills | 2002-07 | +0.07 | 0.83 |
| 275 | Household-goods makers over SPY when the sticky rate rises over 6 months | 1999-10 | +0.39 | 0.01 |
| 276 | Gold when the bill rate is below the sticky rate, else bills | 2004-11 | +0.21 | 0.97 |
| 277 | Value over growth when the sticky rate rises over 6 months | 2000-05 | +0.30 | 0.06 |
| 278 | Utilities over SPY when the sticky rate falls over 6 months | 1998-12 | -0.45 | 0.99 |
| 279 | SPY when the sticky rate is below 3%, else bills | 1993-02 | +0.61 | 0.11 |
| 280 | Banks over SPY when the sticky rate rises over 6 months | 2005-11 | -0.33 | 0.94 |

### Total Population: All Ages including Armed Forces Overseas (`POP`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 281 | Home builders over SPY when yearly population growth rises over 12 months | 1999-10 | +0.06 | 0.18 |
| 282 | Apartment owners over all property when yearly population growth rises over 12 months | 2000-06 | -0.14 | 0.46 |
| 283 | Household-goods makers over SPY when yearly population growth is above its 5-year average | 1999-10 | -0.32 | 0.96 |
| 284 | Water utilities over utilities when yearly population growth rises over 12 months | 1999-10 | -0.06 | 0.37 |
| 285 | Storage owners over all property when yearly population growth rises over 12 months | 2000-06 | -0.21 | 0.53 |
| 286 | SPY when yearly population growth is above its 5-year average, else bills | 1993-02 | +0.35 | 0.45 |
| 287 | Funeral firms over SPY when yearly population growth falls over 12 months | 1999-10 | +0.14 | 0.33 |
| 288 | Life insurers over financials when yearly population growth rises over 12 months | 1999-10 | -0.13 | 0.50 |
| 289 | Home builders when permits per person are below their 10-year average, else bills | 1999-10 | +0.13 | 0.90 |
| 290 | Car makers when 12-month car sales per person are below their 10-year average, else bills | 1999-10 | +0.40 | 0.01 |

### Merchant Wholesalers: Inventories to Sales Ratio (`WHLSLRIRSA`)

| No. | Rule | From | Sharpe | Chance |
| --- | --- | --- | --- | --- |
| 291 | SPY when the ratio is below its 12-month average, else bills | 1993-02 | +0.51 | 0.21 |
| 292 | Wholesalers over SPY when the ratio falls over 3 months | 1999-10 | -0.11 | 0.26 |
| 293 | Truckers over SPY when the ratio falls over 6 months | 1999-10 | -0.15 | 0.65 |
| 294 | SPY when the ratio is above its 5-year average, else bills | 1997-03 | +0.47 | 0.29 |
| 295 | IEF when the ratio rises over 6 months, else bills | 2002-07 | +0.05 | 0.71 |
| 296 | Metal-product makers over SPY when the ratio falls over 3 months | 1999-10 | -0.14 | 0.41 |
| 297 | Cyclicals over staples when the ratio falls over 6 months | 1998-12 | +0.05 | 0.26 |
| 298 | Freight forwarders over SPY when the ratio falls over 6 months | 1999-10 | -0.09 | 0.52 |
| 299 | Small companies over SPY when the ratio is below its 12-month average | 2000-05 | +0.11 | 0.14 |
| 300 | Discount shops over SPY when the wholesale ratio rises against the retail ratio over 6 months | 1999-10 | +0.05 | 0.25 |

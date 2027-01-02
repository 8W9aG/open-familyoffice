# Seventy more random FRED signals, ten rules each

The maintainer asked for 70 more series, and said that we move on if they give nothing. This page states rules 301 to 1000. A commit fixed them before any of their returns was seen. The earlier draws are [the first](fred-ten-signals.md), [the second](fred-ten-signals-2.md) and [the third](fred-ten-signals-3.md).

## The draw

It goes on down the same random order, with the same filters. New data releases came first, and they ran out after 53 series. The other 17 come from releases already used, with two more at most from each. That limit was set before the draw.

## The ten rule types

All series get the same ten types. For each series we chose, before the test, if a rise is good for shares. We also chose two groups of firms or funds that it affects, one other fund, and the sign of each. The types are:

1. SPY when the 6-month change is good, else bills.
2. SPY when the yearly change is worse than its 5-year average, else bills.
3. IEF when the 6-month change is bad, else bills.
4. Cyclicals over staples when the 3-month pace is better than the yearly pace.
5. Small companies over SPY when the 3-month change is good.
6. The first group over SPY, by the 3-month change.
7. The first group over SPY, by the yearly change against its 5-year average.
8. The first group alone when that yearly change is on the wrong side of its average, else bills.
9. The second group over SPY, by the 6-month change.
10. The other fund, by the 6-month change, else bills.

Research gave some of the signs. Examples are policy uncertainty, consumer confidence and the dollar.

## The test, fixed in advance

The timing, costs, measure and shifts are those of the first draw. The best-of-many chance now counts all 1,000 rules. A rule passes when that chance is 5% or less and its ratio is above 0 in both halves. It must also pass on the values first published.

The recession series names a recession from its first month, but the announcement comes months later. So we use the days of the announcements. Some indexes, such as those of financial stress, change their whole history at each release. The first pass is too good for these.

Stock baskets hold firms that we know today, so their results look too good.

## The series and the signs

`+` means that the group gains from a rise, and `-` means that it loses. Rule numbers are the ten that start at the first one.

| From | Series | A rise is | Group 1 | Group 2 | Other fund |
| --- | --- | --- | --- | --- | --- |
| 301 | Interest Rates: Long-Term Government Bond Yields: 10-Year: Main (Including Benchmark) for  (`IRLTLT01USM156N`) | bad | banks + | home builders - | gold - |
| 311 | 1-Year Treasury Constant Maturity Minus Federal Funds Rate (`T1YFF`) | good | financials + | utilities - | TLT - |
| 321 | 10-Year High Quality Market (HQM) Corporate Bond Spot Rate (`HQMCB10YR`) | bad | life insurers + | utilities - | corporate bonds - |
| 331 | Advance Retail Sales: Motor Vehicle and Parts Dealers (`RSMVPD`) | good | car dealers + | car-part shops - | cyclicals + |
| 341 | Economic Policy Uncertainty Index: News-Based Index for the United States (`USEPUNEWSINDXM`) | bad | household-goods makers + | building contractors - | gold + |
| 351 | Propane Prices: Mont Belvieu, Texas (`DPROPANEMBTX`) | bad | propane sellers - | pipeline and gas firms + | oil + |
| 361 | 7-Day AA Financial Commercial Paper Interest Rate (`RIFSPPFAAD07NB`) | bad | consumer lenders - | custody banks and brokers + | gold - |
| 371 | Monthly Transition Rate of All U.S. Workers From Employment to Non-Employment Due to a Lay (`EMELASA`) | bad | staffing firms - | household-goods makers + | TLT + |
| 381 | Demand Deposits (`DEMDEPSL`) | good | regional banks + | QQQ + | gold + |
| 391 | 30-Year Fixed Rate Mortgage Average in the United States (`MORTGAGE30US`) | bad | home builders - | mortgage and title insurers - | property - |
| 401 | 3-Month Moving Average of Unweighted Median Hourly Wage Growth: Overall (`FRBATLWGT3MMAUMHWGO`) | bad | restaurants - | discount shops + | inflation-linked bonds + |
| 411 | Chicago Fed Adjusted National Financial Conditions Index (`ANFCI`) | bad | brokers and fund managers - | household-goods makers + | high-yield bonds - |
| 421 | Percent Change of Total Revolving Consumer Credit (`REVOLSLAR`) | good | card firms + | pawn shops - | cyclicals + |
| 431 | Kansas City Financial Stress Index (`KCFSI`) | bad | exchanges + | biotech - | corporate bonds - |
| 441 | Merchant Wholesalers, Except Manufacturers' Sales Branches and Offices: Nondurable Goods:  (`R4248IM163SCEN`) | bad | brewers and distillers - | restaurants - | staples - |
| 451 | Coincident Economic Activity Index for the United States (`USPHCI`) | good | metal-product makers + | staples - | cyclicals + |
| 461 | Average Probability of U.S. Workers Making Employer to Employer Transitions (`FMPSA`) | good | staffing firms + | restaurants - | small companies + |
| 471 | Insured Unemployment Rate (`IURSA`) | bad | staffing firms - | discount shops + | TLT + |
| 481 | Taiwan Dollars to U.S. Dollar Spot Exchange Rate (`DEXTAUS`) | bad | Taiwan-linked chip makers + | emerging markets - | QQQ - |
| 491 | Exports of Goods for United States (`EXPTOTUS`) | good | big exporters + | farm-machine makers + | developed markets abroad + |
| 501 | Median Consumer Price Index (`MEDCPIM158SFRBCLE`) | bad | household-goods makers + | home builders - | gold + |
| 511 | Narrow Effective Exchange Rate for United States (`NNUSBIS`) | bad | big exporters - | small companies + | emerging markets - |
| 521 | Brave-Butters-Kelley Leading Index (`BBKMLEIX`) | good | materials + | utilities - | small companies + |
| 531 | St. Louis Fed Financial Stress Index (`STLFSI4`) | bad | banks - | health care + | high-yield bonds - |
| 541 | Federal Minimum Hourly Wage for Nonfarm Workers for the United States (`FEDMINNFRWG`) | bad | fast food - | discount shops + | small companies - |
| 551 | S&P Cotality Case-Shiller 20-City Composite Home Price Index (`SPCS20RSA`) | good | home-improvement shops + | mortgage and title insurers + | home builders + |
| 561 | Real Manufacturing and Trade Industries Sales (`CMRMTSPL`) | good | wholesalers + | truckers + | materials + |
| 571 | CBOE Russell 2000 Volatility Index (`RVXCLS`) | bad | biotech - | household-goods makers + | small companies - |
| 581 | Reserves Excluding Gold for United States (`TRESEGUSM052N`) | good | emerging markets + | materials + | gold + |
| 591 | Moody's Seasoned Aaa Corporate Bond Yield (`AAA`) | bad | utilities - | life insurers + | corporate bonds - |
| 601 | NBER based Recession Indicators for the United States from the Period following the Peak t (`USREC`) | bad | cyclicals - | household-goods makers + | TLT + |
| 611 | Deflation Probability (`STLPPMDEF`) | bad | energy - | household-goods makers + | TLT + |
| 621 | University of Michigan: Consumer Sentiment (`UMCSENT`) | good | hotels, cruises and parks + | department shops + | cyclicals + |
| 631 | Effective Federal Funds Rate (`EFFR`) | bad | property - | custody banks and brokers + | gold - |
| 641 | Real M1 Money Stock (`M1REAL`) | good | regional banks + | software + | gold + |
| 651 | Chicago Fed National Activity Index: Three Month Moving Average (`CFNAIMA3`) | good | steel makers + | staples - | small companies + |
| 661 | M2 Less Small Time Deposits (`M2MSL`) | good | financials + | energy + | gold + |
| 671 | Total Shipments of New Manufactured Homes: Total Homes in the United States (`SHTSAUS`) | good | mobile-home makers + | building suppliers + | home builders + |
| 681 | Smoothed U.S. Recession Probabilities (`RECPROUSM156N`) | bad | cyclicals - | health care + | TLT + |
| 691 | Real-time Sahm Rule Recession Indicator (`SAHMREALTIME`) | bad | staffing firms - | utilities + | TLT + |
| 701 | Unemployment Rate in Puerto Rico (`PRUR`) | bad | Puerto Rico banks - | regional banks - | small companies - |
| 711 | Market Value of Marketable Treasury Debt (`MVMTD027MNFRBDAL`) | bad | financials + | utilities - | TLT - |
| 721 | Purchase Only House Price Index for the United States (`HPIPONM226S`) | good | mortgage and title insurers + | apartment owners - | home builders + |
| 731 | Spot Crude Oil Price: West Texas Intermediate (WTI) (`WTISPLC`) | bad | oil-service firms + | airlines - | oil + |
| 741 | Kansas City Fed's Measure of Policy Rate Uncertainty (KCPRU) (`KCPRU`) | bad | financials - | utilities + | TLT - |
| 751 | Trimmed Mean PCE Inflation Rate (`PCETRIM12M159SFRBDAL`) | bad | restaurants - | household-goods makers + | inflation-linked bonds + |
| 761 | 30-Year 3-5/8% Treasury Inflation-Indexed Bond, Due 4/15/2028 (`DTP30A28`) | bad | utilities - | property - | inflation-linked bonds - |
| 771 | Recession Probability for the United States, Median Estimate (`RECRISKUSP50`) | bad | cyclicals - | staples + | TLT + |
| 781 | Sri Lankan Rupees to U.S. Dollar Spot Exchange Rate (`EXSLUS`) | bad | emerging markets - | clothing makers + | emerging markets - |
| 791 | Zillow Home Value Index (ZHVI) for All Homes Including Single-Family Residences, Condos, a (`USAUCSFRCONDOSMSAMID`) | good | home-improvement shops + | mortgage and title insurers + | property + |
| 801 | Henry Hub Natural Gas Spot Price (`DHHNGSP`) | bad | gas producers + | fertilizer makers - | energy + |
| 811 | Moving 12-Month Total Vehicle Miles Traveled (`M12MTVUSM227NFWA`) | good | car-part shops + | refiners + | energy + |
| 821 | Labor Force Flows Unemployed to Employed (`LNS17100000`) | good | staffing firms + | discount shops + | cyclicals + |
| 831 | Average Price: Automotive Diesel Fuel (Cost per Gallon/3.785 Liters) in U.S. City Average (`APU000074717`) | bad | truckers - | railroads + | energy + |
| 841 | Producer Price Index by Industry: Total Manufacturing Industries (`PCUOMFGOMFG`) | bad | metal-product makers + | wholesalers + | inflation-linked bonds + |
| 851 | Producer Price Index by Commodity: Farm Products: Lettuce (`WPU01130215`) | bad | restaurants - | grocers + | farm futures + |
| 861 | Labor Force Participation Rate - 25-54 Yrs. (`LNS11300060`) | good | cyclicals + | staffing firms - | small companies + |
| 871 | Motor Vehicle Retail Sales: Domestic and Foreign Autos (`LAUTOSA`) | good | car makers + | car suppliers + | cyclicals + |
| 881 | Unemployment Rate - Men (`LNS14000001`) | bad | building contractors - | home builders - | TLT + |
| 891 | Average Price: All Other Pork (Excluding Canned Ham and Luncheon Slices) (Cost per Pound/4 (`APU0000FD4101`) | bad | pork processors + | grocers + | farm futures + |
| 901 | Research Consumer Price Index: All Items (`CPIEALL`) | bad | care-home owners - | household-goods makers + | inflation-linked bonds + |
| 911 | Liabilities and Capital: Liabilities: Deposits with F.R. Banks, Other Than Reserve Balance (`WDTGAL`) | bad | QQQ - | banks - | gold - |
| 921 | Total Vehicle Sales (`TOTALSA`) | good | car dealers + | car makers + | materials + |
| 931 | Job Openings: Health Care and Social Assistance (`JTS6200JOL`) | good | nurse-staffing firms + | hospitals - | health care + |
| 941 | Fitted Instantaneous Forward Rate 10 Years Hence (`THREEFF10`) | bad | life insurers + | utilities - | TLT + |
| 951 | Total Construction Spending: Power in the United States (`TLPWRCONS`) | good | power-grid builders + | utilities - | utilities + |
| 961 | Average Sales Price for New Houses Sold in the United States (`ASPNHSUS`) | good | home builders + | building suppliers + | property + |
| 971 | Personal interest payments (`B069RC1`) | bad | card firms + | pawn shops + | cyclicals - |
| 981 | Reverse Repurchase Agreements: Total Securities Sold by the Federal Reserve in the Tempora (`RRPTTLD`) | bad | QQQ - | banks - | gold - |
| 991 | Quits: Total Nonfarm (`JTSQUR`) | good | staffing firms + | restaurants - | small companies + |

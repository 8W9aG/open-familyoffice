# Homes in England and Wales, bought, let and sold since 1995 (#1714)

This study buys a home in each month since January 1995, lets it and sells it after 5, 10 or 20 years. It asks what the owner has after every cost and tax, and whether shares, gilts or cash did better. The prices come from the 31.8 million sales that HM Land Registry recorded.

## Decisions

**A home bought before 2005 beat shares in most months. A home bought since 2005 did not.** The table has the mean yearly return of a 10-year hold, in pounds, after costs and tax. The mortgage is 75% of the price.

| Bought | Months | Home, cash | Home, mortgage | Shares | Gilts | Cash | US property funds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1995 to 2004 | 120 | 8.5% | 15.5% | 4.3% | 4.6% | 2.5% | |
| 2005 to June 2016 | 138 | 3.8% | 6.7% | 9.1% | 2.3% | 0.6% | 7.8% |
| All | 258 | 6.0% | 10.8% | 6.8% | 3.4% | 1.5% | |

- **Since 2005, buying a home to let paid less than shares.** Of the 138 months since 2005, a home bought with cash beat shares in none, and one with a mortgage in 17%.
- **The result is two periods, not 258 tests.** The 10-year holds overlap, so the sample has about three that are independent. Prices rose fast once, from 1996 to 2007.
- **A mortgage makes the good and the bad result larger.** Since 2005 the worst 5-year hold lost 30% a year with a mortgage, and 1.3% a year with cash.
- **The market is data, not a strategy.** No strategy can hold a home (`UK-HOMES` has `tradable: false`). VNQ and five more US property funds are in the new market, and a strategy can hold them.

## The method

`scripts/property_pull.py` pulls the data, and `scripts/property_study.py` writes the results. `open_familyoffice/property/` has the index, the taxes and the replay.

- **The index.** Two sales of one home are a pair. 13.2 million pairs give a Case-Shiller index for each of 40 cells: ten regions (nine in England, and Wales) by four types of home. A pair needs the same address and type, both at the full market price, at least 6 months apart. A pair that starts with a new home is left out of the index.
- **Buy.** The owner pays the stamp duty of that date, with the surcharge on a second home from April 2016. The lawyer and the survey cost 1%.
- **Let.** The home is empty for one month in twelve. The agent takes 14.4% of the rent. A house costs 1.15% of its value a year in repairs and insurance, and a flat 1.5% with its service charge.
- **Borrow.** The loan is interest only. It costs the Bank of England's quoted two-year rate plus 0.6 points, and a fee of 0.5% every two years.
- **Pay tax.** The owner is an individual who pays 40% on income, with the rules of each date. Mortgage interest stopped being a full cost between 2017 and 2020 (Section 24).
- **Sell.** The home has no tenant for the last 4 months. The agent and the lawyer take 2.3%. The gain is taxed at the rates of that date.
- **Compare.** Each month's rent goes into an account at the Treasury bill rate, so the result is one sum in and one sum out. The shares are Kenneth French's developed markets in pounds, with an assumed dividend of 2% and a fee of 0.2%. The gilt is a 10-year one, renewed each month. The US property funds are IYR in pounds, from 2000.

I chose the costs before the study. Some of them have no strong source: the agent's 12% plus VAT, for example, comes from letting guides on the web.

## The results

| Held for | Bought | Months | Home, cash | Home, mortgage | Shares | Cash beat shares | Mortgage beat shares |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 5 years | before 2005 | 120 | 10.5% | 21.6% | 3.4% | 75% | 89% |
| 5 years | since 2005 | 198 | 3.0% | 1.8% | 8.2% | 0% | 18% |
| 10 years | before 2005 | 120 | 8.5% | 15.5% | 4.3% | 75% | 80% |
| 10 years | since 2005 | 138 | 3.8% | 6.7% | 9.1% | 0% | 17% |
| 20 years | before 2005 | 120 | 6.2% | 10.7% | 6.8% | 58% | 79% |
| 20 years | since 2005 | 18 | 3.6% | 5.9% | 8.4% | 0% | 0% |

- **Half of the income is rent.** Over 10 years, a home of 100 pounds gained 85 in price and brought 81 in rent. Running costs took 35, tax on the rent 18 and tax on the gain 20.
- **A company does a little better.** Its 10-year mean is 6.7% with cash and 11.9% with a mortgage. The money stays in the company. Taking it out costs more tax, which isn't counted.
- **Terraced houses in London did best, and flats in the North and Wales worst.** With cash, the 10-year means go from 4.8% (detached, North East) to 7.2% (terraced, London). With a mortgage, a flat in the North East made 1.4% a year, and its worst purchase lost everything.
- **UK property funds did worse than homes, but the test is short.** IUKP has dividends on Yahoo only since 2013. Over those 43 months it lost 0.7% a year, and a home with cash made 4.3%.

### One real home isn't the index

The study also replays one pair in 20 that was really held for about 5, 10 or 20 years, at its own two prices. These are the 10-year holds.

| Homes | Number | Median, cash | Lost money, cash | Median, mortgage | Lost money, mortgage | Lost everything, mortgage |
| --- | --- | --- | --- | --- | --- | --- |
| All | 27,886 | 4.4% | 2.4% | 8.2% | 17.6% | 1.9% |
| New when bought | 3,048 | 3.3% | 6.9% | 4.9% | 32.0% | 5.6% |
| Not new | 24,838 | 4.5% | 1.8% | 8.6% | 15.9% | 1.5% |

- **A new home loses its premium.** After 10 years the median new home was 13% behind the index of its region and type.
- **One home varies a lot.** After 10 years its price was within about 25% of the index two times in three.

## The checks

**The index agrees with the official one for houses.** Growth is within 0.6 points a year of the UK House Price Index for each region. For flats it is up to 1.2 points a year lower, most of all in the North and the Midlands. The official index also uses the homes that sold once, many of them new.

The 10-year means under other assumptions:

| Change | Cash | Mortgage |
| --- | --- | --- |
| None | 6.0% | 10.8% |
| Running costs a quarter lower | 6.3% | 11.7% |
| Running costs a quarter higher | 5.7% | 9.7% |
| 8 months to sell | 5.9% | 10.5% |
| Rents of 1995 a quarter lower | 5.9% | 10.7% |
| No margin on the loan | 6.0% | 11.4% |
| Half of the price borrowed | | 8.1% |

## What to read with care

- **Improvements count as growth.** The register doesn't say that an owner built an extension, so the index is too high by what owners spent.
- **The early rents are estimates.** The ONS gives rents in pounds by region and type only from January 2015. Before that, the study moves them back with a regional index to 2005 and a national one to 1988. It puts the 1995 yield of terraced houses at 13% to 16%, which looks too high.
- **The mortgage result is flattered.** When the rent doesn't cover the costs, the owner adds money at the bill rate. A real owner pays more, or has to sell. No lender calls in a loan here.
- **Shares have no loan.** A home with a mortgage takes more risk than shares without one. The fair comparison with shares is the home bought with cash.
- **Each fund's gain is taxed as a capital gain.** That holds for a fund that reports to HMRC. IYR did so only from April 2024. An owner who bought it earlier pays income tax on the gain, so the US column is a little too high.
- **The owner's work is free here.** So is the risk of a tenant who doesn't pay, beyond the empty month.
- **The index looks back.** It is fitted to all the sales at once, so a rule can't trade on it. #4572 asks for the index as it was known at each date.
- **There is no harness verdict.** The harness judges a rule with daily prices, and a home has none.
- **Homes that sold once are absent,** and so are Scotland and Northern Ireland.

## What comes next

- UK property funds that a strategy can hold (#4569).
- Each month's release is now kept, and its month is added (#4570, `open_familyoffice/property/releases.py`). This study still ends in June 2026.
- Homes in the US (#4571).
- Rules that a buyer could have followed (#4572).

**Sources.** Contains HM Land Registry data © Crown copyright and database right 2026. This data is licensed under the Open Government Licence v3.0. Rents and the retail prices index: Office for National Statistics, licensed under the Open Government Licence v3.0. Mortgage and gilt rates: Bank of England. Shares: Kenneth R. French's data library. Property funds: Yahoo Finance, results only. The sources of each tax rate are in `open_familyoffice/property/taxes.py`.

Each number is in [property.jsonl](property.jsonl).

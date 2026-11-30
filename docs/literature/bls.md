# The Bureau of Labor Statistics Public Data API

**Citation.** The US Bureau of Labor Statistics (BLS). The Public Data API, version 2.0: [bls.gov/developers](https://www.bls.gov/developers/). Its FAQ is [api_faqs.htm](https://www.bls.gov/developers/api_faqs.htm), last modified 30 August 2023. Its release notes are [api_features.htm](https://www.bls.gov/bls/api_features.htm), and its terms [termsOfService.htm](https://www.bls.gov/developers/termsOfService.htm). An agency's API, not a paper. It is free, with a registration key that must be renewed each year. **A mismatch:** the FAQ gives 20 years a query for a registered user. But its answer on dates says "Your request must not exceed a 10 year period".

**Status.** **Not applicable.** FRED (`fred`) already carries every BLS series the repo might use, with ALFRED's vintages (#295), which the BLS API doesn't give. No strategy or feature in the repo needs a BLS series that FRED lacks.

**Read.** Read on 2026-11-30, through a reading agent, from the four pages above, all returned in full. I didn't read the API's signature or sample pages. FRED's coverage was checked on its own API, series by series (*Use in this repo*).

## Summary

**Claim.** The API returns "published historical timeseries data" for the BLS's series: prices, employment, wages and productivity.

**Method.** A JSON API, queried by series ID. Version 2.0 needs registration, with an email and an organisation, and the key arrives by email.

**Findings, as the source reports them.**

| Item | Version 2.0, registered | Version 1.0, unregistered |
| --- | --- | --- |
| Queries a day | 500 | 25 |
| Series a query | 50 | 25 |
| Years a query | 20 | 10 |
| Requests | 50 each 10 seconds | 50 each 10 seconds |

- **Timing:** "There is a one day lag between published data and its availability for retrieval from the API." Release dates are on the BLS release calendar.
- **Versions:** the pages describe no past vintages or revision history. A `latest` parameter returns "the most recent data point" of a series. The terms say that "the Departments and Agencies providing the data retain version control."
- **Terms:** users should "cite the date that data were accessed or retrieved", and may not modify the content "and still cite the source as BLS.gov".

## Where the claims go beyond the evidence

**No point-in-time history.** The API serves the values as they stand now. A backtest that read it would see each value as revised, not as first published. CES payrolls are revised each month and at each annual benchmark, and seasonally adjusted CPI each February. That look-ahead is what ALFRED's vintages avoid.

**Credit.** The limits, the lag and the terms are stated plainly. The FAQ's two year limits disagree, as noted above.

## Use in this repo

**FRED carries every family the issue lists.** On 2026-11-30, FRED's API returned each of these BLS series, with its history:

| Family | Series checked on FRED | From |
| --- | --- | --- |
| JOLTS | `JTSJOL` (openings), `JTSQUR` (quits rate) | 2000 |
| Employment Cost Index | `ECIALLCIV` | 2001 |
| Productivity and costs | `OPHNFB`, `ULCNFB` | 1947 |
| Import and export prices | `IR`, `IQ` | 1982, 1983 |
| CPI by item and by area | `CUSR0000SAF11` (food at home), `CUURA103SA0` (Boston) | 1952, 1914 |
| PPI | `PPIFIS` (final demand), `WPU081` (lumber) | 2009, 1926 |
| CES by industry | `AWHMAN`, `USTRADE`, `CES2000000003` | 1939, 1939, 2006 |

FRED's vintages make each of them point in time (`fred-api-point-in-time.md`), which the BLS API can't.

**What the repo reads now.** BLS data reaches the repo only through FRED: `UNRATE` in `macro-cues`, and both `UNRATE` and `CPIAUCSL` in the `macro` graph. No strategy names a series that FRED lacks.

**When BLS would be worth adding.** A strategy that needs a BLS series that FRED doesn't carry, such as some detailed CPI item by area. The dataset would then need `known` times from the release calendar, and its own record of revisions from its first pull, since the API keeps none. The issue's step 2 sets that out, and a new issue would hold it.

**For the maintainer.** None.

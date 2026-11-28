# NOAA: weather and climate data

**Citation.** The US National Oceanic and Atmospheric Administration. [noaa.gov](https://www.noaa.gov/). An agency, not one dataset. This page maps the services that a backtest could use:

- NCEI's Climate Data Online (CDO) API v2, [ncei.noaa.gov/cdo-web/webservices/v2](https://www.ncei.noaa.gov/cdo-web/webservices/v2), and its Access Data Service.
- GHCN-Daily, the station archive behind CDO's daily data.
- The National Weather Service API, [weather.gov/documentation/services-web-api](https://www.weather.gov/documentation/services-web-api).
- The Climate Prediction Center (CPC): the ENSO discussion, the ONI and RONI indexes, degree days and the 6–10 and 8–14 day outlooks.
- NOMADS and NCEI's archive of the GFS model's forecasts.

The NWS calls its information "in the public domain", usable "without charge for any lawful purpose", with no warranty. Third-party data in it is "used under license by the individual third-party provider". The pages give no funding or tool disclosures, as is usual for an agency. **A mismatch:** CPC's ONI v6 page names ERSSTv6 in its header, but its paragraph on revisions still cites ERSSTv5.

**Status.** **Planned.** The dependency graph (#187) could take weather and climate series as root causes of energy and food prices. Nothing is added to the registry until the maintainer agrees (#6). No code in the repo uses NOAA.

**Read.** Read on 2026-11-28 through a web-fetch subagent. It read the text of these pages:

- CDO v2, the Access Data Service, the GHCN-Daily product page and its readme (version 3.35).
- The NWS API page (updated 24 March 2026) and the NWS disclaimer.
- CPC's ENSO discussion of 12 November 2026, the ONI v6 and RONI pages, the degree-day page and the forecasts page.
- NOMADS's home and overview pages, and NCEI's GFS page.

**Not read:** CPC's archive page and the National Hurricane Center's data page both returned 403. So this page says nothing about HURDAT2, or about whether CPC keeps its outlooks as issued. The subagent didn't read NCEI's use policy or the AWS page of the GFS bucket. I found the studies below by web search, and read only their abstracts or search summaries.

## Summary

**Claim.** NOAA publishes free weather and climate data: station observations, forecasts, climate indexes and model output. Each service has its own history, limits and revision practice.

**Method.** The services, in the pages' words:

- **CDO v2.** Station data such as GHCN-Daily (GHCND) and monthly summaries (GSOM), with a free token. "Each token will be limited to five requests per second and 10,000 requests per day." Daily data are "limited to a one year range" per request. The pages give no notice that CDO is being retired. Both pages warn that "NCEI is currently moving its data and applications to the cloud" and to "expect delayed data archival and slower update cycles".
- **GHCN-Daily.** It is "reconstructed each weekend from more than 25 data source components". "Each daily update to GHCNd is assigned a unique version number, and then archived at NCEI." A `superghcnd_diff` file holds "the differences in the dataset between two successive update runs". It "does not contain adjustments for biases resulting from historical changes in instrumentation".
- **The NWS API.** Forecasts in "12h forecast periods" for "the next seven days", observations and alerts. "A User Agent is required to identify your application." "The rate limit is not public information." It keeps "only 7 days of observations", and alerts for the past seven days.
- **CPC.** The ENSO discussion of 12 November 2026 gives "El Niño Advisory", with the next due on 10 December 2026. The ONI "will continue to be updated by the 5th of each month", and RONI now serves for official monitoring. CPC computes daily heating and cooling degree days "using 2010 Census data", with 7-day forecasts. Its degree-day archive runs from 1997 and is labelled "preliminary".
- **The GFS model.** NOAA's cloud copy keeps a "Trailing 30 days". NCEI's archive holds the 0.5° analysis from 1 January 2007 and the 0.5° forecast from 10 October 2006, with "approx. two years to present online". The model "is constantly evolving, and regularly adjusted".

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| CDO v2 | requests per second, and per day | 5 and 10,000 |
| GHCN-Daily | share of values flagged by quality control | about 0.3% |
| The same | share of flagged values that are errors | "98-99%" |
| The same | when US values stop changing | "rare 60 days after the close of a particular data month" |
| ONI and RONI | how long a value can change | "up to two months after the initial 'real time' value" |
| NWS API | history of observations, and of alerts | 7 days, and 7 days |
| GFS forecasts at 0.5° (NCEI) | first run archived | 10 October 2006 |
| GFS on NOAA's cloud copy | history | 30 days |

**Studies of weather and natural gas prices.** Read from abstracts and search summaries only:

| Study | Data | Result, as summarised |
| --- | --- | --- |
| Mu (2007), "Weather, storage, and natural gas price dynamics: Fundamentals and volatility", *Energy Economics* 29(1), 46–63 | daily natural gas futures, 1997–2000, GARCH | weather shocks move both the mean and the volatility of futures returns |
| A working paper on Bocconi's repository, authors unverified | 30 years of observed and forecast temperatures in US cities | forecast temperatures move Henry Hub futures' daily returns, and observed ones don't |
| Hsu, Zhu, Petty & Zhang, a USAEE/IAEE conference abstract | Platts' two-week forecasts, August 2014 to April 2016 | builds forecast shocks from revisions, findings not stated |

## Where the claims go beyond the evidence

**"Archived" doesn't mean easy to read as of a date.** GHCN-Daily says that each daily version is archived, but the pages don't say where, or how to read a past version. The `superghcnd_diff` files are the practical record, and only if someone keeps them.

**Observations change for two months.** Real-time values are "replaced by archive-ready data sources 45 to 60 days after the end of a month". Even then, a value "is subject to change even after all archive quality sources are integrated". The ONI can change for two months. The degree-day archive is "preliminary", and CPC has "re-run" it to correct values before.

**Old forecasts are hard to find as issued.** The NWS API keeps no forecast history. NOAA's cloud copy of the GFS keeps 30 days, and NCEI keeps about two years online, with older runs by request. Whether CPC keeps its outlooks as issued is unknown here, because its archive page refused the fetch.

**The model changes.** The GFS is "regularly adjusted", so a forecast from 2008 and one from 2026 come from different models. Their errors differ, and so would a signal built on them.

**The studies are few and unverified here.** This page read no full text. The positive result on forecasts comes from a working paper with unverified authors. None of the summaries mentions tests out of sample, costs or a seasonal baseline.

**Credit.** NOAA states its revision windows, its limits and its quality-control rates plainly. GHCN-Daily states that it isn't adjusted for changes in instruments. The NWS API states what it doesn't keep, and points to NCEI for archives.

## Use in this repo

**Trade the forecast, not the weather.** Markets move on forecasts and on their revisions. The working paper above finds that observed temperatures don't move gas futures' daily returns, but forecasts do. A backtest that uses a day's observed temperature on that day is look-ahead, because the value is known only afterwards. The earliest honest signal is the forecast as issued. Before 2006 the GFS archive has nothing, and the NWS API has no history at all. So a forecast-based strategy can be tested from October 2006 at best, and only with NCEI's archived runs.

**Collected data is the only point-in-time record.** `Store.record` stamps each value with `seen_at`, and `known_lines` reads a series as known then (#295, #302). The tick could record NWS forecasts and CPC degree-day forecasts hourly, from the day collection starts. For observations, a back-fill delay in `fetchers.BACKFILL` would have to cover the 60-day window of revisions. A backtest that reads observations sooner than that uses values that weren't yet final. The ONI needs the same delay, two months.

**Seasonality isn't an edge.** Gas and grain prices follow the seasons, and the futures curve already prices the expected season. A weather signal must beat a seasonal baseline and the curve's own forecast, not only predict winter. `carry.md` makes the same point about seasonal commodity curves.

**Few events, many paths.** Strong El Niño years, hurricanes and extreme winters are rare. Ten years of data hold two or three of each. A strategy fitted to them has a large error and a long minimum track record (`forking-paths.md`, #89). The trial ledger (#7) must count each choice of city, threshold and horizon.

**Weather is a causal test case with a known answer.** Temperature drives gas demand, and not the other way round. So weather → natural gas is an edge whose direction is known. #187 can use it to check a causal method (`pcmci.md`, #189). A method that finds gas prices causing temperature is broken.

**The markets need data the repo lacks.** Natural gas, power and grain futures need a source with expired contracts and a stated roll (#221, #133). Weather contracts on Kalshi bear on `kalshi-makers-takers.md` and `prediction-market-calibration.md`.

**A question for the maintainer.** A first step could be:

1. A dataset entry for NOAA. Its fetcher reads CPC's daily population-weighted degree days, their 7-day forecasts, and the ONI. The tick records each forecast as issued from now on. The back-fill delay for observations is 60 days.
2. A first strategy to test, once a futures source exists. Its signal is the change in the forecast heating degree days for the next week. Its target is the front natural gas future's return, against a seasonal baseline.
3. Nothing yet, until #187 or a futures source needs it.

The NWS asks for a User-Agent, which should name the project's client generically, with no personal details.

# Truflation: a Daily US Inflation Index

**Citation.** Truflation, a company based in Hong Kong. *TruCPI-US Index: Methodology*, version 1.4, 26 March 2026, 37 pages. *Truflation as a Leading Indicator of the Official BLS CPI Inflation Measure*, version 1.2, 2 April 2026, 11 pages. *Truflation as a Leading Indicator of the BEA PCE*, version 1.0, 2 April 2026, 10 pages. All three are linked from the [methodology page](https://truflation.com/methodology). Also the [terms of service](https://truflation.com/terms), effective 5 March 2026, and the [pricing page](https://truflation.com/pricing). The reports are the vendor's own, with no outside review.

**Status.** **Not applicable.** The licence is "for your internal use" during a paid subscription, so the public site can't show the data or results from it. The history before the index went live is back-cast, so a backtest on it would use values no one had. The vendor's evidence that the index "leads" CPI may come from how it dates CPI, not from foresight. Don't add it as a dataset now.

**Read.** Read on 2026-11-28 with `curl`, and the PDFs with `pdftotext`. I read the methodology's sections on sources, quality control, backcasting, frozen data, monthly updates, launch and version history. I read the BLS report in full, and the PCE report's method and results. I also read the 2025 BLS report (v1.1), the governance-board policy and the minutes of the board's Q2 2026 meeting, for revisions only. I saw the exhibits only through their text. I didn't subscribe or call the API.

## Summary

**Claim.** A daily US inflation index "built from observed market prices". The BLS report says it "not only tracks CPI closely but systematically leads it". It calls the index "a statistically validated leading indicator of U.S. inflation".

**Method.**

- **Data.** "Over 15 million price points across 30+ data sources", from public and private datasets, with categories weighted to match household spending. New weights take effect "each February".
- **Launch.** "The TruCPI-US Index was launched on February 24, 2020, with historical data extending back to January 1, 2010." The version history dates version 1.0, the "Genesis of the Truflation US CPI Inflation Index", to 16 March 2022.
- **Backcasting.** When a new provider's data doesn't reach back to 1 January 2010, the vendor computes "a correlation factor" against the existing category index. It then applies that factor to the existing index to fill the missing years.
- **Frozen and unfrozen values.** "Frozen Values" are "published as of a specific date and are immutable once finalized". "Unfrozen Values" are "updated over time", and "historical observations may be revised". Source data are "never overwritten".
- **Monthly updates.** On the 15th of each month, the vendor may add or remove providers. "Index trends may change" when it does, or when providers revise their data or the weights change.
- **The lead test.** Both series are taken as year-on-year changes, from January 2011 to February 2026. Truflation's daily values are averaged by month. Each CPI value is dated by its release, not its reference month. For example, "the CPI value for January 2026 is assigned to its publication date of February 13, 2026". The test shifts Truflation in time and takes the shift with the highest Pearson correlation.

**Findings, as the source reports them.**

| Comparison | Correlation | Lead |
| --- | --- | --- |
| BLS CPI, January 2011 to February 2026, no shift | 0.955 | none |
| BLS CPI, the best shift | 0.962 | 41 days |
| BLS CPI, January to December 2020 | 0.959 | about 13 days |
| BLS CPI, January 2021 to June 2023 | 0.962 | about 51 days |
| BLS CPI, July 2023 to February 2026 | 0.706 | about 16 days in the table, "approximately 13 days" in the text |
| BEA PCE, January 2011 to February 2026, no shift | 0.934 | none |
| BEA PCE, the best shift | 0.943 | 61 days |

The vendor also forecasts the monthly CPI print, "since the launch of Truflation's prediction tool in November 2022". Its forecasts deviate from the print by "approximately 0.08" on average. The units aren't stated.

**Prices and access.** No free tier: "Truflation does not provide a perpetual free tier." Core costs USD 184 a month (USD 2,213 a year) with 1 year of history. Pro costs USD 388 a month with "up to 15Y daily" history. VIP costs USD 556 a month and adds components. The licence is "limited, revocable, non-exclusive, non-transferable", "during your Subscription term for your internal use". Section 11.1 forbids distributing or sharing access "except as expressly permitted". The governing law is Hong Kong's.

## Where the claims go beyond the evidence

**The lead may be publication delay.** The test dates each CPI value by its release, so January 2026's CPI sits at 13 February. Truflation measures the same month as it happens. So a daily index with no extra information would still "lead" the dated CPI by about the release delay. From 1 January to 13 February is 43 days, close to the 41-day lead. PCE comes out about two weeks after CPI, and its lead is about 20 days longer, at 61 days. The reports themselves list "publication lags" among the causes of the lead. The test shows that Truflation measures what CPI later reports, earlier. It doesn't show that it forecasts the print better than the information that traders already have.

**Correlations of year-on-year levels prove little.** Year-on-year changes overlap by 11 of 12 months, so each series is smooth and strongly autocorrelated. Two such series that share a trend correlate highly whether or not one predicts the other. The test has no out-of-sample period, no baseline and no error bars. The shift is chosen to maximise the correlation, in sample.

**Most of the test period is back-cast.** The sample covers 2011 to 2026, and the index went live in 2020 or 2022, by the vendor's two dates. Values before launch were computed later, with later sources and weights, and new providers are back-cast with correlation factors fitted to the existing index. The reports don't say whether they use frozen or unfrozen values. A history fitted later to look like CPI will track CPI well.

**The regimes don't match their names.** The "Low Consistent & Stable Inflation" period is January to December 2020, the year of the pandemic shock. In the one recent period, July 2023 to February 2026, the correlation falls to 0.706.

**No baseline for the forecasts.** An average error of "approximately 0.08" means little without the error of the consensus forecast, or of the last print, over the same months.

**Credit.** The methodology documents its backcasting and its monthly changes, and keeps immutable frozen values. The BLS report says the full-sample result "should be interpreted with caution", and it splits the sample by regime. Both reports state their periods and their method.

## Use in this repo

**The terms rule out the public site.** A licence for "internal use" doesn't cover a public site's tearsheets or charts (#236). Like Finnhub (`finnhub.md`), Truflation would need a written agreement first.

| Paid source | Licence | Public site | Free tier |
| --- | --- | --- | --- |
| Alpha Vantage (`alpha-vantage.md`, #279) | personal, "private and individual in nature" | likely outside the licence | 25 requests a day |
| Finnhub (`finnhub.md`, #281) | personal use only | forbidden without written approval | some endpoints |
| Truflation (this page) | "internal use" during the subscription | not granted | none |
| LunarCrush (`lunarcrush.md`, #278) | the pricing FAQ allows commercial use "within the limits of your selected plan" | the terms returned only a title, so unread | the pricing page lists none, the developer hub lists one |
| Unusual Whales (#282) | not reviewed yet | not reviewed yet | not reviewed yet |

**Only frozen values recorded live are point-in-time.** A backtest needs the value that was known on each day. Before launch, no value was known. After launch, the frozen values are the candidates, if they really were published on their dates. The tick could record them with `seen_at` from now on (`open_familyoffice/store/store.py`), as it does for FRED (#295). But that needs a subscription, and the licence still bars the site from showing them.

**How to test "leads CPI" properly.** If the project ever subscribes, the test is a forecast comparison, not a correlation:

1. **The target.** Each month's CPI print, year on year and not seasonally adjusted, as first released. ALFRED gives first releases (`fred-api-point-in-time.md`).
2. **The forecast.** The frozen Truflation value on the day before each release, from launch on. A simple mapping fitted only on earlier months turns it into a forecast of the print.
3. **The baselines.** The last print, and the Cleveland Fed's inflation nowcast if its archive allows. Add the consensus forecast if a free source exists.
4. **The test.** The errors of each forecast, compared with `open_familyoffice/evaluation/stats/scoring.py`'s Diebold–Mariano test, with Newey–West errors (#109).
5. **The power.** From November 2022 to now is about 48 prints. That sample can show only a large gain, so say so with the result.

**A trading edge needs more than a good forecast.** If Truflation did forecast the print, the edge would sit in instruments that move on the release. Examples are CPI prediction markets, rate futures and TIPS. Their prices already hold the consensus. The vendor also runs its own prediction market on the prints. Its fees and liquidity would decide whether an edge survives, as on Kalshi (`kalshi-makers-takers.md`).

**No registry entry.** The licence, the cost and the back-cast history each rule it out for now. A dataset needs the maintainer's agreement in any case (#6).

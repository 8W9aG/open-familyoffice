# Truflation joins FRED

## Citation

Truflation, [announcement](https://x.com/truflation/status/2135000746760208407) and [series list](https://x.com/truflation/status/2135000750849741244), 21 December 2026 UTC.
The [St. Louis Fed announcement](https://fred.stlouisfed.org/news/2026/12/fred-adds-data-from-truflation-com) documents the release.

## Status

**planned**. #5053 will check publication rights and daily vintages for the FRED route.

## Read

On 31 December 2026, a model read both posts through FxTwitter and checked FRED and ALFRED series notes.
We did not access the commercial feed or compare successive full API downloads.

## Summary

Truflation announces daily indicators for consumer prices, spending and selected goods.
FRED lists US headline and core series alongside measures for the UK and Argentina.
The US headline series expresses annual change without seasonal adjustment.

| Setting | Source finding |
| --- | --- |
| FRED release | 21 daily series |
| [TRUCPIUS](https://fred.stlouisfed.org/series/TRUCPIUS) | Seven days per week, history from January 2010 |
| [ALFRED](https://alfred.stlouisfed.org/series?seid=TRUCPIUS) headline release dates | Begin 14 December 2026 |
| [TRUCPICUS](https://fred.stlouisfed.org/data/TRUCPICUS) | US core CPI inflation |

## Where the claims go beyond the evidence

**History and availability differ.** FRED reports more than 15 million US price points. The announcement counts over 28 million items across countries.
Neither number establishes predictive accuracy. The December archive cannot establish what users saw in 2010.

**Sharing conditions.** FRED marks the series as copyrighted, requires citation and refers licensing questions to the vendor.
A download alone does not establish permission to republish the raw series.

## Use in this repo

**Keep the vendor review.** [The earlier review](truflation.md) identified backcasting and a timing problem in the vendor’s lead estimates (#283).
FRED changes access. The original timing criticism still applies.

**Check the archive first.** `registry/datasets/fred.yaml` uses ALFRED vintages and permits raw publication.
Check rights and revision dates before adding these series.
Compare prospective first-release errors with unchanged inflation and match reference months before measuring any lead.

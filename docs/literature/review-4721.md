# Momentum i Sverige 2001–2026

## Citation

Snålänningen, [Momentum i Sverige 2001–2026](https://x.com/snalanningen/status/2136902710196834526), Swedish-language chart on X, 26 December 2026 UTC.

## Status

**planned**. #5058 can test whether the momentum advantage survives a quality-only control.

## Read

On 31 December 2026, a model read the original post, table, chart and methodological notes through FxTwitter. The author released neither constituent histories nor code.

## Summary

The author ranks Swedish shares monthly, excluding financials, property and firms below SEK 500 million.
The portfolio buys the top ten equally and retains holdings through rank twenty.
A second version first excludes the lower half by return on invested capital (ROIC) and sells names that leave the upper half.
ROIC divides trailing after-tax operating profit by equity plus net debt. The composite averages three, six and twelve-month price changes.

| Setting | Source finding |
| --- | --- |
| March 2002 to 11 December 2026 | 1,728 companies including 833 no longer trading |
| Cost per purchase or sale | 0.5%, with dividends before tax |
| Composite annual return, all / upper half | 7.8% / 25.6% |
| Unfiltered composite using survivors only | 12.6% |
| Equal-weight annual return, all / upper half | 8.9% / 14.4% |
| Highest ten by ROIC alone / OMXS30GI | 12.2% / 9.4% |
| Momentum variants beating index, all / upper half | Four / eleven of eleven |

## Where the claims go beyond the evidence

**Quality changes the starting universe.** The unranked upper half already gains 5.5 percentage points.
The composite difference of 17.8 points therefore includes a broad quality effect. The remaining difference does not establish a stable interaction.
The chart estimates publication dates, sells departures at last price and defines Sharpe without subtracting cash.
It offers no correction across eleven variants.

## Use in this repo

**Test one filter.** Compare `registry/strategies/sp100-momentum-12-1.yaml` with the same rule after a median profitability screen.
Use filing dates from `registry/datasets/sec-xbrl.yaml` and both equal-weight controls.
`registry/strategies/gross-profitability-sp100.yaml` uses gross profit over assets. That differs from ROIC.
Retain delisted names, report missing accounts and label the US comparison separately.

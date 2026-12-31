# Searching for the GOAT of Tennis Win Prediction

## Citation

Stephanie Kovalchik, Journal of Quantitative Analysis in Sports 12(3), 2016. [Searching for the GOAT of Tennis Win Prediction](https://vuir.vu.edu.au/34652/1/jqas-2015-0059.pdf#page=2).

## Status

**Not applicable.** The comparison alone supplies no betting edge over a closing price.

## Read

On 2026-12-31, AI read the PDF abstract, model descriptions and forecast comparisons including Table 4. I did not rerun rating updates.

## Summary

**Claim.** Simple ranking models and Elo compete with more elaborate forecasts.

**Method.** Compare 11 models against bookmaker predictions for 2,395 ATP singles matches in 2014. Assess winner accuracy, calibration, log loss and discrimination.

| Setting | Finding |
| --- | --- |
| FiveThirtyEight Elo, top players | 75% accuracy with a year of prior results, competitive with bookmakers |
| Lower ranks | Adding career history raises accuracy from 59% to 64% |

## Where the claims go beyond the evidence

**Limits.** One season gives little evidence of persistence. Matching accuracy leaves room for different probability errors. A surface split leaves fewer observations for new players.

## Use in this repo

**Application.** Start with career Elo using past results from `registry/datasets/tennis-data.yaml`. For #2214 compare a separate surface update with pooled Elo on the same matches. Measure incremental log loss over margin-adjusted odds with `open_familyoffice/evaluation/stats/scoring.py`. Closing quotes alone cannot establish executable earlier prices.

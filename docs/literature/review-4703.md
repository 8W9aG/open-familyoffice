# Uranium Equity Insights: Miner Valuations and Physical Uranium

## Citation

Secondary briefing on Andrew Wong, RBC Capital Markets, 14 December 2026, per #4703. [Shared briefing](https://smallpdf.com/file#s=937a10db-0885-4a1e-9dae-48615f6c9e15). [Uranium Equity Insights: Miner Valuations and Physical Uranium](https://ifttt.itbehere.com/2026/12/18/sprott-is-about-to-corner-106-million-pounds-of-uranium-without-buying-a-single-one-on-the-open-market/).

## Status

**planned**. #5063 tests producer shares against physical trusts.

## Read

An AI assistant read the issue’s transcription and the uranium section of a public 18 December article. It could not retrieve the two-page file or RBC’s institutional note on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Public reporting attributes to Wong the view that miners imply lower uranium prices than those prevailing in the physical market.

**Method.** The article compares prices for a covered group with estimated net asset value. It quotes an implied commodity price without publishing a mine cash flow model.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| Wong’s coverage as reported on 18 December | About half of net asset value |
| Implied uranium price | About $78 per pound |

## Where the claims go beyond the evidence

**Attribution.** The linked article supports these two figures only. The issue’s correlation, issuer ratings and price targets remain unverified. Neither the article nor the transcription provides an investable history of the coverage universe.

## Use in this repo

**Connection.** A positioning snapshot in #4644 can coexist with the longer thesis in #4642. An undated resolution rule and absent probabilities prevent scoring the sector call with `open_familyoffice/evaluation/stats/scoring.py`.

**Test.** Compare URA and URNM with SRUUF in a common currency using `registry/datasets/yahoo-finance.yaml`. Freeze the drawdown and holding periods. Adjust for trust discounts, miner dilution, market beta and borrow costs.

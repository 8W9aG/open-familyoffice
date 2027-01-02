# Detecting Early Signs of Financial Instability

## Citation

Scott A. Brave (Federal Reserve Bank of Chicago) and R. Andrew Butters (Kellogg School of Management, Northwestern University).
[Detecting Early Signs of Financial Instability](https://www.chicagofed.org/publications/chicago-fed-letter/2012/december-305).
*Chicago Fed Letter* 305, December 2012.
The authors credit Haver Analytics and the [Chicago Fed](https://www.chicagofed.org/nfci) for data.
They give no replication code or separate funding disclosure.

## Status

**used**. The letter motivates the debt signal in `option-side-nonfinancial-leverage`. The strategy adds a claim about the price of puts.

## Read

On 2027-01-02, an AI assistant and a second AI reader checked the original letter.
The second reader read the full HTML text, figure notes and endnotes and inspected figures 1–3 in the PDF.
No section came only as a summary. We did not watch the video.

## Summary

Household and business borrowing often rises before US financial stress and recessions.
The authors compare two indicators that they scale against their own 1973–2012 histories.

The weekly nonfinancial leverage subindex combines quarterly growth in two ratios.
The first divides mortgage and consumer debt by residential investment plus spending on durable goods.
The second divides nonfinancial business debt by GDP. The first gets about 1.3 times the weight of the second.
The alternative uses quarterly private credit as a share of GDP. The authors subtract a Hodrick–Prescott trend with smoothing parameter 400,000.

The target asks whether the economy is under stress or in recession at a fixed lead. It counts the duration of each episode.
The area under the receiver operating characteristic curve (AUROC) measures how often an event observation ranks above a quiet one.
Chance scores 0.50. The authors give missed events and false alarms equal costs when they choose warning thresholds.

Figure 3 reports these scores.

| Target and indicator | 6 months | 12 months | 24 months | 36 months |
| --- | ---: | ---: | ---: | ---: |
| Stress, leverage | 0.68 | 0.75 | 0.83 | 0.80 |
| Stress, credit gap | 0.83 | 0.80 | 0.74 | 0.66 |
| Recession, leverage | 0.86 | 0.86 | 0.77 | 0.63 |
| Recession, credit gap | 0.68 | 0.58 | 0.58 | 0.37 |

The authors report significance against chance at 95% for all rows except the last.

## Where the claims go beyond the evidence

**Four episodes can show historical separation.** Note 6 lists 1973–75, 1982–84, 1988–91 and 2007–09.
Weeks within a long crisis give it more weight but do not supply independent crises.
As note 9 explains, long leads also lose much of the first episode.
These data cannot pin down the best lead for the next crisis.

**The comparison uses the same history throughout.** Scaling alone preserves ranks. Revisions can change them.
The authors check alternative dates and trends, but give no holdout with contemporary releases.
Figure 3 tests against chance. It gives no paired test of 0.83 against 0.74 or correction for comparing leads.

## Use in this repo

**The crisis score has no direct retest.** [ALFRED](https://alfred.stlouisfed.org/series?seid=NFCINONFINLEVERAGE) starts its vintages on 2012-11-28.
All four stress periods end before then. The letter supplies no later stress labels, so no crisis AUROC follows from those dates.
Calling the pandemic a financial crisis would add a new judgment.

**The recession score rests on one downturn.** At each quarter end from 2012 Q4, I took the newest weekly value available then.
I kept observations whose ALFRED release interval included that date and stopped forecasts when their target would exceed 2026 Q4.
I counted quarters after the [NBER peak](https://www.nber.org/news/business-cycle-dating-committee-announcement-june-8-2020) through the [trough](https://www.nber.org/news/business-cycle-dating-committee-announcement-july-19-2021).
Only 2020 Q1 and Q2 qualify. Recent labels can still change.

| Lead | Signals for those two quarters | Expansion quarters | Vintage AUROC |
| --- | --- | ---: | ---: |
| 6 months | −0.20, −0.24 | 53 | 0.854 |
| 12 months | −0.30, −0.04 | 51 | 0.843 |
| 24 months | −0.41, −0.31 | 47 | 0.585 |
| 36 months | −0.32, −0.22 | 43 | 0.692 |

At two years the two readings win 25 and 30 comparisons against expansion quarters, counting ties as half.
That gives 55 out of 94 against the letter's recession score of 0.77.
Even the strong six-month ranking gives no warning at a zero cutoff. Both readings fall below zero.
This quarterly check changes the sample and timing, so it cannot isolate the effect of revisions.

**A warning does not price insurance.** [The strategy](../../registry/strategies/option-side-nonfinancial-leverage.md) compares leverage with its trailing 260-week mean each quarter.
It holds the protective put index above that mean and the covered call index otherwise.
Its Sharpe ratio was 0.506 against 0.507 for equal shares.
From 2013 the put index's advantage over calls was 0.4 basis points per day lower in put quarters than in call quarters.
The 90% interval runs from −3.6 to +2.9 basis points. The thesis still fails two of its three tests.

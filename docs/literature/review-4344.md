# Are Product Spreads Useful for Forecasting Oil Prices? An Empirical Evaluation of the Verleger Hypothesis

## Citation

Christiane Baumeister, Bank of Canada, Lutz Kilian and Xiaoqing Zhou, University of Michigan, 14 April 2014 draft. [Are Product Spreads Useful for Forecasting Oil Prices? An Empirical Evaluation of the Verleger Hypothesis](https://www2.gwu.edu/~forcpgm/BKZ.pdf#page=1).

## Status

**Not applicable.** The horizons and underlying contracts differ from the trading rules.

## Read

On 2026-12-31, AI read the PDF data, evaluation and spread comparisons. I use the draft date and did not check a final journal edition.

## Summary

**Claim.** Product prices can improve longer-term forecasts of real crude prices.

**Method.** Compare real-time forecasts of monthly average WTI with no change. Allow weights on gasoline and heating oil spot spreads to change as refining constraints shift.

| Setting | Finding |
| --- | --- |
| Early 1992 through September 2012 | Gasoline beats heating oil among single spreads |
| Two years, strongest specifications | Up to 20% lower mean squared prediction error and up to 63% correct directions |

## Where the claims go beyond the evidence

**Limits.** The two maxima need not describe one trade. Monthly real spot prices omit futures rolls and fund expenses. Choosing the best specification adds search risk.

## Use in this repo

**Application.** For #4343 compare the quarterly USO direction with a no-change forecast on the same dated inputs. `crack-spread-fade-ho-cl-daily` instead fades a daily futures spread. A weak heating oil forecast cannot rule out that separate mechanism.

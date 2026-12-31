# How FLIPR Forecasts the Midterm Elections

## Citation

Nate Silver, Silver Bulletin, 11 August 2026. Companion post [2024 Presidential Election Model Methodology Update](https://www.natesilver.net/p/model-methodology-2024), 26 June 2024. [How FLIPR Forecasts the Midterm Elections](https://www.natesilver.net/p/flipr-midterms-model-methodology).

## Status

**used**. The project draws on this work in the application below.

## Read

An AI assistant read both Silver Bulletin posts, including all seven FLIPR steps. The linked FiveThirtyEight methodology for 2020 redirected to ABC News. It did not check that earlier text on 31 December 2026. It did not independently reproduce the calculations.

## Summary

**Claim.** Related contests share polling errors. A forecasting model should allow common surprises and borrow information where direct polls are sparse.

**Method.** First average polls, then estimate the national environment and borrow from similar races. Add fundamentals and adjust expert margins for their implied national environment. Project changes through election day. Estimate correlated uncertainty and simulate joint outcomes including turnout.

**Findings.** The source reports the following results.

| Setting | Result |
| --- | --- |
| FLIPR per update | 40,000 simulations |
| Typical expert weight with polls | About one sixth for Congress and one quarter for governors |
| Error layers | National, shared demographic and local components |
| 2024 registered voter adjustment | Direct comparisons with likely voter polling reduce reliance on a prior |

## Where the claims go beyond the evidence

**Incomplete specification.** Similarity uses political, geographic and demographic information. The posts do not give every fitted coefficient and covariance entry. More simulations reduce numerical noise without creating independent elections.

## Use in this repo

**Connection.** `papers/election-forecasts-against-markets/README.md` fits a simpler model on eleven cycles. Its 53 races yield Brier scores of 0.061 versus 0.055 for Kalshi. The difference has a 95% interval from −0.012 to 0.029.

**Test.** Use `open_familyoffice/evaluation/stats/scoring.py` and hold out entire election cycles. Compare shared error layers and a fading prior separately. Resample elections together before drawing conclusions about market accuracy.

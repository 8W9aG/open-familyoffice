# Three ways out of US property

## Claim

A monthly mix of three property strategies should earn a higher net Sharpe ratio than each strategy alone and an equal holding of VNQ, GLD and TLT. A tie or loss against any of the four refutes the claim.

## Why it might work

A fall in rents can hurt property while falling rates lift long Treasuries. Inflation can hurt both borrowers and bondholders while gold attracts buyers. A property investor who always switches to the same hedge risks selling it under pressure just as other investors do. A mix can spread that risk and buy from those sellers at the monthly rebalance. All three rules can still own VNQ together.

## Rule

Combine vnq-vol-managed-long-trend, vnq-gld-real-asset-barbell and vnq-tlt-property-duration-barbell. The first can leave property for bills. The others can also choose gold or long Treasuries respectively. Keep their existing trend filters and volatility targets. Each month use long-only minimum variance weights from 252 past daily bars of strategy book returns with constant-correlation shrinkage. Use the harness's equal weights when the estimate is unavailable.

## Evidence

[Ledoit and Wolf](https://ledoit.net/Honey_2004.pdf) supplied the estimator. Their US stock study ended in December 2002 and appeared in summer 2004. Neither date specifies a day. They studied tracking error. The three strategies and one-year window are our own choices.

Section 4 of the VNQ report describes persistent volatility. The GLD and TLT reports show how differently the two hedges behaved in 2020 and 2022. The three reports list no usable incoming graph predictors at any lag or sign. This rule uses none.

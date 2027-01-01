# Three ways out of US property


## In brief

- **Claim:** Combining three property rules should beat each rule alone and an equal mix of the funds.
- **Rule:** Each month weight three VNQ strategies by minimum variance using a year of daily returns.
- **Result:** Sharpe +0.29 against +0.53 from 2002 to 2026, with a drawdown of 33% against 27%; rejected.
## Claim

A monthly mix of three property strategies should earn a higher net Sharpe ratio than each strategy alone and an equal holding of VNQ, GLD and TLT. A tie or loss against any of the four refutes the claim.

## Why it might work

A fall in rents can hurt property while falling rates lift long Treasuries. Inflation can hurt both borrowers and bondholders while gold attracts buyers. A property investor who always switches to the same hedge risks selling it under pressure just as other investors do. A mix can spread that risk and buy from those sellers at the monthly rebalance. All three rules can still own VNQ together.

## Rule

Combine vnq-vol-managed-long-trend, vnq-gld-real-asset-barbell and vnq-tlt-property-duration-barbell. The first can leave property for bills. The others can also choose gold or long Treasuries respectively. Keep their existing trend filters and volatility targets. Each month use long-only minimum variance weights from 252 past daily bars of strategy book returns with constant-correlation shrinkage. Use the harness's equal weights when the estimate is unavailable.

## Evidence

[Ledoit and Wolf](https://ledoit.net/Honey_2004.pdf) supplied the estimator. Their US stock study ended in December 2002 and appeared in summer 2004. Neither date specifies a day. They studied tracking error. The three strategies and one-year window are our own choices.

Section 4 of the VNQ report describes persistent volatility. The GLD and TLT reports show how differently the two hedges behaved in 2020 and 2022. The three reports list no usable incoming graph predictors at any lag or sign. This rule uses none.

## Test and result

Draw `draw-0101001337` suggested a weekly property rule. We kept the suggested weighting and chose three monthly property rules to match the draw.

From 31 July 2002 through 29 December 2026, the mix earned 4.38% a year after IBKR US stock costs and UK tax. The equal fund benchmark reset monthly earned 7.45%. Volatility fell from 12.18% to 10.17%, but the worst drawdown grew by nearly six percentage points. The deflated Sharpe probability was 0.927 against a 0.95 threshold. The harness rejected the portfolio.

For a like-for-like comparison with the individual rules, subtract the recorded daily bill return from each daily return and multiply the mean divided by the sample standard deviation by the square root of 252. On this basis the mix scored 0.30 against 0.16 for property trend, 0.42 for property versus gold and 0.14 for property versus Treasuries. Both the gold rule and the benchmark refute the claim.

The cached fund histories start on different dates. TLT trades before VNQ and GLD, so the opening years cannot test all three alternatives together. The whole test follows the paper, but the underlying strategy designers had already seen historical fund data. This is no independent forward test. The existing literature review in docs/literature/honey-shrunk-covariance.md covers the source.

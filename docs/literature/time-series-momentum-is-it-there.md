# Time Series Momentum: Is It There?

**Citation.** Dashan Huang and Jiangyuan Li (Lee Kong Chian School of Business, Singapore Management University). Liyao Wang (School of Economics, SMU). Guofu Zhou (Olin School of Business, Washington University in St. Louis, and the China Academy of Financial Research). "Time Series Momentum: Is It There?" *Journal of Financial Economics* 135(3), 2020, pp. 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004). This page reads the authors' manuscript, "Preprint submitted to Elsevier", dated 13 April 2019, from SMU's repository under CC BY-NC-ND 4.0. Huang was funded in part by Singapore's Ministry of Education (AcRF Tier 1, C207MSS17B009). No code.

**Status.** **Planned.** It is the critique of `time-series-momentum.md` (Moskowitz, Ooi and Pedersen, 2012). Any trend strategy in #425, and the trend evidence of #409, should be tested against its benchmark. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from the authors' preprint, 51 pages, which the maintainer supplied on the issue. A subagent read the whole text, and read Tables 2 and 4–11 from the page images. I checked the key numbers and quotes against the text myself. The figures were seen only through their captions. The online appendix, which holds some results, was not read. The *JFE* version may differ from the preprint.

## Summary

**Claim.** The evidence for time-series momentum (TSM) is weak. Asset by asset, a 12-month past return rarely predicts the next month. The pooled regression's significance comes from mean returns that differ across assets. A strategy that buys assets with a positive historical mean, with no predictability at all, earns about as much as TSM.

**Method.**

- **Data.** 55 futures and forwards, January 1985 to December 2015: 24 commodities, 9 equity indices, 13 government bonds and 9 currencies. They are the contracts of Moskowitz, Ooi and Pedersen (MOP). MOP counted 58 because they traded 12 currency pairs from 9 currencies.
- **Asset by asset.** Regress each next-month return on the past 12-month return, with Newey–West errors. Then an out-of-sample R² against the historical mean, trained on 1985–1999 and tested on 2000–2015.
- **The pooled regression.** MOP's test, with volatility-scaled returns and t-statistics clustered by month. The authors show three reasons it over-rejects. Means that differ across assets bias the slope without fixed effects. The regressor is persistent. Volatility scaling itself creates differences in means. They then compare the t-statistic with wild and pairs bootstrap critical values.
- **TSM against TSH.** TSM holds the sign of the past 12 months' return. The time-series history strategy (TSH) holds the sign of the return since the sample began, that is, of the expanding historical mean. TSH needs no predictability. Both are equally weighted.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| 55 assets, 12-month return on next month, one by one | slopes significant at 10%, at 5% | 8, 3 |
| The same | negative slopes | 17 |
| Out of sample, 2000–2015 | assets with negative R², mean R² | 45 of 55, −0.67% |
| The same | positive and significant at 10% | 3 (2-year European and US bonds, JPY/USD) |
| MOP's pooled regression, 12 months | t-statistic, against the pairs bootstrap's 5% critical value | 4.34, against 4.83 |
| The same, without volatility scaling | t-statistic, critical value | 1.68, against 2.50 |
| Pooled out of sample, equity indices | significant at 10%, mean R² | 6 of 9, 2.08% |
| Equal weights, monthly | TSM, TSH, difference | 0.39%, 0.25%, 0.14% (p = 0.19) |
| The same, alpha on MSCI World, value and momentum everywhere | TSM, TSH | 0.07%, 0.09% |
| Volatility weights (40%/σ), monthly | TSM, TSH, difference | 1.16%, 0.74%, 0.42% (p = 0.07) |
| Zero-investment weights | difference in mean | 0.45% (p = 0.03) |

The long legs earn the profit: 0.34% a month for TSM and 0.27% for TSH, against short legs that are not significant. The authors conclude that "the performance of the TSM strategy is likely driven by differences in mean returns, not predictability".

## Where the claims go beyond the evidence

**"Always indifferent" is too strong.** The text says the difference between TSM and TSH is never significant. With volatility weights it is 0.42% a month (p = 0.07), and with zero-investment weights 0.45% (p = 0.03). Only the alphas on the value and momentum factors are clearly insignificant.

**One holding period and no costs.** All tests hold for one month, and the paper charges no trading costs. TSM and TSH turn over at different rates, so their gap after costs is not known.

**The out-of-sample split is one choice.** The authors note that the split at 2000 is arbitrary. One test period decides the out-of-sample R².

**The equity exception.** Pooled out-of-sample tests do find predictability in equity indices. The authors write that "if there is any TSM, it appears to show up in the international equity markets only". The headline conclusion covers the cross-section of all 55 assets.

**Small errors in the preprint.** Two references are garbled, and one p-value differs between Table 10 (0.26) and the text (0.29). The published version may have fixed them.

The authors state the scope of their claim. Predictability, "if it exists, is not as simple as a constant 12-month return rule".

## Use in this repo

**TSH is the benchmark a trend strategy must beat.** A trend strategy on futures or ETFs in #425 should run beside TSH, on the same assets, with the same weights and costs. TSH holds each asset by the sign of its expanding-window mean. A trend strategy that does not beat it after costs has shown no time-series predictability. It has only held the assets that rose on average. That benchmark belongs with the passive ones of #261.

**Test the long and short legs apart.** In the paper, the short legs earn nothing. A trend strategy's verdict should say which leg earns its return.

**Volatility scaling is a choice that changes the answer.** Removing it cuts MOP's t-statistic from 4.34 to 1.68. In the ledger (#7), volatility scaling, its window, its target, the lookback, sign or level, and the weighting scheme are each trials.

**Pooled tests need the bootstrap.** A pooled regression across assets, with a clustered t-statistic against 1.96, over-rejects. If the project tests a signal across many assets at once, it should compare with a pairs bootstrap's critical value, and use fixed effects. The repo's StepM (`verdict.py`) already bootstraps across trials. It does not test a pooled predictive regression.

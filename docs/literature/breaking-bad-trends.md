# Breaking Bad Trends

**Citation.** Christian L. Goulding (Auburn University), Campbell R. Harvey (Duke University and NBER) and Michele G. Mazzoleni (STRS Ohio). [Breaking Bad Trends](https://doi.org/10.1080/0015198X.2023.2270084), *Financial Analysts Journal* 80(1), 84–98, January 2024. The journal published it online on 20 November 2023. Research Affiliates funded Harvey. Goulding and Mazzoleni worked there when they wrote the first draft. The [Duke copy](https://people.duke.edu/~charvey/Research/Published_Papers/P167_Breaking_bad_trends.pdf) names [Barchart](https://www.barchart.com/) as the data provider. It links no code or return series.

**Status.** **Planned.** #5151 uses the two trends to decide when to sell. It needs no fitted weights.

**Read.** On 2027-01-01 a model subagent read the PDF text, including captions, notes, appendices A–E and Table E.1. It checked equations 8 and 9 on the page. I checked the methods and numbers against the extracted text. No section came only as a summary. I did not read values off the plots.

## Summary

**Claim.** A slow trend rule struggles in years when short and long trends often disagree. The authors find that blending the signals during disagreements improves returns before costs.

**Method.** From January 1990 through December 2022 the authors track 43 futures markets covering 11 equity indices, eight bond markets and 24 commodities. They roll into the next contract at the start of the expiry month. They give each class equal weight and split it equally among its markets.

Each month the main dynamic rule takes the signs of the preceding 12 and two months of average excess returns. Each signal goes long for a nonnegative mean and short otherwise. Two long signals give a bull and two shorts give a bear. A slow long and fast short mark a correction. The reverse marks a rebound. Each month of disagreement counts separately.

**Weights in Appendix C.** For each market, pair each state with the excess return `r` that follows it. Sum returns after bulls and subtract the sum after bears. Divide by the sum of squared returns after both groups to get `C`. For each disagreement state, let `q` equal its mean return divided by its mean squared return. Equations 8 and 9 both print `(1 − q/C)/2` for the fast weight. The slow rule gets the balance.

The authors fit each market every 30 months using all data through the prior month, including history before 1990. They limit weights to [0, 1] and omit a market until each of the four states has at least 12 months.

**Findings.** Figures 1–3 use one month for the fast signal. Note 17 reports 4.80 disagreements per market per year in 2009–19 against 4.54 in the other years. Table E.1 compares the two-month dynamic rule with three fixed rules before costs, without scaling volatility.

| Annual Sharpe ratio | 1 month | 12 months | Average of 1, 3 and 12 | Dynamic |
| --- | ---: | ---: | ---: | ---: |
| 1990–2022 | 0.36 | 0.64 | 0.59 | 0.80 |
| 1990–2008 | 0.61 | 1.07 | 0.90 | 1.20 |
| 2009–2022 | 0.01 | 0.06 | 0.13 | 0.22 |
| 2009–2019 | −0.14 | 0.03 | 0.05 | 0.34 |

| 1990–2022, panel A | 12 months | Dynamic |
| --- | ---: | ---: |
| Annual excess return | 4.2% | 4.7% |
| Annual volatility | 6.5% | 5.9% |
| Worst drawdown | −18.8% | −13.2% |
| Average gross leverage | 100% | 85% |
| Annual turnover | 229% | 399% |

## Where the claims go beyond the evidence

**The rebound sign matters.** With positive C and positive returns after rebounds, equation 9 puts less than half on the fast long. The text says more than half. A plus sign in `(1 + q/C)/2` would match the prose. That is my inference. The authors give no fitted weights by market to check which sign they used.

**The count describes the same year.** An investor cannot know the year's count in advance. The authors acknowledge that noise can cause disagreement. Figure 2 also omits 2020 from its fitted line. The one-month counts cannot establish how often the two-month rule traded.

**The cost limit concerns the extra return.** The annual lead of 0.5 percentage points costs 170 percentage points of extra turnover. Dividing 0.005 by 1.70 gives the authors' limit of about 29 basis points per dollar traded. This assumes equal unit costs. The paper measures neither trading nor roll costs.

**The difference has no uncertainty estimate.** Table E.1 gives no paired test or interval for the Sharpe gain and no random timing comparison. The minimum history can also change which markets enter the portfolio.

## Use in this repo

**The vote already tried faster exits.** `registry/strategies/time-series-momentum-futures-vote.md` requires two positive signals out of three across one, three and 12 months. Each of eight CME futures has a 12.5% slot. The backtest returned 5.0% a year against 1.8% on bills over 2001–26. The harness rejected it despite a Sharpe ratio of 0.54.

**Test the months that change.** [#5151](https://github.com/8W9aG/open-familyoffice/pull/5151) holds through both corrections and rebounds and moves to bills only when both trends fall. The draft tests 252 and 42 trading days. It reports 6.4% a year and a Sharpe ratio of 0.65 over 2001–26. The harness still rejects the rule. The paper can go short in either disagreement and shorts a bear. Compare the two local rules on the same contract-months after costs. Split the difference between corrections and rebounds to see whether holding through pauses pays for staying long during reversals.

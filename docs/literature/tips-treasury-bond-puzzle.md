# The TIPS-Treasury Bond Puzzle

**Citation.** Matthias Fleckenstein (UCLA Anderson School), Francis A. Longstaff and Hanno Lustig (both UCLA Anderson School and NBER). "The TIPS-Treasury Bond Puzzle". *The Journal of Finance* 69(5), October 2014, pages 2151–2197. [DOI 10.1111/jofi.12032](https://doi.org/10.1111/jofi.12032). UCLA hosts [an open copy](https://www.anderson.ucla.edu/sites/default/files/documents/areas/fac/finance/longstaff%20TIPS.pdf) of the article. The first version is [NBER Working Paper 16358](https://www.nber.org/papers/w16358) of September 2010, "Why Does the Treasury Issue TIPS?". I found no released code or data. The prices come from Bloomberg, and two of the series are proprietary. The authors name no funding.

**Status.** **Planned.** #4173 would register a TIPS fund, which an idea in `docs/tickers/T10YIE.md` needs. No code in the repo uses the work today.

**Read.** Read on 2026-12-25. I read the published article in its own text, extracted with `pdftotext`, from the abstract to the start of the appendix. The scan cuts the ends of the lines on some pages. I read Figure 2 and Tables II, VI and VII from the page images. I did not read the end of the appendix closely, and I took no pair's figures from Table III. I compared the abstract, the main numbers and part of the regressions with the draft of 2010.

## Summary

**Claim.** A nominal Treasury bond costs more than a package of TIPS and inflation swaps that pays exactly the same cash. The gap "can differ by more than $20 per $100 notional". It narrows when more capital flows to hedge funds, which the authors read as support for slow-moving capital.

**Method.**

- **The package.** Buy a TIPS. Swap each of its indexed payments for a fixed one with a zero-coupon inflation swap. Add small positions in Treasury STRIPS, so that each payment equals that of the nominal bond.
- **The measure.** The mispricing is the price of the nominal bond less the cost of the package. It is also given as a difference in yield, in basis points.
- **Data.** Daily closing prices from Bloomberg, from 23 July 2004 to 19 November 2009. There are 29 pairs of bonds with maturities at most 31 days apart, from 2007 to 2032. Swap rates between the quoted maturities are interpolated and adjusted for the seasons of the CPI.
- **Test of the swaps.** The same trade on fixed and inflation-linked bonds of six financial firms, with the same swap rates.
- **Regressions.** Monthly changes in the average mispricing, on supply, liquidity, credit, hedge fund capital, other arbitrages and past returns. The t-statistics are Newey-West.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| All pairs, 2004–2009 | average mispricing | $2.92 per $100, or 54.5 basis points |
| Weighted average over the pairs, autumn of 2008 | peak | 175 basis points |
| One bond of 2025, on 2008-12-30 | bond / package | $169.48 / $146.38 |
| All observations | share with a negative mispricing | 2.56% |
| The trade of that bond | cost of trading, on cautious assumptions | 69.1 cents per $100 |
| All TIPS outstanding, on 2008-12-30 | total mispricing | $56.4 billion |
| The same, at the end of the sample | total mispricing | $11.2 billion |
| Corporate pairs, default swap spread up to 50 | average mispricing | −0.28 basis points (standard deviation 58.96, N = 542) |
| Treasury pairs on the same dates | average mispricing | 31.76 basis points |
| 1% more hedge fund capital | change in the mispricing | −2.27 basis points (t = −2.32) |
| Failed repo deliveries | t-statistic | 2.23 |
| 10-year swap spread | t-statistic | 0.99 |
| Supply, liquidity, credit and capital together | adjusted R² | 0.175 |
| Four other mispricings, with two lags | adjusted R² | 0.616 |
| Stock, bond and hedge fund returns of the past two months | adjusted R² | 0.471 |

**What the authors rule out.** They go through taxes, credit risk, bid-ask spreads, repo financing, collateral and the cost of a short position. They find none large enough. The floor against deflation makes TIPS worth more, so it would widen the gap. TIPS trade 46% as actively as nominal notes and bonds, for their size. The authors judge that liquid enough.

**On breakeven rates.** One sentence in the introduction covers the use of the spread to read expected inflation. The implied measure "is biased downward", and the bias worsens in times of stress. The article does not test this against inflation or surveys.

**On other papers.** The authors say that their mispricing and the "liquidity risk premium" of D'Amico, Kim and Wei differ only in name. They see "no fundamental conflict" between the two.

## Where the claims go beyond the evidence

**The swaps are cleared only in calm markets.** The authors call their evidence on the swaps "conclusive". But the corporate test keeps only dates when the firm's default swap spread was at most 100 basis points. All six firms are financial, so this drops much of the crisis. The Treasury mispricing on the dates that remain averages 32 to 33 basis points, against 54.5 for the sample. So the test says little about the peak.

**The corporate test is noisy.** The standard deviation of the corporate mispricing is 56 to 68 basis points, larger than the effect in question. The article gives no confidence interval for the averages.

**An arbitrage on paper can still lose money.** The authors say this themselves. A fund with borrowed money can be forced out before the prices meet. They cite a fund that gained 132.6% in 2009, and a bank that lost tens of millions on a like trade in 2011. They leave the cost of a balance sheet out of their numbers.

**The regressions rest on one crisis.** There are at most 66 months, and one event makes most of the movement. The forecast is fitted and judged on the same months, with no test out of sample. No null shows what R² twelve chosen regressors would reach.

**The forecast's signs are mixed.** The theory wants a negative sign on past returns. The stock return of two months before has a positive one, 2.18 with t = 3.33. That is as large as the negative sign one month before. The text does not discuss it.

**The sample counts don't fit the dates.** Tables V to VII report 66 monthly changes from June 2004. The prices start on 23 July 2004, which allows 64. Table VI uses series that start in January 2005, which allows 58 before its two lags. The article does not say how the gaps were filled.

**The story changed between versions.** The draft of 2010 read one of its tests as evidence against slow-moving capital alone. One of the two other arbitrages needs little capital, and it moved with the mispricing too. The article keeps that fact, and calls the result strong support for the theory.

**Small errors.** In Table II the TIPS and the STRIPS sum to $146.86, not to the total shown of $146.38. Its caption gives January 2025 for a bond that the text dates to February 2025. Neither changes the result.

## Use in this repo

The numbers in this section are my own. I traced the average mispricing from Figure 2, and added it to FRED's `T10YIE`. The sum is roughly an inflation swap rate. It is only rough, because the figure mixes maturities from 2007 to 2032. My trace peaks at 170 basis points on 2008-11-14, against the 175 in the text. These numbers describe the past and test no rule.

**It weakens the view that the fall of 2008 was all liquidity.** [Tips from TIPS](tips-from-tips.md) puts nearly all of the fall in the breakeven on the liquidity premium. This measure comes from traded prices, and it gives less.

| Date | `T10YIE` | Mispricing | Sum |
| --- | --- | --- | --- |
| 2008-07-02 | 2.56 | 0.57 | 3.13 |
| 2008-11-20 | 0.04 | 1.59 | 1.63 |
| 2009-11-18 | 2.15 | 0.42 | 2.57 |

The breakeven fell by 2.52 points from July to November 2008. The mispricing explains 1.02 of them, or 40%. The other 1.50 points are a fall in the swap rate too. Either swap traders expected less inflation, or swaps had a premium of their own. The article can't say which, because its test of the swaps leaves out most of the crisis. So `ief-breakeven-trend` is right that the breakeven fell more than expected inflation did. How much more is open.

**The authors' "no conflict" holds for the name, not the size.** The model of D'Amico, Kim and Wei puts the premium at 2.76 points on 2008-11-21. The mispricing here peaks at 1.75. The model's premium is a residual, so it also takes in any fall that TIPS and swaps shared.

**The gates' direction changes on some dates.** Five strategies read the direction of `T10YIE`. I compared it with the direction of the sum, at the start of each period from 2004 to 2009.

| Window | Schedule | Direction differs |
| --- | --- | --- |
| 63 values | monthly, as in `commodities-breakeven-trend` | 14 of 61 |
| 63 values | quarterly, as in `crypto-breakeven-rising` | 3 of 20 |
| 252 values | quarterly, as in `ief-breakeven-trend` | 3 of 17 |

- Most of the changes come where the rate had hardly moved, so either direction was close to a coin toss.
- `ief-breakeven-trend` reads the same direction with or without the mispricing from July 2008 on.
- `commodities-breakeven-trend` differs at the start of February and March 2009. The breakeven rose by 0.31 and 0.64 points there, and the mispricing closed by at least as much.
- `crypto-breakeven-rising` starts in 2015, so this sample says nothing about its own trades.

This is no reason to rerun them. Four of the five are rejected. The write-up of `crypto-breakeven-rising`, the one candidate, already says that its thesis did not hold.

**`kalshi-cpi-breakeven-lead` keeps its result.** It reads a month's move of the 5-year breakeven against one CPI release. Its write-up already names the liquidity of TIPS as a likely cause of the failure. This article supports that, because the mispricing moves with failed repo deliveries and hedge fund capital. Neither says anything about next month's CPI.

**It supports one idea, and #4173 would let a rule test it.** `docs/tickers/T10YIE.md` proposes to hold a TIPS fund after a rush for cash. The article gives the mechanism: TIPS become too cheap, and capital returns slowly. The average mispricing went from 175 basis points to about 40 in a year.

- A fund held long is not the trade in the article. It has no swaps and no short position, so its return also holds the change in real yields.
- A rule that saw only the breakeven would mix a cheap TIPS with a real fall in expected inflation. By the numbers above, that was more than half of the move in 2008.
- The history has two such events, 2008 and 2020. The article covers only the first, and it is the event that suggested the idea.

**The trade itself is out of reach.** It needs inflation swaps, borrowed bonds and years of patience with borrowed money. The registry has no source of swap rates. A swap rate would still be the best check on the breakeven, and the report on `T10YIE` lists it as wanted.

**A lesson for the harness.** A price gap that cannot lose at maturity can still lose on the way. A backtest that holds such a pair needs its financing cost, its margin and its value on each day.

**What the article doesn't change.** It tests no trading rule and gives no return net of financing. The decision rule and the harness stay as they are.

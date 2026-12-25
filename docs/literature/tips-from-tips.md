# Tips from TIPS

**Citation.** Stefania D'Amico (Federal Reserve Bank of Chicago), Don H. Kim and Min Wei (both Federal Reserve Board). "Tips from TIPS: The Informational Content of Treasury Inflation-Protected Security Prices". *Journal of Financial and Quantitative Analysis* 53(1), February 2018, pages 395–436. [DOI 10.1017/S0022109017000916](https://doi.org/10.1017/S0022109017000916). The open version is the Fed's [FEDS 2014-024](https://www.federalreserve.gov/pubs/feds/2014/201424/201424abs.html). An earlier version is [BIS Working Paper 248](https://www.bis.org/publ/work248.htm) of 2008. Kim, Cait Walsh (Columbia Business School) and Wei updated the model in a [FEDS Note](https://www.federalreserve.gov/econres/notes/feds-notes/tips-from-tips-update-and-discussions-20190521.html) of 21 May 2019. The Fed posts the estimates as [a CSV file](https://www.federalreserve.gov/econres/notes/feds-notes/DKW_updates.csv). I found no released code. The authors state that their views are not those of the Federal Reserve or the BIS.

The versions disagree on one headline number. The FEDS abstract page gives a peak premium of up to 350 basis points in the crisis. The FEDS PDF, dated 19 February 2016, and the journal's abstract give up to 300. This page uses the PDF.

**Status.** **Planned.** #4164 would register the Fed's file, with a vintage for each re-estimation. No code in the repo uses the work today.

**Read.** Read on 2026-12-25. I read the FEDS PDF in its own text, extracted with `pdftotext`: sections I to VIII and Tables 1 to 8. I also read the 2019 Note in its own text. I did not read appendices C to E closely, and the figures gave no values. The journal's text is behind a paywall, so I saw only its abstract and first footnote, through a web-fetch subagent. I saw only the abstract of the BIS version. I did not see the Supplementary Appendix.

## Summary

**Claim.** TIPS yields are not clean real yields. The abstract says that they exceeded risk-free real yields "by as much as 100 basis points when TIPS were first issued". In the financial crisis the gap was "up to 300 basis points". The spread "reflects predominantly the poorer liquidity of TIPS relative to nominal Treasury securities". So the breakeven rate is a distorted measure of expected inflation.

**Method.**

- **The split.** Breakeven rate = expected inflation + inflation-risk premium − TIPS liquidity premium − a small effect of the indexation lag. TIPS pay the inflation of about 2.5 months before.
- **The model.** A Gaussian no-arbitrage term-structure model. Three latent factors drive nominal yields, real yields and expected inflation. A fourth factor belongs to TIPS alone, and it drives the liquidity premium.
- **How the parts separate.** Inflation data and surveys pin down expected inflation. Nominal yields then imply a real yield. The liquidity premium is what the TIPS yield adds to that real yield.
- **Variants.** Model NL has no liquidity premium. Model LI has one that is independent of the other factors. Model LII, the preferred one, lets it move with them. NL-noIE is Model NL without the surveys of inflation.
- **Data.** Weekly nominal yields from 3 months to 10 years and monthly CPI, from January 1990 to March 2013. TIPS yields of 5, 7 and 10 years start in January 1999. Surveys give forecasts of the 3-month bill rate and, in most variants, of inflation.
- **Estimation.** Maximum likelihood with a Kalman filter.
- **Check of the premium.** Regressions of the 10-year premium on observed measures of liquidity, such as relative trading volume and asset swap spreads.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| 10-year breakeven on three nominal yields, 1999–2013 | adjusted R², levels / weekly changes | 6.0% / 39.2% |
| 10-year TIPS yield, Model NL / LII | root mean squared prediction error, points | 0.41 / 0.14 |
| 10-year breakeven, Model NL / LII | R² | −1.84% / 90.25% |
| Variance of the 5-year breakeven, Model LII | share of the liquidity premium | 48.6% (6.3) |
| Variance of the 10-year breakeven, Model LII | share of expected inflation | 49.6% (5.2) |
| Same | share of the inflation-risk premium | 11.1% (11.8) |
| Same | share of the liquidity premium | 35.9% (9.4) |
| 10-year premium on three liquidity measures, 743 weeks | adjusted R² | 84.8% |
| Average inflation-risk premium, 5-year / 10-year | basis points | 19 / 29 |
| Average expected inflation, 5-year / 10-year | percent | 2.73 / 2.77 |
| Out of sample, 2005–2013, inflation over 1 year, weekly | error of LII / NL / random walk, points | 1.469 / 1.494 / 2.372 |
| Same, over 2 years | same | 0.885 / 0.903 / 1.469 |
| Same, over 1 year, 33 quarters | error of LII / the professional survey (SPF) | 1.457 / 1.514 |

Standard errors are in brackets.

**The 2019 Note.** It starts the sample in 1983 and ends it in May 2018. It reports correlations of weekly changes in the 5-to-10-year breakeven since 1999. They are −0.33 with the high-yield spread, −0.22 with the VIX and 0.18 with oil. The authors call the link with oil "more puzzling" at that horizon. They also compare their expected inflation with that of four other models. The range was "from 2% (AACMY) to 2.4% (updated DKW)". They warn that "models are only approximate representations".

## Where the claims go beyond the evidence

**The premium is a residual.** The model has no measure of liquidity in it. The fourth factor holds each move in TIPS yields that nominal yields don't explain. The authors name this problem, and the regressions are their answer.

**The regressions are in levels, with plain standard errors.** The premium and the liquidity measures are slow series with the same two peaks. Weekly levels of such series give a high R² and small standard errors even when the link is weak. The paper shows no regression in changes. An R² of 84.8% is thus weaker evidence than it looks.

**The premium has no error band.** Section VI of the PDF discusses the premium's path with no interval around it. The share of the inflation-risk premium, 11.1% with a standard error of 11.8, is not distinguishable from zero.

**The forecast test leaves out the obvious rival.** The paper warns against the raw breakeven as a forecast of inflation. Yet Table 5 does not include the raw breakeven. So the paper does not show that the split forecasts inflation better than the raw rate does.

**The gains over the other models are small and untested.** Over one year, Model LII's error is 1.469 points and Model NL-noIE's is 1.483. The paper gives no test of the differences. The 430 weekly forecasts overlap, so few of them are independent. The text says that surveys improve Model NL's forecasts. Over one year they make them slightly worse, 1.494 against 1.483.

**It is not fully real time.** The out-of-sample test refits the parameters on "all data up to date". But the model assumes that investors see each month's CPI in the last week of that month. The BLS publishes it in the next month. The authors say that they "abstract from the real-time data issue".

**The text and tables disagree in places.** The first premium is about 1% in the introduction and 1.5–2% in section VI. The jump to 3% is in "July 2008" in the introduction, and after the Lehman bankruptcy in section VI. The Fed's current file supports the second date.

## Use in this repo

The numbers in this section are my own, from the Fed's file as posted on 2026-12-11. They describe the past and test no rule. The file's rate is a zero-coupon yield difference, so it is not equal to FRED's `T10YIE`.

**It explains the misreading of 2008.** `ief-breakeven-trend` says that the liquidity premium made breakevens fall far more than expected inflation. The file agrees:

| Date | Breakeven, 10-year | Expected inflation | Risk premium | Liquidity premium |
| --- | --- | --- | --- | --- |
| 2008-07-02 | 2.70 | 2.69 | 0.13 | 0.03 |
| 2008-11-21 | 0.17 | 2.63 | 0.15 | 2.76 |
| 2020-02-19 | 1.63 | 2.05 | −0.09 | 0.34 |
| 2020-03-19 | 0.46 | 1.99 | −0.06 | 1.40 |
| 2022-04-21 | 3.00 | 2.35 | 0.05 | −0.57 |

The breakeven fell by 2.53 points in 2008, and the model's expected inflation by 0.06. The parts don't add up exactly, because the model fits the breakeven with an error.

**The gates read mostly the liquidity premium.** Five strategies read the direction of `T10YIE`, over 63 or 252 daily values. In the model, the liquidity premium carries most of the variance of such changes in the 10-year breakeven since 2003. Expected inflation carries little.

| Change over | Share of the liquidity premium | Share of expected inflation | Breakeven and expected inflation move in opposite directions |
| --- | --- | --- | --- |
| 63 values | 80% | 18% | 29% of days |
| 252 values | 84% | 14% | 36% of days |

So these gates are weak tests of the claim that a rise in expected inflation predicts returns. This is a reason to read their results with care, and not a reason to rerun them. The model gives this split. Nobody observes it. A slow model of expected inflation makes the other parts look large.

**The one candidate needs no change.** `crypto-breakeven-rising` is a candidate, but its write-up already says that its thesis did not hold.

**`kalshi-cpi-breakeven-lead` has a different horizon.** It reads a month's move in `T5YIE` against the next CPI release. The paper splits rates over five years or more, and says nothing about one month's CPI. In the paper the premium's share is larger at five years than at ten.

**The Fed publishes the parts, but their history is not point in time.** The issue asked this question. I compared today's file with seven dated copies in the Internet Archive, from July 2019 to November 2026. Three of the copies arrived cut short, so for those I compared only the dates that they held.

- The Fed first posted the file with the Note, in May 2019. A value for 2008 was not known in 2008.
- The Note promises a new file on about the fourth business day of each month, up to the end of the month before. So a value is between a few days and five weeks old.
- Between re-estimations, the parts in these copies stayed within 0.01 points.
- Each re-estimation rewrites the whole history. The file names two, with data through April 2022 and through November 2025. Between the copies of October 2020 and March 2023, the 10-year expected inflation moved by up to 0.27 points on one day. The sign of its 63-value change differed on 11% of days.

A backtest from 2003 on today's file would thus use parameters fitted on data through 2025. That is look-ahead, and the harness could not see it. #4164 records what a sound registration needs. Its priority is low, because true vintages give about seven years and one crisis.

**Expected inflation has another source.** `ief-breakeven-trend` lists the Cleveland Fed's `EXPINF10YR` under `wanted`. The Note compares its model with that one (Haubrich, Pennacchi and Ritchken), and finds "very similar variations" over the decade to 2019. I did not check whether FRED keeps vintages of that series.

**A testable form exists for one idea.** `docs/tickers/T10YIE.md` proposes to hold a TIPS fund after a rush for cash, when the breakeven falls by 0.5 points in 21 values. The premium is the direct measure of such a rush. It needs #4164 and a TIPS fund, and it would be a new trial.

**The dependency graph.** The graph's panel holds `T10YIE`, the VIX and the high-yield spread. The Note finds that the liquidity premium rises with both of the last two. So an edge between them and `T10YIE` need not say anything about inflation.

**What the paper doesn't change.** It tests no trading rule and gives no return. The decision rule and the harness stay as they are. [The TIPS-Treasury Bond Puzzle](tips-treasury-bond-puzzle.md) measures the same gap from inflation swaps, and finds a smaller one in 2008.

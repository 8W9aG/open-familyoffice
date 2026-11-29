# Variance Risk Premiums

**Citation.** Peter Carr (Bloomberg LP and Courant Institute, New York University) and Liuren Wu (Zicklin School of Business, Baruch College). "Variance Risk Premiums". *Review of Financial Studies* 22(3), 2009, pp. 1311–1341. [doi.org/10.1093/rfs/hhn038](https://doi.org/10.1093/rfs/hhn038). Advance Access publication on 10 April 2008. The issue's citation is correct. The option data came from OptionMetrics. Wu's work had a grant from the PSC-CUNY Research Award Program.

**Status.** **Planned.** #425 lists "a hedged variance-selling overlay" as a candidate, and #482 would backtest option positions. The repo stores the option chains that the paper's method needs (`optionsdx.py`, #240), but no code computes a variance swap rate yet.

**Read.** Read on 2026-11-29 from the published PDF that the maintainer supplied, 31 pages, extracted with `pdftotext` in reading order and in its layout. Two subagents read the whole text, one half each, using the layout copy for the tables. I checked 19 quotes and 4 table rows against the text. The equations came through without their integral signs, so the formulas below come from the prose and the appendix. The PDF isn't in the repo.

## Summary

**Claim.** A variance swap pays realised variance minus a set rate. A strip of option prices can build that rate. On average, realised variance is far below the rate on the S&P 500 and the Dow. So selling variance earned a large premium. The market's beta and the Fama–French factors explain only a small part of it.

**Method.**

- **The swap rate.** The risk-neutral expected variance is 2/(T − t) times the integral, over all strikes K, of the out-of-the-money option's price. Each price is divided by the bond price times K². "Out of the money" means a call when K > F and a put when K ≤ F, at the futures price F. The error ε is 0 when the price has no jumps.
- **Building it from quotes:**
  1. At each of the two nearest maturities, interpolate the mid-quote implied volatilities linearly in k = ln(K/F). Hold them flat beyond the end strikes.
  2. Make "a ﬁne grid of 2,000 implied volatility points with a strike range of ±8 standard deviations".
  3. Price the grid with Black–Scholes, and sum it in place of the integral.
  4. Interpolate the two maturities to 30 days, linearly in total variance. When the shortest maturity is within eight days, use the next two.
- **Realised variance:** the sum of 30 daily squared percentage returns on the forward that expires at the end of the window, times 365/30. The returns aren't demeaned.
- **The premium:** RV − SW, in dollars per 100 of notional, and ln(RV/SW), a log return on a long swap.
- **Data:** OptionMetrics, January 1996 to February 2003. There are five indexes (SPX, OEX, DJX, NDX and QQQ) and 35 stocks, with daily observations of 30-day windows.
- **Tests:** t-statistics with Newey–West errors and 30 lags, for overlapping windows. Then CAPM and Fama–French regressions of the log premium. Then a test that the swap rate predicts realised variance, and robustness to jumps, bid and ask quotes, errors in variables and two subsamples.

**Findings, as the source reports them.** The tables give annual variances, times 100. So 6.81 is a variance of 0.0681, about 26% volatility.

| Setting | Measure | Number |
| --- | --- | --- |
| Table 2, SPX | mean realised variance / mean swap rate | 4.07 / 6.81 |
| Table 3, SPX | mean RV − SW, t | −2.74, −8.39 |
| The same | mean ln(RV/SW), t | −0.66, −11.83 |
| The same, RV − SW | skewness / kurtosis, as printed | −1.44 / 17.86 |
| Table 3, short variance swaps | Sharpe ratio, SPX / OEX / DJX / NDX / QQQ | 0.98 / 0.85 / 0.87 / 0.55 / 0.55 |
| Table 4, SPX, CAPM on the S&P 500 | alpha of ln(RV/SW), t / beta, t | −0.646, −13.55 / −4.51, −5.64 |
| Table 6, SPX, RV on SW | slope, t against 1 | 0.455, −4.60 |
| Table 7, jumps (Merton), five strikes from 80 to 120 | jump error, share of the variance | 0.0011, 0.79% |
| Table 8, SPX, swap rate at the ask / at the bid | RV − SW, t | −3.45, −9.81 / −2.34, −7.44 |
| Table 8, SPX | the synthetic swap's bid-ask spread | about 2.1 volatility points |
| Table 10, SPX, 1996–2000 / 2000–2003 | RV − SW, t | −2.89, −8.99 / −2.52, −7.83 |

The premiums on the S&P and the Dow stay significant at the bid and at the ask, in dollars and in logs (Table 8). For most stocks the premium is small. At the bid, no stock's dollar premium is significant, by the subagent's count from Table 8. The authors offer two readings. Either "a large inefﬁciency in the market for index variance" exists, or most of the variance risk comes from "an independent risk factor".

## Where the claims go beyond the evidence

**The paper trades no real swap.** Every swap rate is synthetic. The authors say so: "it is important to point out that the Sharpe ratios are computed using synthetic variance swap rates." They also say that "caution should be applied when interpreting Sharpe ratios on derivative trading strategies". The synthetic spreads, 1.55 to 4.62 volatility points on the indexes, are "much wider than the actual spreads from the over-the-counter market". So the premium at the bid is a conservative bound for the indexes, but not a price someone could have traded at.

**Seven years, no large crash.** The sample runs from 1996 to February 2003. It holds 1998 and the fall of 2000 to 2002, but neither 1987 nor 2008. The paper never shows the worst month of a short variance position. A Sharpe ratio of 0.98 over seven years says little about the loss in a crash, which is the risk that the premium pays for.

**The Sharpe ratios use overlapping windows.** The ratio is the mean log premium over its Newey–West standard deviation, annualised. The daily observations of 30-day windows overlap, so the sample has far fewer independent months than days: about 85 months for SPX.

**The text and the tables disagree.** The text says that 7 of 35 stocks have a significantly negative dollar premium, and 23 a log premium. Counted from Table 3 at |t| > 1.96, the subagent found 5 and 20. Table 7's note says its values are in volatility points, but they are variances. The skewness of RV − SW is printed as −1.44, while a long variance swap's payoff should skew to the right. I couldn't resolve that sign from the text.

**One horizon.** The authors state that the work "focuses on the variance swap rate and variance risk premium over a ﬁxed 30-day horizon." The term structure is left to later work.

**The tests of risk factors are partial.** CAPM, a three-moment CAPM and Fama–French each leave the alpha near the raw premium. That shows the premium isn't these factors. It doesn't show what it is. The authors give reasons, such as insurance against jumps and against drawdowns, but they don't test them.

## Use in this repo

**The synthesis needs these strikes and maturities (point 2).** optionsDX's chains (`registry/datasets/optionsdx.yaml`) carry, for each day, the bid, ask, implied volatility and Greeks of each strike of SPX, SPY and QQQ, about 2010 to 2023. That is enough for the paper's method:

- **Strikes:** every out-of-the-money put and call at the two nearest maturities, with mid-quote implied volatilities. The paper's SPX averaged 26 strikes a maturity (Table 1).
- **The grid:** 2,000 points over ±8 standard deviations, with flat extrapolation beyond the end strikes. Table 7 shows that even five strikes leave an error under 2% of the variance.
- **Maturities:** the two nearest beyond eight days, interpolated in total variance to 30 days.
- **The forward:** the strike that splits puts from calls is the forward, which the chain's put-call parity gives.

A function that turns a day's chain into a 30-day swap rate would give the repo a new series, SPX's implied variance, derived from optionsDX. optionsDX's terms allow only derived results to leave the Modal Volume, and a swap rate is derived. It would sit beside FRED's VIX (`VIXCLS`), which the CBOE also computes from a strip of SPX options. The two should move together, which is a check on the function.

**A strategy (#425).** A variance swap isn't something the repo can trade. Two forms are tradable:

- **The static strip:** sell the out-of-the-money puts and calls in 1/K² weights each month, and hedge the delta each day with the index or SPY. The appendix shows that this strip plus a dynamic futures position replicates the swap. It needs #482's option backtest.
- **A rule on the premium:** use the spread between the swap rate and recent realised variance as a signal. For example, it could scale an equity position. That rule needs only the derived series. A rule in the grammar of #612 could state it once the series exists.

**Costs decide it, and they favour indexes.** At the bid, the premium survives for SPX: −2.34 with t = −7.44, against −2.74 at the mid. For individual stocks it doesn't. So any variance-selling strategy here should trade the index, not single names. The cost model has no option venue yet (#9). The quoted half-spread, which optionsDX gives, is the cost of each leg.

**Crash risk (point 3).** The stress report (#219) has three crisis windows, LTCM in 1998, 2008 and Covid in 2020 (`stress.CRISES`). optionsDX starts in about 2010, so a backtest here would see only Covid. That window is the test that matters most. The harness's checks of the tail are:

- CVaR at 5% (M10).
- the down-market beta (`betas.py`).
- the crash correlation with the pool (`crash.py`).

A short variance position should fail them in March 2020 if the premium is crash insurance. The verdict should report that loss, not only the Sharpe ratio.

**Compared with the other option pages (point 4).**

- **`volatility-smile.md`:** the smile is the input. The swap rate integrates over it, so the steep put skew of the index is much of the swap rate.
- **`covered-calls-uncovered.md`:** a covered call's short-volatility part earned a Sharpe ratio of 0.98 from 1996 to 2014. That is the same premium as here, through one option a month instead of a strip.
- **Carr and Madan (#366):** not yet reviewed. It prices options by the fast Fourier transform, which could fill the strike grid from a model instead of by interpolation.

**Trials to count (#7).** These choices count as trials in the ledger:

- the horizon (30 days here).
- the grid's width and points.
- the extrapolation rule.
- the maturity rule.
- mid, bid or ask quotes.
- dollar or log premium.
- the index.

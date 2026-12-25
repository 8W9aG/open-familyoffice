# Capitol Losses: The Mediocre Performance of Congressional Stock Portfolios

**Citation.** Andrew C. Eggers (London School of Economics) and Jens Hainmueller (Massachusetts Institute of Technology). "Capitol Losses: The Mediocre Performance of Congressional Stock Portfolios." *The Journal of Politics* 75(2), April 2013, pp. 535–551. [doi.org/10.1017/S0022381613000194](https://doi.org/10.1017/S0022381613000194). The open-access version read here is the December 2, 2011 manuscript ([MIT PDF](https://www.mit.edu/~jhainm/Paper/Eggmueller_CapitolLosses.pdf), first version April 9, 2009). Its subtitle adds "2004–2008". Harvard's Institute for Quantitative Social Science funded the project. Raw Financial Disclosure Report spreadsheets came from the Center for Responsive Politics (`opensecrets.org`), and career classifications came from Nick Carnes (2010). The manuscript links no replication code or cleaned dataset.

**Status.** **Planned.** Directly informs `open_familyoffice/data/filings/congress.py` (`registry/datasets/congress-trades.yaml`, #814) and the open empirical test in #976. No strategy or paper in the repo depends on it yet.

**Read.** Read on 2026-12-01 from the 44-page born-digital MIT manuscript PDF (December 2, 2011 version). I read all six main sections (Introduction through Conclusion), Tables 1–4, Figures 1–4, Appendix A, and Tables A.1–A.4 verbatim. I did not inspect the paywalled April 2013 *Journal of Politics* publication, so published figures may differ slightly from this manuscript.

## Summary

**Claim.** U.S. House and Senate stock portfolios underperformed the market by 2% to 3% a year from 2004 to 2008, before costs. Replicating transaction-based portfolios from Ziobrowski et al. (2004, 2011) yields no significant positive hedged alpha across chambers or holding periods.

**Method.**

- **Data.** Annual Financial Disclosure Reports (FDRs) for 650 members of Congress from 2004 to 2008, transcribed by the Center for Responsive Politics. Disclosures include spouses and dependent children, while 20 members held qualified blind trusts. Starting from 111,101 raw transactions and 169,828 year-end holdings, manual and CRSP matching keeps 422 members, 29,778 holdings, and 48,309 transactions. The matched 2,581 NYSE, NASDAQ, and AMEX companies cover about 94% of total exchange capitalization.
- **Value imputation.** Roughly 25% of transactions and 8% of holdings report exact dollar values via attached brokerage statements. The authors fit a log-normal distribution within each statutory band ($1,000–$15,000 up to $50,000,000+) and impute each band's expected value. They cap investments over $50,000,000 (fewer than 100 holdings and 5 trades) at $50,000,000.
- **Holdings reconstruction.** Starting from each member's year-end holdings, the authors step backward day by day using CRSP daily returns and reported trades. They exclude Rep. Jane Harman ($140 million average portfolio, hit by a one-third drop in Harman Industries in January 2008) from main regressions unless noted.
- **Models and splits.** Main regressions fit panel Carhart four-factor models (`N = 18,388` member-months) with Rogers standard errors clustered by month, plus CAPM (Table A.1). Appendix Tables A.2–A.3 also test aggregated 60-month time-series portfolios weighted equally across members or by portfolio value. Subgroups split by party, chamber, power committees, subperiod, seniority, portfolio size, net worth, and pre-congressional career.
- **Transaction replication.** Table 4 reproduces Ziobrowski et al.'s 255-day calendar-time Buy, Sell, and Hedged portfolios using band midpoints capped at $250,000. Table A.4 repeats transaction portfolios with log-normal imputation over 1-, 10-, 25-, 140-, and 255-day holding periods.

**Findings, as the source reports them.** Monthly and annualized percent alphas over 2004–2008 (60 months), with two-sided significance at 10% (`†`), 5% (`*`), and 1% (`**`). Standard errors appear in parentheses.

| Setting | Metric | Value |
| --- | --- | --- |
| Holdings distribution (Table 2, 422 members) | median / mean portfolio | $93,827 in 5 stocks / $1,718,091 in 19 stocks |
| Annual transactions (Table 2) | median buys / sells (mean) | 2 ($17,656) / 3 ($39,636), mean 18 / 22 |
| Cumulative gross value, 2004–2008 (Figure 2) | $100 in CRSP vs Congress | ~$80 vs ~$69 (~$68M lost on $493M start) |
| Panel Carhart, all members (Table 3, Model 1) | monthly / annualized α | −0.23%* (0.09) / −2.76%* (95% CI [−4.9%, −0.5%]) |
| Panel Carhart factor loads (Table 3, Model 1) | MKT / SMB / HML / MOM | 0.90 / +0.10 / +0.21 / −0.18 |
| Panel Carhart robustness (Table 3, Models 2–4) | RE / count-wt / value-wt α | −0.23%† / −0.20%** / −0.15%† per month |
| Party split (Table 3, Models 5–6) | Dem / Rep annualized α | −3.60%* / −2.04%† (difference p = 0.22) |
| Chamber split (Table 3, Models 7–8) | House / Senate annualized α | −3.12%** / −1.44% (not significant) |
| Power committees (Table 3, Models 9–11) | House / Senate / None α | −3.12%* / −1.20% / −2.88%** per year |
| Subperiods, Carhart (Table 3, Models 12–13) | 2004–2006 / 2007–2008 α | −1.44% / −3.36%* per year |
| Subperiods, CAPM (Table A.1, Models 12–13) | 2004–2006 / 2007–2008 α | −0.72% / −8.40%** per year |
| Pre-congressional career (Table 3, Models 23–26) | Business / Lawyer / Pol α | +0.48% / −4.08%* / −2.52% (Business vs rest p = 0.07) |
| Member-level Carhart α (Figure 4) | mean / median monthly α | −0.24% / −0.17% across members |
| Aggregated VW / EW portfolios (Table A.2, N=60) | Carhart monthly α | −0.239%* (0.099) / −0.263%** (0.080) |
| Congress 255d Aggregate FF3 (Table 4) | Buys / Sells / Hedged TW | −1.37% / −2.53%** (0.60) / +1.16% (0.96) per year |
| Senate 255d Aggregate FF3 (Table 4) | Buys / Sells / Hedged TW | −2.98%* / −3.41%** / +0.43% (1.68) per year |
| House 255d Aggregate FF3 (Table 4) | Buys / Sells / Hedged TW | −0.60% / −1.42% / +0.82% (1.20) per year |
| House 255d Avg Member FF3 (Table 4) | Buys / Sells / Hedged TW | +0.95% / −2.46%† / +3.41% (2.28) per year |
| Multi-horizon Carhart, Aggregate (Table A.4) | Sells 1d / 140d / 255d | +1.279%† / −0.249%* / −0.141%* per month |
| Multi-horizon Carhart, Aggregate (Table A.4) | Long/Short 1d to 255d | −0.749% to +0.224% per month (none significant) |

## Where the claims go beyond the evidence

**Short five-year sample spanning the 2008 crash.** The panel covers only 60 months (2004–2008). Under CAPM (Table A.1), losses concentrate sharply in 2007–2008 (−8.40%**/yr vs −0.72%/yr in 2004–2006). Carhart four-factor alphas remain negative in both halves (−1.44% and −3.36%*), which partially answers that concern, but 60 months is still a narrow macro regime.

**Backward holdings reconstruction and Jane Harman exclusion.** Stepping backward from year-end snapshots misses intra-year round-trip trades that close before December 31 and inherits band-imputation error. Footnote 29 discloses the exclusion of Rep. Jane Harman transparently, and dropping her only raises value-weighted returns, yet it remains a post-hoc sample edit.

**Trade-date entry and pre-STOCK Act regime.** Like Ziobrowski et al. (2004), the transaction tests in Tables 4 and A.4 enter on the trade date (`t = 0`), not the disclosure filing date. The sample also predates the 2012 STOCK Act, which replaced annual filings with 45-day Periodic Transaction Reports.

**Omitted trading costs and taxes strengthen the null.** Every return in the paper is gross of commissions, spreads, and capital gains taxes. Because members already trail passive benchmarks by 2% to 3% a year before costs, real net returns were lower still.

**Internal inconsistencies in the December 2011 manuscript.** Four small errors appear in the manuscript text and appendix tables. First, page 40 claims the aggregate portfolio of prior business owners beats the market significantly. Yet Table A.3 prints `0.467 (0.332)` CAPM and `0.532 (0.362)` Carhart (`t ≈ 1.4`, not significant). Second, Table A.4 prints a significance star on `−0.036* (0.235)` for 10-day Carhart average buys (`|t| = 0.15`). Third, page 10 writes that uncertainty around Ziobrowski et al.'s estimates is "too low" to reject the null, when the authors mean too high. Fourth, page 19 cites Table A.2 for aggregated subgroup results that actually appear in Table A.3.

**Working-paper gap and unreleased data.** Because we read the December 2011 manuscript rather than the paywalled April 2013 *Journal of Politics* article, final table numbers may differ slightly. The authors cite over 250 hours of manual data cleaning but release no replication code or cleaned dataset in the manuscript.

**Credit.** The authors check 88 subgroup specifications, run both holdings-based and transaction-based portfolios, and test five holding periods (1 to 255 days). They report standard errors throughout, control for momentum, and explicitly note that aggregate results cannot rule out isolated unethical trades.

## Use in this repo

**Strong null prior for #976.** Together with [senate-stock-investments.md](senate-stock-investments.md) and [ziobrowski-house-2011.md](ziobrowski-house-2011.md), this paper shifts the baseline expectation for #976 sharply toward zero or negative alpha. Even from trade date before costs, 2004–2008 trades produced zero significant positive buy or hedged alpha across all 24 Table 4 specs. The same null holds across all 20 Table A.4 horizons. Adding the STOCK Act filing delay (`KNOWN = day + 1` in `open_familyoffice/data/filings/congress.py`) and IBKR costs makes beating the market a high bar.

**Top-coding and outlier concentration match `congress.py`.** Table 2 shows extreme right-skew: the median member holds $93,827 while the largest (Jane Harman) averages $140 million. `open_familyoffice/data/filings/congress.py` already caps open-ended `"Over $50,000,000"` disclosures at `high = low` ($50 million), matching Eggers & Hainmueller's exact cap. Dollar-weighted signals can still lean heavily on a few ultra-wealthy filers. #976 must therefore register equal-weighted signals alongside dollar-weighted ones and test dropping the top filers.

**Sells vs buys asymmetry as a secondary benchmark check.** Across Tables 4 and A.4, congressional buys never earn a significant positive alpha. Trade-weighted sells show negative risk-adjusted returns over 140–255 days (−2.53%**/yr FF3 in Table 4, −0.249%*/mo at 140d and −0.141%*/mo at 255d in Table A.4). One-day sells instead follow short-term gains (+1.279%†/mo). `open_familyoffice/data/filings/congress.py` already stores `purchases`, `sales`, `purchase_low`, `purchase_high`, `sale_low`, `sale_high`, `house`, and `senate` on each bar. #976 can thus compare buys against both SPY and disclosed sells, and check chamber splits as pre-registered diagnostics.

**Factor attribution and horizon choice in #976.** Congressional holdings loaded negatively on momentum (`MOM = −0.18`, Table 3) and positively on value (`HML = +0.21`), the opposite of the 1993–1998 Senate growth tilt in Ziobrowski et al. (2004). Any test in #976 should report market beta and benchmark attribution rather than raw returns alone. It should also pick fixed holding horizons from the literature (such as 25, 140, and 255 trading days) without tuning in-sample. Review #955 (Belmont et al., 2022, post-STOCK Act) completes the evidence base before #976 runs.

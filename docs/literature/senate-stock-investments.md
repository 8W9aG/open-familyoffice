# Abnormal Returns from the Common Stock Investments of the U.S. Senate

**Citation.** Alan J. Ziobrowski (Georgia State University), Ping Cheng (Florida Atlantic University), James W. Boyd (Kent State University) and Brigitte J. Ziobrowski (Augusta State University). "Abnormal Returns from the Common Stock Investments of the U.S. Senate." *Journal of Financial and Quantitative Analysis* 39(4), December 2004, pp. 661–676. [doi.org/10.1017/S0022109000003161](https://doi.org/10.1017/S0022109000003161). Issue #952 matched the citation, and the published page gives the fourth author's given name as Brigitte. The Georgia State University Department of Real Estate funded the work. Former U.S. Senator Max Cleland of Georgia helped obtain much of the data at no cost. No code or dataset accompanies the paper.

**Status.** **Planned.** Directly informs `open_familyoffice/data/filings/congress.py` (`registry/datasets/congress-trades.yaml`, #814) and the open empirical test in #976. No strategy or paper in the repo depends on it yet.

**Read.** Read on 2026-12-01 from a 17-page scanned PDF of the published journal article (archived at [consumerwatchdog.org](https://consumerwatchdog.org/sites/default/files/resources/abnormalreturnsziobrowski.pdf)). I read all four sections (Introduction, Data and Research Design, Results, Conclusions) and the references verbatim. I verified Figure 1 and every number in Tables 1 through 5 visually from rendered page images to prevent OCR errors.

## Summary

**Claim.** U.S. Senators beat the market by 85 basis points a month on trade-weighted stock purchases from 1993 to 1998. Stocks they sell lag the market by 12 basis points a month, pointing to a large informational advantage.

**Method.**

- **Data.** Annual Financial Disclosure Reports (FDRs) for U.S. Senators from 1993 through 1998, collected from `opensecrets.org` and the Senate Printing Office. Trades cover Senators, spouses and dependent children, excluding blind trusts. From 6,052 initial trades, the authors drop 360 preferred stocks, ADRs, REITs, foreign stocks, mutual funds and IPOs. Surviving stocks are 59% NYSE, 40% NASDAQ and 1% ASE, matched to CRSP by name and CUSIP.
- **Trade sizing.** FDRs report dollar values only in broad brackets ($1,001–$15,000 up to over $1,000,000). The authors assign each bracket's midpoint below $250,000 and cap all larger trades at $250,000.
- **Event-time CARs.** Daily market-adjusted cumulative abnormal returns (CARs) against the CRSP value-weighted index from day −255 to day +255 around the trade date (`t = 0`). The authors show Figure 1 descriptively and do not run formal tests on CARs.
- **Calendar-time portfolios.** Each calendar day holds every stock bought (or sold) within the prior 255 trading days, weighted equally ($1 initial weight) or by trade size. Daily returns compound to 72 monthly excess returns over the one-month Treasury bill rate.
- **Models and splits.** Regressions run CAPM and the Fama–French three-factor model (no Carhart momentum factor) on Buys, Sells and a long-Buy short-Sell hedged portfolio. Additional tables weight each Senator equally (Table 3) and split by party (Table 4) and seniority (Table 5).

**Findings, as the source reports them.** Calendar-time monthly percent returns over 1993–1998 (72 months, 12-month holding period from trade date). Stars denote significance at 0.5% (`****`), 2.5% (`***`), 5.0% (`**`) and 10% (`*`).

| Setting | Metric | Value |
| --- | --- | --- |
| Sample participation (Table 1) | active buy traders per year | 25 to 38 Senators (at most 38%) |
| Sample concentration (p. 666) | top four traders' share | nearly half of all trades (Pell, Warner, Danforth, Boxer) |
| Buy size brackets (p. 666) | share of trades | 71% ≤ $15k, 18% $15k–$50k, 4% $50k–$100k, 7% > $100k |
| Event-time CAR, buys (Figure 1) | days −255 to 0, then 0 to +255 | +3.4% before, reaching +28.6% a year after |
| Event-time CAR, sells (Figure 1) | days −255 to 0, then 0 to +255 | +25.1% before, near zero after sale |
| Buys, equal-weighted (Table 2) | mean, market-adj, CAPM α, FF3 α | 1.932%, +0.311%, +0.115, +0.323** |
| Buys, trade-weighted (Table 2) | mean, market-adj, CAPM α, FF3 α | 2.476%, +0.854%, +0.508, +0.849** |
| Sells, equal-weighted (Table 2) | mean, market-adj, CAPM α, FF3 α | 1.594%, −0.028%, −0.316, −0.012 |
| Sells, trade-weighted (Table 2) | mean, market-adj, CAPM α, FF3 α | 1.504%, −0.118%, −0.336, −0.196 |
| Hedged long-short, equal-weighted (Table 2) | market-adj, CAPM α, FF3 α | +0.339%, +0.432**, +0.334 |
| Hedged long-short, trade-weighted (Table 2) | market-adj, CAPM α, FF3 α | +0.973%, +0.844**, +1.045*** |
| Equal-weighted across Senators, TW Buys (Table 3) | market-adj, CAPM α, FF3 α | +0.664%, +0.444*, +0.568*** |
| Equal-weighted across Senators, TW Hedged (Table 3) | market-adj, CAPM α, FF3 α | +0.417%, +0.486*, +0.387 (not significant) |
| Party split, TW Buys (Table 4) | FF3 α (Dem / Rep), diff p-value | +0.976* / +0.232, p = 0.361 |
| Seniority split, TW Hedged (Table 5) | FF3 α (<7y / 7–16y / >16y), G1−G3 p | +1.808*** / +0.587 / +0.059, p = 0.051* |
| Yearly TW Buy CARs (pp. 674–675) | 1993–1996 vs 1997–1998 | +39.6%, +21.6%, +43.6%, +42.4%, then none in 1997–1998 |

## Where the claims go beyond the evidence

**Untradable trade-date timing.** Every portfolio enters on the Senator's trade date (`t = 0`), not on the disclosure date. Under pre-STOCK Act rules, annual FDRs appeared 5 to 17 months after the trade (p. 662). No outside investor could run these portfolios.

**Abnormal returns vanished in the final two years.** The authors report on pages 674–675 that abnormal returns disappeared in 1997 and 1998 while trading volume dropped 33% to 36%. All headline gains come from four bull-market years (1993–1996) when the market averaged 21.3% a year.

**No trading costs, borrow fees, or taxes.** The hedged portfolio shorts small-cap growth stocks (40% NASDAQ) with zero commissions, spreads, short-borrow fees, or capital gains tax. Monthly rebalancing across hundreds of trades would face steep costs in small NASDAQ names.

**Missing momentum factor and short sample.** The sample spans only 72 monthly observations in one late-1990s bull market. Senators tilted toward small growth stocks (Table 2 TW Buys: SMB `+0.342**`, HML `−0.554****`) and sold after +25.1% run-ups (Figure 1). Yet the regressions omit momentum (Carhart, 1997).

**Weak statistical reporting and non-standard cutoffs.** Tables 2 through 5 report no standard errors or t-statistics for regression alphas. The significance cutoffs (0.5%, 2.5%, 5.0%, 10%) match one-sided rather than standard two-sided levels. Neither buy portfolio has a significant CAPM alpha in Table 2, and weighting Senators equally (Table 3) renders both hedged Fama–French alphas insignificant.

**Subgroup fishing without multiple-testing correction.** Tables 4 and 5 test dozens of party and seniority slices with no family-wise error control. The headline seniority difference (`G1 − G3` trade-weighted hedged, `p = 0.051*`) sits among 18 pairwise t-tests in Table 5 Panel D.

**Internal inconsistencies in text and tables.** Three details conflict inside the published paper. First, Table 1 lists 3,142 buys and 2,544 sells (5,686 total), six fewer than `6,052 − 360 = 5,692`. Second, pages 668–669 describe negative HML coefficients (`−0.482****`, `−0.322**`) as tilts toward value stocks, when negative HML means growth. Third, page 673 claims the most-senior equal-weighted buy CAPM alpha is significant, yet Table 5 Panel C prints `0.289` with no stars. Also, every hedged "mean return" in Tables 2–5 adds the market return (~1.62%/mo) to the long-short spread.

**Credit.** The authors disclose that FDRs lack audits, use broad brackets, and lagged trades by 5–17 months. They also note that four Senators drove half the trades and that abnormal returns vanished in 1997–1998. They run the Senator-equal-weighted test in Table 3 and refuse to claim illegal activity.

## Use in this repo

**Filing date, never trade date.** `open_familyoffice/data/filings/congress.py` already fixes this paper's core tradability gap by dating every bar at `00:00 UTC` on the day after the PTR filing (`KNOWN = (day + 1 day)`), never at `traded`. That distinction is essential for #976. This paper shows Senators profited from trade date before the STOCK Act, not that public followers profit after filing.

**Weighting choices and concentration checks for #976.** Ziobrowski et al. find much larger gains under trade-size weighting (midpoint capped at $250,000) than equal weighting, and find that four heavy traders drove half the volume. #976 should test both equal-weighted and midpoint-weighted signals as registered trials. It should also test weighting equally by member (Table 3) and dropping the top few filers.

**Long-only vs hedged benchmark design.** In Table 2, Sells never earn a significant negative alpha, so shorting sales adds short-borrow costs and small-cap spread drag without proven standalone alpha. For #976, comparing disclosed buys against disclosed sales as a benchmark (as #976 already specifies) is cleaner than building a levered long-short book.

**Small-growth tilt and post-STOCK Act regime shift.** Senators' buys loaded strongly on small growth (`SMB +0.34`, `HML −0.55`). Any test in #976 must report market beta, benchmark attribution, IBKR spread costs, and Yahoo survivorship bias. It should also treat pre-STOCK Act findings (1993–1998) as historical prior, not expected post-2012 alpha. Reviews #953 (House, 1985–2001), #954 (Eggers & Hainmueller, 2013), and #955 (Belmont et al., 2022, post-STOCK Act) complete that timeline before #976 runs.

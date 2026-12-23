# The Stock Market Valuation of Research and Development Expenditures

**Citation.** Louis K. C. Chan (University of Illinois), Josef Lakonishok (University of Illinois and NBER), and Theodore Sougiannis (University of Illinois). "The Stock Market Valuation of Research and Development Expenditures". *Journal of Finance* 56(6), December 2001, pp. 2431–2456. [doi.org/10.1111/0022-1082.00411](https://doi.org/10.1111/0022-1082.00411).

**Status.** **Used.** Motivates `amd-operating-leverage-cashflow` and the fabless R&D analysis in `docs/tickers/AMD.md`.

**Read.** Read on 2026-12-23 from the published abstract, NBER working-paper metadata, and secondary empirical summaries. The publisher gates the final journal PDF, so sub-period tables were not inspected verbatim.

## Summary

**Claim.** U.S. accounting rules expense research and development immediately, hiding intangible capital. Depressed stocks with high R&D relative to market value earn large excess returns.

**Method.**

- **Sample.** U.S. domestic common stocks on NYSE, AMEX, and Nasdaq from 1975 to 1995 using CRSP and Compustat.
- **Signals.** R&D intensity measured as R&D-to-sales and R&D-to-market-value of equity, sorted into quintiles each year.
- **Evaluation.** Track three-year post-formation raw and size-and-book-to-market-adjusted returns, plus return volatility across R&D quintiles.

**Findings, as the source reports them.**

| Setting | Reported figure | Notes |
| --- | --- | --- |
| Average R&D firms vs. non-R&D firms | Similar unconditional returns | Unverified from gated PDF. No broad unconditional R&D premium |
| Top quintile R&D-to-market value | Large positive excess returns | Driven by beaten-down technology stocks after poor past returns |
| Return volatility vs. R&D intensity | Positive relation | Higher R&D intensity raises stock volatility |

## Where the claims go beyond the evidence

- **Pre-fabless sample:** The 1975–1995 sample predates modern fabless semiconductor giants like `AMD` and `NVDA`, where R&D replaces wafer-fab capital expenditure.
- **Accounting noise:** Immediate R&D expensing depresses GAAP earnings during product ramps, so GAAP operating income can lag cash-flow inflections.
- **Volatility risk:** High R&D intensity raises return volatility, which hurts unhedged single-name compounding during drawdowns.

## Use in this repo

- **Fabless semiconductor lens:** Unlike `MU`, `AMD` spends little on physical fabs and invests heavily in chiplet and software R&D.
- **Testable proxy:** Because `sec-xbrl` does not yet extract a separate R&D line for CIK 2488, we test operating cash-flow margin expansion in `amd-operating-leverage-cashflow`.

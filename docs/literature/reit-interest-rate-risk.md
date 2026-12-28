# Interest Rate Risk of Real Estate Investment Trusts

**Citation.** Gunjan Banati, Leonie van Hofwegen, Sarah Wander, and Snjezana Tremblay (NYU Stern School of Business, Master of Science in Risk Management). "Interest Rate Risk of Real Estate Investment Trusts." NYU Stern MSRM Capstone Report, May 2015. URL: <https://www.stern.nyu.edu/sites/default/files/assets/documents/Interest%20Rate%20Risk%20of%20REITs_0.pdf>. No code or data archive accompanies the report.

**Status.** **used** — `vnq-real-yield` (`#1634`), `docs/tickers/VNQ.md`, and the `vnq-*` strategy family cite this report for equity REIT bond betas and their time variation.

**Read.** Read verbatim from the extracted text of the full 80-page NYU Stern PDF on 2026-12-28. We verified the Executive Summary, Sections 4.2, 4.3, 5.1, 5.2, 7 (Conclusion), and Tables 3 and 4 verbatim. We did not inspect the embedded rolling-beta charts in Figure 7 visually.

**Summary.**

- **Claim:** Equity market factors explain equity REIT returns better than a standalone bond factor does. Yet controlling for Fama–French factors reveals positive and rising nominal bond betas across most REIT sectors.
- **Method:** Runs monthly constant-beta and rolling 120-month regressions on NAREIT All Equity and seven sector indices from December 1994 to December 2014. Adds the monthly excess return on the 10-year US Treasury Constant Maturity bond (nominal CMT, not real yields) to the Fama–French three-factor model. Cross-sectionally regresses 5-year (2009–2013) four-factor bond betas of 70 large equity REITs on lease terms, leverage, debt mix, derivatives use, and credit ratings.
- **Findings, as the source reports them:**

| Setting (Dec 1994 – Dec 2014, monthly) | 4-Factor Bond Beta (t-stat) | 4-Factor Market Beta (t-stat) | 4-Factor $R^2$ |
| --- | ---: | ---: | ---: |
| Univariate bond regression, All Equity | -0.07 (-0.26) | — | 0.06% |
| 4-factor All Equity REITs | +0.32 (2.23) | 0.81 (9.76) | 57.6% |
| 4-factor Industrial REITs | +0.71 (1.96) | 1.12 (6.32) | 41.0% |
| 4-factor Self-Storage REITs | +0.57 (3.30) | 0.58 (7.30) | 35.5% |
| 4-factor Healthcare REITs | +0.53 (2.67) | 0.65 (8.05) | 34.4% |
| 4-factor Retail REITs | +0.39 (1.97) | 0.82 (7.28) | 48.7% |
| 4-factor Office REITs | +0.25 (1.56) | 0.88 (9.83) | 53.7% |
| 4-factor Apartment REITs | +0.18 (1.28) | 0.73 (9.42) | 47.7% |
| 4-factor Lodging REITs | -0.16 (-0.77) | 1.27 (10.72) | 59.5% |

- **Time variation and firm characteristics:** Rolling 120-month bond betas jumped around late 2008 to early 2009 and rose thereafter across most sectors except Lodging. Cross-sectional regressions on 70 individual REITs fail to explain firm-level bond betas using lease duration, leverage, fixed-versus-floating debt mix, or derivatives use.

**Where the claims go beyond the evidence.**

- **Contemporaneous regressions only.** Every regression matches same-month REIT returns against same-month stock and bond returns. The report never tests whether lagged yield changes or lagged bond returns forecast future REIT returns.
- **Nominal bond factor, not real rates.** The interest-rate factor is the nominal 10-year Treasury CMT excess return. The report never decomposes nominal rates into real yields (`DFII10`) and inflation expectations.
- **Student capstone without peer review.** The study is an NYU Stern MSRM capstone project ending in December 2014, before the 2022–2023 and 2026 rate-hike cycles.
- **Small cross-sectional sample during zero rates.** The individual-REIT regressions cover 2009–2013, a single five-year zero-interest-rate regime, which the authors themselves acknowledge as a limitation.

**Use in this repo.**

- **Explains why `vnq-real-yield` failed.** `vnq-real-yield` (Sharpe -0.21, drawdown -70.2%, rejected) extrapolated Banati et al.'s contemporaneous bond beta into a directional 20-day real-yield timing rule. The paper supports same-period duration exposure, not predictive rate-trend timing.
- **Equity dominance over bonds.** Even in the four-factor model, `All Equity` REITs load heavily on `Market` (0.81), `SMB` (0.51), and `HML` (0.93), with 57.6% $R^2$ versus 0.06% for the univariate bond model. Strategies on `VNQ` must account for equity market and value-factor exposure first.
- **Cross-asset barbell motivation.** Equity REITs combine high equity beta with moderate positive bond beta. Pairing `VNQ` with uncorrelated real assets (`GLD`) or defensive equities may cut drawdowns better than timing Treasury yields.
